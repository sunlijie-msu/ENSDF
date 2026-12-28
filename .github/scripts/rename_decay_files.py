"""Add the decay parent to beta/EC decay .ens file names; contents remain unchanged.

Cr60_beta_decay.ens      -> Cr60_60v_beta_decay.ens
Cu60_ec_decay.ens        -> Cu60_60zn_ec_decay.ens
Ni60_ec+b+_decay_1_s.ens -> Ni60_60cu_ec+b+_decay_1_s.ens

The parent comes from the identification record (first line) of each file.
Only .ens files inside the ENSDF repository are processed, excluding XUNDL,
old and raw folders, hidden folders, and xundl files.
Renames by default; use --dry-run to preview without renaming.

Usage: python .github\\scripts\\rename_decay_files.py [PATH ...] [--dry-run]
PATH defaults to the whole repository.
"""

import argparse
import re
from pathlib import Path

# Names that already carry a parent (or b-n, ecp, it, ...) do not match.
NAME = re.compile(
    r"^(?P<nuclide>(?P<element>[A-Z][a-z]?)(?P<mass>\d+))_"
    r"(?P<decay>(?P<mode>beta|ec|ec\+b\+)_decay(?:_.*)?\.ens)$"
)
DSID = re.compile(
    r"^(?P<parent>(?P<mass>\d+)(?P<element>[A-Z]{1,2}))\s+(?P<mode>B-|EC\+B\+|EC)\s+DECAY\b"
)
DSID_MODES = {"beta": {"B-"}, "ec": {"EC", "EC+B+"}, "ec+b+": {"EC+B+"}}
ELEMENTS = """
H HE LI BE B C N O F NE NA MG AL SI P S CL AR K CA SC TI V CR MN FE CO NI CU ZN
GA GE AS SE BR KR RB SR Y ZR NB MO TC RU RH PD AG CD IN SN SB TE I XE CS BA LA
CE PR ND PM SM EU GD TB DY HO ER TM YB LU HF TA W RE OS IR PT AU HG TL PB BI PO
AT RN FR RA AC TH PA U NP PU AM CM BK CF ES FM MD NO LR RF DB SG BH HS MT DS RG
CN NH FL MC LV TS OG
""".split()
Z = {symbol: number for number, symbol in enumerate(ELEMENTS, start=1)}
ROOT = Path(__file__).resolve().parents[2]
SKIP_FOLDERS = {"xundl", "old", "raw"}


def in_scope(file):
    if not file.is_relative_to(ROOT) or "xundl" in file.name.lower():
        return False
    # A link or junction could lead into an excluded file.
    if file.resolve() != file:
        return False
    folders = file.relative_to(ROOT).parts[:-1]
    return not any(f.startswith(".") or f.lower() in SKIP_FOLDERS for f in folders)


def find_files(paths):
    for path in (Path(p).resolve() for p in paths):
        if not path.exists():
            print(f"SKIP  {path}: not found")
            continue
        files = [path] if path.is_file() else sorted(path.rglob("*.ens"))
        yield from filter(in_scope, files)


def new_name(file):
    """Return (new file name, None), (None, reason), or (None, None) if not a target."""
    name = NAME.match(file.name)
    if not name:
        return None, None
    with file.open(encoding="ascii", errors="replace") as handle:
        header = handle.readline()
    nucid, dataset_id = header[:5].strip(), header[9:39]
    if "XUNDL" in header.upper():
        return None, "XUNDL dataset"
    dsid = DSID.match(dataset_id)
    # Parent has the daughter's mass number; Z is one lower for B-, one higher for EC.
    step = -1 if name["mode"] == "beta" else 1
    if (
        nucid != name["mass"] + name["element"].upper()
        or not dsid
        or dsid["mass"] != name["mass"]
        or dsid["mode"] not in DSID_MODES[name["mode"]]
        or Z.get(dsid["element"], -99) - Z.get(name["element"].upper(), -99) != step
    ):
        return None, f"ID record '{header[:39].strip()}' does not match the file name"
    return f"{name['nuclide']}_{dsid['parent'].lower()}_{name['decay']}", None


def main():
    parser = argparse.ArgumentParser(description="Add the decay parent to decay file names.")
    parser.add_argument("paths", nargs="*", default=[ROOT], help=".ens files or folders")
    parser.add_argument("--dry-run", action="store_true", help="preview without renaming")
    args = parser.parse_args()

    count = 0
    for file in find_files(args.paths):
        name, problem = new_name(file)
        if problem:
            print(f"SKIP  {file}: {problem}")
        if not name:
            continue
        target = file.with_name(name)
        if target.exists():
            print(f"SKIP  {file}: {name} already exists")
            continue
        if not args.dry_run:
            file.rename(target)
        print(f"{'WOULD RENAME' if args.dry_run else 'RENAMED'}  {file} -> {name}")
        count += 1
    print(f"{count} file(s) {'to rename' if args.dry_run else 'renamed'}")


if __name__ == "__main__":
    main()
