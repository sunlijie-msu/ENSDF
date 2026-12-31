#!/usr/bin/env python3
"""
ENSDF Comment Quoted Values Cross-Check

Cross-checks all quoted values in cL J$ comments against corresponding
L-record and G-record data fields. Detects discrepancies in:

  1. Gamma energies  — quoted |g energy vs. G-record E field
  2. Multipolarities — quoted multipolarity vs. G-record M field (cols 33-41)
  3. Level energies  — quoted level energy vs. L-record E field
  4. J-pi notation   — quoted J-pi vs. L-record J field (cols 23-39)
  5. Level designator — quoted level energy followed by the "level" keyword
  6. Energy conservation — |E_own_level - E_quoted| vs. quoted |g energy

For an adopted file it also checks the quadruple dataset mapping:
X record <-> file name <-> file line 1 <-> quotation in record comments.

ENSDF CONVENTIONS RECOGNIZED:

  Ground state notation (g.s.):
    - Comments use g.s. to denote ground state transitions
    - Data fields record ground state energy as 0.0 keV
    - These are semantically equivalent: no error flagged for g.s. vs 0.0

  Measured vs. character multipolarity:
    - A measured D/Q composition fixes the multipole orders and ΔJ but not
      the electromagnetic character. Once the character is fixed (by RUL or by
      the level scheme), the M field holds a character form while a cL J$
      argument legitimately quotes the measured form it was derived from:
      quoting "D, |DJ=1" for an "(E1)" record describes the same transition,
      so no error is flagged for such a pair.
    - A different multipole order is still a mismatch (e.g. quoted "D" for an
      "M1+E2" record).

This script is read-only: it never modifies any files.

Usage:
    python check_quoted_values.py <file.ens>
    python check_quoted_values.py <file.ens> --tolerance 2.0
    python check_quoted_values.py <file.ens> --debug
    python check_quoted_values.py <adopted.ens> --mapping-only
"""

import argparse
import math
import re
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from add_decay_parent import Z  # element symbols

# ---------------------------------------------------------------------------
# ANSI colour helpers (degrade gracefully when piped)
# ---------------------------------------------------------------------------
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BOLD = '\033[1m'
RESET = '\033[0m'


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------
@dataclass
class Level:
    """ENSDF level parsed from an L-record."""
    energy: float
    energy_str: str        # original string (preserves trailing zeros)
    jpi: str               # spin-parity as written in cols 23-39
    line_num: int
    energy_uncertainty: Optional[float] = None

    def __repr__(self) -> str:
        return f"Level({self.energy_str}, {self.jpi!r}, line {self.line_num})"


@dataclass
class Gamma:
    """ENSDF gamma transition parsed from a G-record."""
    energy: float
    energy_str: str        # original string
    multipolarity: str     # cols 33-41, stripped
    parent_energy: float   # energy of the parent level
    line_num: int
    energy_uncertainty: Optional[float] = None

    def __repr__(self) -> str:
        return (f"Gamma({self.energy_str}, M={self.multipolarity!r}, "
                f"parent={self.parent_energy}, line {self.line_num})")


@dataclass
class QuotedRef:
    """A single quoted reference extracted from a cL J$ comment block."""
    gamma_energy_str: str               # e.g. "1824.7"
    gamma_energy: float
    multipolarity: Optional[str]        # e.g. "M1+E2" or None
    direction: str                      # "from" or "to"
    level_energy_str: str               # energy, "g.s.", or empty if omitted
    level_energy: Optional[float]       # None for "g.s." or an omitted energy
    jpi: str                            # e.g. "7/2-"
    line_num: int                       # starting line of cL J$ block
    context: str                        # matched text snippet
    block_level: Optional[float] = None  # energy of the owning L-record
    missing_level_identifier: bool = False


@dataclass
class LevelQuote:
    """A level energy quoted in a cL J$ comment block."""
    jpi: str
    level_str: str
    line_num: int
    context: str
    has_designator: bool


@dataclass
class Finding:
    """A single verification finding."""
    code: str              # e.g. GAMMA_NOT_FOUND, JPI_MISMATCH
    severity: str          # "ERROR" or "WARNING"
    line: int
    context: str
    message: str
    quoted: str = ""
    actual: str = ""
    diff_kev: Optional[float] = None


# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------
def dataset_ranges(filepath: Path) -> List[Tuple[int, int]]:
    """Return 1-based [start, end) ranges for datasets in an ENSDF file."""
    with open(filepath, 'r', encoding='utf-8') as fh:
        lines = fh.readlines()

    starts = [
        i for i, line in enumerate(lines, start=1)
        if (len(line) >= 10 and line[5:9] == '    '
            and line[0:5].strip() and line[9:80].strip())
    ]
    if not starts:
        return [(1, len(lines) + 1)]
    if starts[0] > 1:
        starts.insert(0, 1)
    ends = starts[1:] + [len(lines) + 1]
    return list(zip(starts, ends))


def parse_energy_uncertainty(value_str: str, field: str) -> Optional[float]:
    """Convert ENSDF DE digits to an absolute energy uncertainty in keV."""
    digits = field.strip()
    if not digits.isdigit():
        return None
    try:
        value = Decimal(value_str)
    except InvalidOperation:
        return None
    return float(Decimal(digits).scaleb(value.as_tuple().exponent))


def parse_levels(filepath: Path,
                 line_range: Optional[Tuple[int, int]] = None) -> Dict[float, Level]:
    """Parse all L-records and build {energy: Level} dictionary."""
    levels: Dict[float, Level] = {}
    with open(filepath, 'r', encoding='utf-8') as fh:
        for i, line in enumerate(fh, start=1):
            if line_range is not None and not line_range[0] <= i < line_range[1]:
                continue
            if len(line) < 10:
                continue
            # Data L-record: col 6 blank, col 7 blank, col 8 = 'L'
            col6 = line[5:6]   # continuation marker
            col7 = line[6:7]   # must be blank for data records
            col8 = line[7:8]   # record type
            if col6 != ' ' or col7 != ' ' or col8 != 'L':
                continue
            nucid = line[0:5]
            if not nucid.strip():
                continue
            energy_str = line[9:19].strip()
            if not energy_str:
                continue
            try:
                energy = float(energy_str)
            except ValueError:
                continue
            jpi = line[22:39].strip() if len(line) > 39 else line[22:].strip()
            levels[energy] = Level(energy, energy_str, jpi, i,
                                   parse_energy_uncertainty(energy_str, line[19:21]))
    return levels


def parse_gammas(filepath: Path, *, debug: bool = False,
                 line_range: Optional[Tuple[int, int]] = None) -> List[Gamma]:
    """Parse all G-records and build list of Gamma objects."""
    gammas: List[Gamma] = []
    current_level_energy: Optional[float] = None
    with open(filepath, 'r', encoding='utf-8') as fh:
        for i, line in enumerate(fh, start=1):
            if line_range is not None and not line_range[0] <= i < line_range[1]:
                continue
            if len(line) < 10:
                continue
            col6 = line[5:6]
            col7 = line[6:7]
            col8 = line[7:8]
            nucid = line[0:5]
            if not nucid.strip():
                continue
            # L-record: track parent level energy
            if col6 == ' ' and col7 == ' ' and col8 == 'L':
                e_str = line[9:19].strip()
                if e_str:
                    try:
                        current_level_energy = float(e_str)
                    except ValueError:
                        current_level_energy = None
                if debug:
                    print(f"  L-rec line {i}: level={current_level_energy}")
                continue
            # G-record
            if col6 == ' ' and col7 == ' ' and col8 == 'G':
                if current_level_energy is None:
                    continue
                e_str = line[9:19].strip()
                if not e_str:
                    continue
                try:
                    energy = float(e_str)
                except ValueError:
                    continue
                if len(line) > 41 and line[31:32] != ' ':
                    mul = line[31:41].strip()
                else:
                    mul = line[32:41].strip() if len(line) > 41 else ''
                gammas.append(Gamma(
                    energy, e_str, mul, current_level_energy, i,
                    parse_energy_uncertainty(e_str, line[19:21])))
                if debug:
                    print(f"  G-rec line {i}: E={e_str}  M={mul!r}  parent={current_level_energy}")
    return gammas


# ---------------------------------------------------------------------------
# cL J$ comment extraction
# ---------------------------------------------------------------------------
def extract_quoted_refs(
        filepath: Path,
        line_range: Optional[Tuple[int, int]] = None,
) -> Tuple[List[QuotedRef], List[LevelQuote]]:
    """Extract quoted gamma references and level quotations from cL J$ blocks."""
    refs: List[QuotedRef] = []
    level_quotes: List[LevelQuote] = []
    with open(filepath, 'r', encoding='utf-8') as fh:
        lines = fh.readlines()

    in_j_block = False
    block_lines: List[str] = []
    block_start = 0
    current_level: Optional[float] = None

    def flush_block() -> None:
        if block_lines:
            refs.extend(_parse_j_block(block_lines, block_start, current_level))
            level_quotes.extend(
                _find_level_quotes(block_lines, block_start))

    for i, line in enumerate(lines, start=1):
        if line_range is not None and not line_range[0] <= i < line_range[1]:
            continue
        if len(line) < 10:
            if in_j_block:
                flush_block()
                in_j_block = False
                block_lines = []
            continue
        col6 = line[5:6]
        col7 = line[6:7]
        col8 = line[7:8]
        nucid = line[0:5]
        is_cL = col7 == 'c' and col8 == 'L' and nucid.strip() != ''
        is_continuation = col6 != ' '
        if is_cL:
            text = line[9:80] if len(line) >= 80 else line[9:].rstrip('\n')
            if 'J$' in text:
                # New J$ block
                if in_j_block:
                    flush_block()
                in_j_block = True
                block_lines = [text]
                block_start = i
            elif in_j_block and is_continuation:
                # Continuation of current J$ block
                block_lines.append(text)
            elif in_j_block:
                flush_block()
                in_j_block = False
                block_lines = []
        else:
            if in_j_block:
                flush_block()
                in_j_block = False
                block_lines = []
            # Data L-record: the level owning the comments that follow
            if col6 == ' ' and col7 == ' ' and col8 == 'L':
                try:
                    current_level = float(line[9:19])
                except ValueError:
                    current_level = None

    # End of file
    if in_j_block:
        flush_block()
    return refs, level_quotes


_MISSING_LEVEL_TARGET = re.compile(
    r'^\s*(?P<jpi>'
    r'\(\s*\d+(?:/\d+)?[+-]?(?:\s*,\s*\d+(?:/\d+)?[+-]?)*\s*\)[+-]?'
    r'|\d+(?:/\d+)?(?:[+-]|\([+-]\))'
    r'(?:\s*,\s*(?:\(\d+(?:/\d+)?[+-]?\)|\d+(?:/\d+)?(?:[+-]|\([+-]\))))*'
    r')(?=\s|[,;.]|$)'
)


_LEVEL_QUOTE = re.compile(
    r'\b(?:to|from)\s+'
    r'(?P<jpi>(?:\([^()]*\)|[0-9/()+,\- ]){1,24}?)\s*,\s*'
    r'(?P<level>g\.s\.|\d+(?:\.\d+)?)'
    r'(?:-keV)?'
    # A token followed by +/- is another J-pi list item; one followed by |g
    # is a gamma energy, not a quoted level energy.
    r'(?![0-9]|\.[0-9]|[+-]|\|g)'
    r'(?P<suffix>\s+(?:level|resonance)\b)?')


def _find_level_quotes(texts: List[str], line_num: int) -> List[LevelQuote]:
    """Extract every level energy quoted in a cL J$ comment block.

    Scans the whole block, so comments that quote a level without quoting the
    gamma energy (e.g. "E1+M2 |DJ=1 |g to 2+, 2128 level") are covered too.
    """
    full = re.sub(r'\s+', ' ', ' '.join(text.strip() for text in texts))
    quotes: List[LevelQuote] = []
    for match in _LEVEL_QUOTE.finditer(full):
        quotes.append(LevelQuote(
            jpi=match.group('jpi').strip(' ,;'),
            level_str=match.group('level'),
            line_num=line_num,
            context=match.group(0).strip(' ,;'),
            has_designator=bool(match.group('suffix')),
        ))
    return quotes


def _parse_j_block(texts: List[str], start_line: int,
                  block_level: Optional[float] = None) -> List[QuotedRef]:
    """Parse references, retaining J-pi endpoints that omit a level energy."""
    full = ' '.join(text.strip() for text in texts)
    full = re.sub(r'\s+', ' ', full)
    full = full.replace('ground state', 'g.s.')

    results: List[QuotedRef] = []
    seen: set[Tuple[str, str, str, str, str]] = set()

    gamma_pattern = re.compile(r'(\d+(?:\.\d+)?)\|g(?:\(\|q\))?')
    gamma_matches = list(gamma_pattern.finditer(full))

    def parse_target(text: str) -> Optional[Tuple[str, str, float]]:
        text = text.lstrip(' ,;')

        match = re.match(
            r'(?P<jpi>[0-9/()+\-, ]{1,24}?)\s*,?\s*(?P<level>g\.s\.)(?=\s|[,;(]|$)',
            text,
        )
        if match:
            return match.group('jpi').strip(' ,;'), 'g.s.', 0.0

        match = re.match(
            r'(?P<jpi>\d+(?:/\d+)?[+-]?)\s*,\s*'
            r'(?P<level>\d+(?:\.\d+)?)(?!\.\d)'
            r'(?:\s+(?:level|resonance))?',
            text,
        )
        if match:
            level_str = match.group('level')
            return match.group('jpi'), level_str, float(level_str)

        match = re.match(
            r'(?P<level>\d+(?:\.\d+)?)(?!\.\d)\s*,\s*(?P<jpi>[^;.]+'
            r'?)(?:\s+(?:level|resonance))?(?=$|[,;.]|\s+(?:and|but|which|in|rules|'
            r'disfavors|favors|gives|based|from))',
            text,
        )
        if match:
            level_str = match.group('level')
            return match.group('jpi').strip(' ,;'), level_str, float(level_str)

        # Pattern 3a: jpi LEVEL-keV [level|resonance]  (no comma, ENSDF standard style)
        # e.g. "2+ 811-keV level", "3+ 2134-keV level", "(9+) 6841-keV level",
        #      "10(+) 7243-keV level", "5 4215-keV"
        # Must come before comma patterns to avoid matching commas in parentheses.
        match = re.match(
            r'(?P<jpi>'
            r'\(?\d+(?:/\d+)?\)?[+-]?\(?\d*(?:/\d+)?\)?'
            r'|'
            r'[+-]?\(?\d+(?:/\d+)?\(?[+-]?\)?'
            r')'
            r'\s+'
            r'(?P<level>\d+(?:\.\d+)?)'
            r'-keV\s*'
            r'(?:level|resonance)?',
            text,
        )
        if match:
            level_str = match.group('level')
            return match.group('jpi').strip(' ,;'), level_str, float(level_str)

        # Pattern 3b: jpi, level (comma-separated). A parenthesised Jpi list
        # such as "(3,4)" is consumed as one token so its internal comma is not
        # mistaken for the separator before the level energy.
        match = re.match(
            r'(?P<jpi>(?:\([^()]*\)|[0-9/()+,\- ]){1,24}?)\s*,\s*'
            r'(?P<level>\d+(?:\.\d+)?)(?!\.\d)'
            r'(?:\s+(?:level|resonance))?',
            text,
        )
        if match:
            level_str = match.group('level')
            return match.group('jpi').strip(' ,;'), level_str, float(level_str)

        return None

    for index, gamma_match in enumerate(gamma_matches):
        ge_str = gamma_match.group(1)
        next_start = gamma_matches[index + 1].start() if index + 1 < len(gamma_matches) else len(full)
        span = full[gamma_match.end():next_start]
        direction_match = re.search(r'\b(to|from)\b', span)
        if not direction_match:
            continue

        direction = direction_match.group(1)
        between = span[:direction_match.start()]
        after_direction = span[direction_match.end():]

        target = parse_target(after_direction)
        missing_level_identifier = target is None
        if missing_level_identifier:
            missing_target = _MISSING_LEVEL_TARGET.match(after_direction)
            if missing_target is None:
                continue
            jpi = missing_target.group('jpi').strip(' ,;')
            level_str = ''
            level_energy = None
        else:
            jpi, level_str, level_energy = target

        multipolarity: Optional[str] = None
        cleaned_between = between.replace('(|q)', ' ').strip(' ,;')
        if cleaned_between:
            token = cleaned_between.split(',', 1)[0].strip()
            if (token and token not in {'DJ', 'RUL'}
                    and not token.startswith('|DJ=')
                    and not re.match(r'\(I[|=]', token)):
                multipolarity = token

        context = full[gamma_match.start():next_start].strip(' ,;')
        key = (ge_str, direction, jpi, level_str, context)
        if key in seen:
            continue
        seen.add(key)

        results.append(QuotedRef(
            gamma_energy_str=ge_str,
            gamma_energy=float(ge_str),
            multipolarity=multipolarity,
            direction=direction,
            level_energy_str=level_str,
            level_energy=level_energy,
            jpi=jpi,
            line_num=start_line,
            context=context,
            block_level=block_level,
            missing_level_identifier=missing_level_identifier,
        ))

    return results


# ---------------------------------------------------------------------------
# Record look-up helpers
# ---------------------------------------------------------------------------
def find_closest_level(levels: Dict[float, Level], energy: float,
                       window: float) -> Optional[Level]:
    """Return the closest Level within *window* keV, or None."""
    best: Optional[Level] = None
    best_diff = float('inf')
    for e, lvl in levels.items():
        d = abs(e - energy)
        if d <= window and d < best_diff:
            best_diff = d
            best = lvl
    return best


def find_closest_gamma(gammas: List[Gamma], energy: float,
                       window: float,
                       parent_energy: Optional[float] = None) -> Optional[Gamma]:
    """Return closest Gamma within *window*, scoped to its parent level."""
    candidates = gammas
    if parent_energy is not None:
        candidates = [g for g in gammas
                      if abs(g.parent_energy - parent_energy) <= window]
    best: Optional[Gamma] = None
    best_diff = float('inf')
    for g in candidates:
        d = abs(g.energy - energy)
        if d <= window and d < best_diff:
            best_diff = d
            best = g
    return best


def find_gamma_to_level(gammas: List[Gamma], energy: float,
                        level_energy: float, window: float) -> Optional[Gamma]:
    """Find an explicitly quoted deexciting Gamma by final level, then E?."""
    candidates = [
        g for g in gammas
        if (abs(g.energy - energy) <= window
            and abs((g.parent_energy - level_energy) - g.energy) <= window)
    ]
    return min(candidates, key=lambda g: abs(g.energy - energy), default=None)


# ---------------------------------------------------------------------------
# Multipolarity equivalence
# ---------------------------------------------------------------------------
# A measured D/Q composition fixes the multipole orders and ΔJ but not the
# electromagnetic character. Once the character is fixed -- by RUL or by the
# level scheme -- the record's M field holds a character form, while a cL J$
# argument legitimately quotes the measured form it was derived from, e.g.
# "D, |DJ=1" for an "(E1)" record. Such pairs describe the same transition.
MEASURED_TO_CHARACTER: Dict[str, Tuple[str, ...]] = {
    'D': ('E1', 'M1', '(E1)', '(M1)', '[E1]', '[M1]',
          '[E1,M1]', '[M1,E1]'),
    'Q': ('E2', 'M2', '(E2)', '(M2)', '[E2]', '[M2]',
          '[E2,M2]', '[M2,E2]'),
    'D+Q': ('E1+M2', 'M1+E2', '(E1+M2)', '(M1+E2)', '[E1+M2]', '[M1+E2]',
            '[E1+M2,M1+E2]', '[M1+E2,E1+M2]', '[M1,E2]', '[E2,M1]'),
    'D(+Q)': ('E1(+M2)', 'M1(+E2)', '(E1(+M2))', '(M1(+E2))', '[E1(+M2)]',
              '[M1(+E2)]', '[E1(+M2),M1(+E2)]', '[M1(+E2),E1(+M2)]'),
}


def _dominant_multipolarity(value: str) -> str:
    """Leading (dominant) multipole of an M field: 'E1(+M2)' -> 'E1'."""
    return re.split(r'[+(]', value.strip().lstrip('(['))[0].strip()


def multipolarity_equivalent(first: str, second: str) -> bool:
    """True when a measured D/Q form and its character form agree.

    The two strings must describe the same multipole orders; they may differ
    only in whether the electromagnetic character is stated.
    """
    a, b = first.strip(), second.strip()
    if a == b:
        return True
    for measured, characters in MEASURED_TO_CHARACTER.items():
        if ((a == measured and b in characters)
                or (b == measured and a in characters)):
            return True
    # a comment may quote only the dominant component of a mixed multipolarity
    # (e.g. "E1" for a G-record whose M field is "E1(+M2)")
    return a == _dominant_multipolarity(b) or b == _dominant_multipolarity(a)


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------
def verify(refs: List[QuotedRef], levels: Dict[float, Level],
           gammas: List[Gamma], window: float) -> List[Finding]:
    """Cross-check every QuotedRef against L/G-records."""
    findings: List[Finding] = []

    for ref in refs:
        if ref.missing_level_identifier:
            findings.append(Finding(
                code='MISSING_LEVEL_ENERGY', severity='ERROR',
                line=ref.line_num, context=ref.context,
                message=(f'Quoted {ref.direction} J-pi "{ref.jpi}" without '
                         f'a specific level energy or g.s. designation'),
                quoted=ref.jpi,
            ))

        # --- Gamma energy: identify its parent level before matching E? ---
        if ref.missing_level_identifier and ref.direction == 'from':
            g = None
        elif ref.direction == 'to':
            parent_energy = ref.block_level
            g = find_closest_gamma(gammas, ref.gamma_energy, window,
                                   parent_energy)
            if ref.level_energy is not None:
                if (g is not None
                        and abs((g.parent_energy - ref.level_energy) - g.energy)
                        <= window):
                    pass
                else:
                    g = find_gamma_to_level(gammas, ref.gamma_energy,
                                            ref.level_energy, window) or g
        else:
            g = find_closest_gamma(gammas, ref.gamma_energy, window,
                                   ref.level_energy)
        if g is None:
            if not ref.missing_level_identifier:
                findings.append(Finding(
                    code='GAMMA_NOT_FOUND', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=f'No G-record within {window} keV of '
                            f'{ref.gamma_energy_str} keV',
                    quoted=ref.gamma_energy_str,
                ))
        else:
            # Gamma energy must match EXACTLY character-for-character
            if g.energy_str != ref.gamma_energy_str:
                findings.append(Finding(
                    code='GAMMA_ENERGY_MISMATCH', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=(f'Quoted "{ref.gamma_energy_str}" keV, '
                             f'G-record has "{g.energy_str}" keV'),
                    quoted=ref.gamma_energy_str,
                    actual=g.energy_str,
                    diff_kev=abs(g.energy - ref.gamma_energy),
                ))
            # else: exact match — no finding needed

        # --- Multipolarity ---
        if ref.multipolarity is not None and g is not None:
            # A measured form and the character form derived from it describe
            # the same transition, so they are not a mismatch.
            if not multipolarity_equivalent(ref.multipolarity, g.multipolarity):
                findings.append(Finding(
                    code='MULTIPOLARITY_MISMATCH', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=(f'Quoted "{ref.multipolarity}", '
                             f'G-record M field is "{g.multipolarity}"'),
                    quoted=ref.multipolarity,
                    actual=g.multipolarity,
                ))

        # --- Level energy ---
        if (ref.level_energy is not None
                and not ref.missing_level_identifier):
            lvl = find_closest_level(levels, ref.level_energy, window)
            if lvl is None:
                findings.append(Finding(
                    code='LEVEL_NOT_FOUND', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=(f'No L-record within {window} keV of '
                             f'{ref.level_energy_str} keV'),
                    quoted=ref.level_energy_str,
                ))
            else:
                # Level energy must match EXACTLY character-for-character
                # EXCEPTION: g.s. notation in comments is equivalent to 0.0 in data
                # (ENSDF convention: ground state written as g.s. in comments)
                is_ground_state_match = (
                    ref.level_energy_str == 'g.s.' and lvl.energy == 0.0
                )
                if not is_ground_state_match and lvl.energy_str != ref.level_energy_str:
                    findings.append(Finding(
                        code='LEVEL_ENERGY_MISMATCH', severity='ERROR',
                        line=ref.line_num, context=ref.context,
                        message=(f'Quoted "{ref.level_energy_str}" keV, '
                                 f'L-record has "{lvl.energy_str}" keV'),
                        quoted=ref.level_energy_str,
                        actual=lvl.energy_str,
                        diff_kev=abs(lvl.energy - ref.level_energy),
                    ))
                # Check J-pi against this level
                if lvl.jpi != ref.jpi:
                    findings.append(Finding(
                        code='JPI_MISMATCH', severity='ERROR',
                        line=ref.line_num, context=ref.context,
                        message=(f'Quoted J-pi "{ref.jpi}", '
                                 f'L-record J field is "{lvl.jpi}"'),
                        quoted=ref.jpi,
                        actual=lvl.jpi,
                    ))
        elif (ref.level_energy_str == 'g.s.'
              and not ref.missing_level_identifier):
            # Ground state: find level at 0 keV
            lvl = find_closest_level(levels, 0.0, window)
            if lvl is not None and lvl.jpi != ref.jpi:
                findings.append(Finding(
                    code='JPI_MISMATCH', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=(f'Quoted J-pi "{ref.jpi}" for g.s., '
                             f'L-record J field is "{lvl.jpi}"'),
                    quoted=ref.jpi,
                    actual=lvl.jpi,
                ))

        # --- Energy conservation uses the matched transition's endpoints ---
        if g is not None and ref.level_energy is not None:
            if ref.direction == 'to':
                initial_level = g.parent_energy
                final_level = ref.level_energy
            else:
                initial_level = ref.level_energy
                final_level = ref.block_level
            if final_level is None:
                continue
            deviation = abs(abs(initial_level - final_level)
                            - ref.gamma_energy)
            uncertainty_terms = [g.energy_uncertainty]
            if ref.direction == 'to':
                parent = find_closest_level(levels, g.parent_energy, window)
                if parent is not None:
                    uncertainty_terms.append(parent.energy_uncertainty)
                final = find_closest_level(levels, final_level, window)
                if final is not None:
                    uncertainty_terms.append(final.energy_uncertainty)
            else:
                parent = find_closest_level(levels, initial_level, window)
                final = find_closest_level(levels, final_level, window)
                if parent is not None:
                    uncertainty_terms.append(parent.energy_uncertainty)
                if final is not None:
                    uncertainty_terms.append(final.energy_uncertainty)
            combined_uncertainty = math.sqrt(sum(
                uncertainty ** 2 for uncertainty in uncertainty_terms
                if uncertainty is not None))
            deviation = max(0.0, deviation - combined_uncertainty)
            if deviation > 5.0:
                findings.append(Finding(
                    code='ENERGY_CONSERVATION_ERROR', severity='ERROR',
                    line=ref.line_num, context=ref.context,
                    message=(f'{ref.gamma_energy_str}|g between '
                             f'{ref.block_level} and {ref.level_energy_str} keV '
                             f'deviates by {deviation:.2f} keV'),
                    diff_kev=deviation,
                ))
            elif deviation > 2.0:
                findings.append(Finding(
                    code='ENERGY_CONSERVATION_WARNING', severity='WARNING',
                    line=ref.line_num, context=ref.context,
                    message=(f'{ref.gamma_energy_str}|g between '
                             f'{ref.block_level} and {ref.level_energy_str} keV '
                             f'deviates by {deviation:.2f} keV'),
                    diff_kev=deviation,
                ))

    return findings


def verify_level_quotes(quotes: List[LevelQuote], levels: Dict[float, Level],
                        window: float) -> List[Finding]:
    """Check every quoted level energy against the L-records."""
    findings: List[Finding] = []
    for quote in quotes:
        level_str = quote.level_str.replace('-keV', '')
        is_gs = level_str == 'g.s.'
        if not is_gs and not quote.has_designator:
            findings.append(Finding(
                code='MISSING_LEVEL_SUFFIX', severity='ERROR',
                line=quote.line_num, context=quote.context,
                message=(f'Quoted level "{level_str}" is not followed by '
                         f'the designator "level"'),
                quoted=level_str,
            ))
        energy = 0.0 if is_gs else float(level_str)
        lvl = find_closest_level(levels, energy, window)
        if lvl is None:
            findings.append(Finding(
                code='LEVEL_NOT_FOUND', severity='ERROR',
                line=quote.line_num, context=quote.context,
                message=(f'No L-record within {window} keV of '
                         f'{level_str} keV'),
                quoted=level_str,
            ))
            continue
        # g.s. in comments is equivalent to 0.0 in the data records
        if not is_gs and lvl.energy_str != level_str:
            findings.append(Finding(
                code='LEVEL_ENERGY_MISMATCH', severity='ERROR',
                line=quote.line_num, context=quote.context,
                message=(f'Quoted "{level_str}" keV, '
                         f'L-record has "{lvl.energy_str}" keV'),
                quoted=level_str,
                actual=lvl.energy_str,
                diff_kev=abs(lvl.energy - energy),
            ))
        if quote.jpi and lvl.jpi != quote.jpi:
            findings.append(Finding(
                code='JPI_MISMATCH', severity='ERROR',
                line=quote.line_num, context=quote.context,
                message=(f'Quoted J-pi "{quote.jpi}", '
                         f'L-record J field is "{lvl.jpi}"'),
                quoted=quote.jpi,
                actual=lvl.jpi,
            ))
    return findings


def dedupe(findings: List[Finding]) -> List[Finding]:
    """Drop findings reported by both the gamma and the block-level scan."""
    seen: set[Tuple[str, int, str, str]] = set()
    unique: List[Finding] = []
    for finding in findings:
        key = (finding.code, finding.line, finding.quoted, finding.actual)
        if key not in seen:
            seen.add(key)
            unique.append(finding)
    return unique


# ---------------------------------------------------------------------------
# Quadruple mapping: X record <-> file name <-> file line 1 <-> comment quotation
# ---------------------------------------------------------------------------
_NUC = r'\{\+(?:\d+|nat)\}[A-Z][a-z]?'
_GROUP = (r'\((?:pol )?(?:' + _NUC + r'|p|n|d|t|e|HI|\|a|\|g|\|p\{\+[+-]\}|\|m\{\+-\}),'
          r'[^()]*\)')
_REACTION = re.compile(
    r'(?<![A-Za-z|])(?P<target>(?:\{\+(?:\d+|nat)\})?(?P<element>[A-Z][a-z]?))'
    r'(?P<groups>' + _GROUP + r'(?:, ?' + _GROUP + r')*)'
    r'(?P<suffix>(?::[a-z]+)?(?: E=(?:thermal|[\d.]+ [kMG]?eV))?)'
)
_BARE = re.compile(r'(?<![A-Za-z0-9}\),])(?<!\), )' + _GROUP)
_DECAY = re.compile(
    r'\{\+(?P<mass>\d+)\}(?P<element>[A-Z][a-z]?) '
    r'(?P<mode>\|b\{\+-\}(?:\d?n)?|\|e\+\|b\{\+\+\}p?|\|b\{\+\+\}p?|\|ep|\|e|\|a|IT)[ -]decay'
    r'(?::(?P<mixed>mixed)| \((?:T\{-1/2\}=)?'
    r'(?P<half>[\d.]+ (?i:\|ms|ms|us|ns|ps|min|s|m|h|d|y))(?:[,;][^()]*)?\))?'
)
_ALL_CAPS = re.compile(
    r'\b\d{1,3}[A-Z]{1,2}\([^()]*,[^()]*\)|[A-Z][a-z]?\(\d{1,3}[A-Z]{1,2},[^()]*\)'
    r'|\}[A-Z][a-z]?\((?:POL )?[PNDTAEG],[PNDTAEG\']+\)|COULOMB EXCITATION'
    r'|\b(?:B-N|B-2N|B-|EC\+B\+|ECP|EC|IT) DECAY\b')
_DECAY_DSID = re.compile(
    r'^(?P<parent>\d+[A-Z]{1,2}) (?P<mode>\S+) DECAY'
    r'(?::(?P<mixed>\S+)| \((?P<half>[^)]*)\))?')
_MODES = {'|b{+-}': {'B-'}, '|b{+-}n': {'B-N'}, '|b{+-}2n': {'B-2N'},
          '|e+|b{++}': {'EC+B+'}, '|e+|b{++}p': {'ECP'}, '|ep': {'ECP'},
          '|b{++}': {'B+', 'EC+B+'}, '|b{++}p': {'B+P', 'ECP'},
          '|e': {'EC', 'EC+B+'}, '|a': {'A'}, 'IT': {'IT'}}


def _dsid(line: str) -> str:
    return line.rstrip('\r\n').ljust(80)[9:39].rstrip()


def _to_dsid(quote: str) -> str:
    """Turn a comment quotation back into DSID spelling (spaces removed)."""
    for old, new in (('|p{++}', 'PI+'), ('|p{+-}', 'PI-'), ('|m{+-}', 'MU-'),
                     ('|a', 'A'), ('|g', 'G'), ('|n', 'NU')):
        quote = quote.replace(old, new)
    quote = re.sub(r'\{\+([^}]*)\}', r'\1', quote)
    return re.sub(r'\s+', '', quote).upper()


def _split_reaction(key: str) -> Tuple[str, set, str]:
    """Split a normalized DSID into target, reaction groups, and suffix."""
    target = key.split('(', 1)[0]
    groups = set(re.findall(r'\([^()]*\)', key))
    return target, groups, key[key.rfind(')') + 1:].strip(',')


def _name_matches(dsid: str, filename: str) -> bool:
    """File name after the nuclide prefix must spell the DSID."""
    stem = filename.split('_', 1)[-1][:-len('.ens')].lower()
    text = (dsid.lower().replace('coulomb excitation', 'coulex')
            .replace(' b- decay', ' beta decay').replace("'", 'p'))
    if stem.startswith('ng_') and '(n,g)' in text:  # (n,g) files omit the target
        text = text[text.find('(') + 1:]

    def squash(value: str) -> str:
        return re.sub(r'[^a-z0-9+-]', '', value.lower())

    return squash(text) == squash(stem)


def _record_comments(lines: List[str]):
    """Yield (text, line_of_offset) for comments attached to a record type.

    General 'c' comments (discovery, production, mass) and cQ are not dataset
    quotations and are skipped.
    """
    text, marks = '', []
    for num, line in enumerate(lines + [''], start=1):
        is_comment = len(line) > 9 and line[6] == 'c' and line[7] not in ' Q'
        if not (is_comment and line[5] != ' ' and text):
            if text:
                yield (text, lambda off, m=marks: [n for o, n in m if o <= off][-1])
            text, marks = '', []
        if is_comment:
            body = line[9:].strip()
            if not text:
                body = body[body.find('$') + 1:]
            text = f'{text} {body}' if text else body
            marks.append((len(text) - len(body), num))


def check_dataset_mapping(adopted: Path) -> Tuple[List[Finding], List[str]]:
    """Cross-check X records, dataset files, and quotations; return a map too."""
    findings: List[Finding] = []

    def report(code, line, context, message, severity='ERROR'):
        findings.append(Finding(code, severity, line, context, message, quoted=context))

    lines = adopted.read_text(encoding='utf-8', errors='replace').splitlines()
    nucid = lines[0][:5]
    prefix = adopted.name.split('_', 1)[0]
    xrefs = [(line[8], _dsid(line), num) for num, line in enumerate(lines, start=1)
             if re.match(r'^.{5}  X', line)]
    files: Dict[str, str] = {}  # dataset file name -> line 1
    for path in sorted(adopted.parent.glob('*.ens')):
        name = path.name.lower()
        if path.name == adopted.name or 'xundl' in name or 'comment' in name:
            continue
        with open(path, encoding='utf-8', errors='replace') as handle:
            files[path.name] = handle.readline().rstrip('\r\n')

    for index, (label, dsid, num) in enumerate(xrefs):
        if any(label == l or dsid == d for l, d, _ in xrefs[:index]):
            report('XREF_DUPLICATE', num, f'{label} {dsid}',
                   'X record repeats an earlier label or DSID')

    rows, used = [], set()
    for label, dsid, num in xrefs:
        same_line1 = [n for n, first in files.items() if _dsid(first) == dsid]
        same_name = [n for n in files if _name_matches(dsid, n)]
        name = (same_line1 or same_name or ['** NO FILE **'])[0]
        used.update(same_line1 or same_name[:1])
        line1_ok = len(same_line1) == 1 and files[name][:5] == nucid
        name_ok = name in same_name and name.split('_', 1)[0] == prefix
        if not line1_ok:
            found = f'{name} has "{files[name][:39].rstrip()}"' if name in files else 'no file'
            report('LINE1_MISMATCH', num, dsid,
                   f'Exactly one file must carry "{nucid} {dsid}" on line 1; {found}')
        if name in files and not name_ok:
            report('FILE_NAME_MISMATCH', num, name,
                   f'File name must be "{prefix}_" followed by the spelling of "{dsid}"')
        rows.append([label, dsid, name, 'ok' if name_ok else 'FAIL',
                     'ok' if line1_ok else 'FAIL'])
    for name, first in files.items():
        if name not in used:
            report('FILE_NO_XREF', 1, name, f'Line-1 DSID "{_dsid(first)}" has no X record')

    counts = {dsid: 0 for _, dsid, _ in xrefs}
    keys = {re.sub(r'\s+', '', d).upper().rstrip(','): d for d in counts}

    def settle(candidates, quote, num):
        if len(candidates) == 1:
            counts[candidates[0]] += 1
        elif candidates:
            report('QUOTE_AMBIGUOUS', num, quote,
                   'Fits several X records: ' + '; '.join(candidates), 'WARNING')
        else:
            # "(beam,X)" and unlisted Coulomb excitation are usually literature
            report('QUOTE_NO_XREF', num, quote, 'No X record has this dataset',
                   'WARNING' if quote.endswith(',X)') or quote.lower().startswith('coulomb')
                   else 'ERROR')

    for text, line_at in _record_comments(lines):
        for match in _ALL_CAPS.finditer(text):
            report('QUOTE_NOT_ENSDF_STYLE', line_at(match.start()), match.group(0),
                   'Dataset name copied in all caps; write it in ENSDF style')
        for match in _BARE.finditer(text):
            report('QUOTE_NO_TARGET', line_at(match.start()), match.group(0),
                   'Reaction quoted without its target')
        for match in _REACTION.finditer(text):
            if match.group('element').upper() not in Z:
                continue
            quote, num = match.group(0), line_at(match.start())
            key = _to_dsid(quote)
            if key in keys:
                counts[keys[key]] += 1
                continue
            target, groups, suffix = _split_reaction(key)
            candidates = []
            for full, dsid in keys.items():
                t, g, s = _split_reaction(full)
                if t == target and groups <= g and (not suffix or suffix == s):
                    candidates.append(dsid)
            settle(candidates, quote, num)
            if len(candidates) == 1:
                report('QUOTE_SHORTENED', num, quote,
                       f'Shorter than "{candidates[0]}"; confirm the value comes '
                       'from this part alone', 'WARNING')
        for match in _DECAY.finditer(text):
            parent = (match['mass'] + match['element']).upper()
            half = match['mixed'] or match['half'] or ''
            half = half.replace('|ms', 'us').replace('min', 'm')
            candidates = []
            for _, dsid, _ in xrefs:
                x = _DECAY_DSID.match(dsid)
                if (x and x['parent'] == parent and x['mode'] in _MODES.get(match['mode'], ())
                        and (not half or _to_dsid(half) == _to_dsid(x['mixed'] or x['half'] or ''))):
                    candidates.append(dsid)
            settle(candidates, match.group(0), line_at(match.start()))
        for match in re.finditer(r'[Cc]oulomb [Ee]xcitation', text):
            settle([d for d in counts if d.startswith('COULOMB EXCITATION')],
                   match.group(0), line_at(match.start()))

    grouped: Dict[Tuple[str, str, str], List[Finding]] = {}
    for finding in findings:
        grouped.setdefault((finding.code, finding.context, finding.message), []).append(finding)
    for group in grouped.values():
        if len(group) > 1:
            numbers = ', '.join(str(n) for n in sorted({f.line for f in group}))
            group[0].message += f' ({len(group)} times; lines {numbers})'

    table = [f'  {"ID":<3}{"X record DSID":<32}{"File name":<46}{"Name":<6}'
             f'{"Line 1":<8}Quotes']
    table += [f'  {label:<3}{dsid:<32}{name:<46}{name_ok:<6}{line1_ok:<8}{counts[dsid]}'
              for label, dsid, name, name_ok, line1_ok in rows]
    return [group[0] for group in grouped.values()], table


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def print_report(filepath: Path, findings: List[Finding],
                 n_refs: int, n_levels: int, n_gammas: int) -> None:
    """Print human-readable verification report."""
    errors = [f for f in findings if f.severity == 'ERROR']
    warnings = [f for f in findings if f.severity == 'WARNING']

    print()
    print('=' * 80)
    print(f'{BOLD}ENSDF Comment Quoted Values Cross-Check Report{RESET}')
    print(f'File: {filepath}')
    print(f'Levels: {n_levels}   Gammas: {n_gammas}   '
          f'Quoted references: {n_refs}')
    print('=' * 80)
    print()
    print(f'  ERRORS: {len(errors)}   WARNINGS: {len(warnings)}')
    print()

    if errors:
        print('-' * 80)
        print(f'{RED}{BOLD}ERRORS{RESET}')
        print('-' * 80)
        for i, f in enumerate(errors, 1):
            print(f'  {RED}#{i} [{f.code}]{RESET}  line {f.line}')
            print(f'      {f.message}')
            print(f'      Context: {f.context}')
            print()

    if warnings:
        print('-' * 80)
        print(f'{YELLOW}{BOLD}WARNINGS{RESET}')
        print('-' * 80)
        for i, f in enumerate(warnings, 1):
            print(f'  {YELLOW}#{i} [{f.code}]{RESET}  line {f.line}')
            print(f'      {f.message}')
            print(f'      Context: {f.context}')
            print()

    print('=' * 80)
    if errors:
        print(f'{RED}RESULT: {len(errors)} error(s) found — all must be fixed{RESET}')
    elif warnings:
        print(f'{YELLOW}RESULT: No errors; {len(warnings)} warning(s) to review{RESET}')
    else:
        print(f'{GREEN}RESULT: All quoted values match records exactly.{RESET}')
    print('=' * 80)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description='Cross-check quoted values in ENSDF cL J$ comments '
                    'against L-record and G-record data fields.',
    )
    p.add_argument('file', type=Path,
                   help='Path to the ENSDF .ens file')
    p.add_argument('--tolerance', type=float, default=1.0,
                   metavar='KEV',
                   help='Search window in keV for finding matching records '
                        '(default: 1.0). Does NOT define acceptance criteria.')
    p.add_argument('--debug', action='store_true',
                   help='Print verbose parser diagnostics')
    p.add_argument('--mapping-only', action='store_true',
                   help='Adopted file: check only the dataset mapping')
    return p


def main() -> None:
    args = build_parser().parse_args()
    filepath: Path = args.file
    window: float = args.tolerance

    if not filepath.exists():
        print(f'Error: file not found: {filepath}', file=sys.stderr)
        sys.exit(2)

    # Parse and verify one dataset at a time; merged files reuse energies.
    print(f'Parsing {filepath.name} ...')
    ranges = dataset_ranges(filepath)
    findings: List[Finding] = []
    n_levels = n_gammas = n_refs = n_level_quotes = 0
    for line_range in ([] if args.mapping_only else ranges):
        levels = parse_levels(filepath, line_range)
        gammas = parse_gammas(filepath, debug=args.debug,
                              line_range=line_range)
        refs, level_quotes = extract_quoted_refs(filepath, line_range)
        n_levels += len(levels)
        n_gammas += len(gammas)
        n_refs += len(refs)
        n_level_quotes += len(level_quotes)
        findings.extend(verify(refs, levels, gammas, window))
        findings.extend(verify_level_quotes(level_quotes, levels, window))
    findings = dedupe(findings)

    with open(filepath, encoding='utf-8', errors='replace') as fh:
        is_adopted = _dsid(fh.readline()).startswith('ADOPTED LEVELS')
    if args.mapping_only and not is_adopted:
        print(f'Error: --mapping-only needs an adopted file: {filepath}', file=sys.stderr)
        sys.exit(2)
    if is_adopted:
        mapping_findings, rows = check_dataset_mapping(filepath)
        findings.extend(mapping_findings)
        print('\n' + '\n'.join(rows))
    print(f'  Dataset sections: {len(ranges)}')
    print(f'  Levels: {n_levels}    Gammas: {n_gammas}')
    print(f'  Quoted references: {n_refs}'
          f'    Level quotes: {n_level_quotes}')

    # Report
    print_report(filepath, findings, n_refs, n_levels, n_gammas)

    # Exit code: 1 if errors, 0 otherwise
    has_errors = any(f.severity == 'ERROR' for f in findings)
    sys.exit(1 if has_errors else 0)


if __name__ == '__main__':
    main()
