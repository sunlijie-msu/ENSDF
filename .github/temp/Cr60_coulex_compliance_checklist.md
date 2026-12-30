# INSTRUCTION COMPLIANCE CHECKLIST
## Cr-60 Coulomb Excitation Comment Rewrite Plan
**Date:** 2026-12-29  
**Role:** Planner (Read-Only Analysis)  
**File:** `A60/Cr60/new/Cr60_coulex.ens`  
**Scope:** Preserve H/L/G records; rewrite comments; identify validations and risks

---

## PART 1: INSTRUCTION ADHERENCE CHECKLIST

### A. PRE-ACTION INSTRUCTIONS (ENSDF-Agent.agent.md / copilot-instructions.md)

| # | Instruction | Compliance | Evidence / Notes |
|---|---|---|---|
| A1 | State AI model name in first sentence | ✓ Ready | Will state "I am Claude Sonnet 5" at start of execution |
| A2 | Read `.github\copilot-instructions.md` completely | ✓ Done | File fully read; core behaviors, compliance, file management reviewed |
| A3 | Read `.github\agents\ENSDF-Agent.agent.md` completely | ✓ Done | File sections 1–300+ read; NUCID, record structure, uncertainty rules reviewed |
| A4 | Understand Agentic Planning & Execution | ✓ Understood | Task scope clear: preserve H/L/G; rewrite comments only; NO file edits in Planner role |
| A5 | Strictly control horizontal positioning per ENSDF rules | ✓ Planned | Column_calibrate.py + ensdf_1line_ruler.py will be invoked at every step |
| A6 | Invoke validation tools systematically | ✓ Planned | Pre-edit, per-line, post-edit validation sequenced |
| A7 | Left-justify all values/uncertainties | ✓ Planned | Applies to BE2=0.1105 145 field (preserve exactly); J field padding at col 23 fix planned |
| A8 | Maintain ascending energy order (L & G records) | ✓ Analyzed | Current: L 0 (0+), L 643.6 (2+), G 643.6; order preserved |
| A9 | Skip ruler/column validation ONLY if purely editing comments | ⚠️ Conditional | Mixed task: comments REWRITE + J field PADDING fix → ruler validation REQUIRED |
| A10 | Never claim data edits completion without ruler validation | ✓ Planned | Validation sequenced; will not claim completion without tool exit code 0 |

### B. COMMENT EDITING PROTOCOLS (copilot-instructions.md)

| # | Instruction | Compliance | Evidence / Notes |
|---|---|---|---|
| B1 | Comment editing: prioritize accuracy & completeness | ✓ Planned | New comment text: CCF/A1900/81.7/Au/S800/SeGA/cuts/σ=237(17)/Mn/Mp/GEANT4/Winther-Alder |
| B2 | 80-char wrapping NOT required for comments | ✓ Noted | Comments will exceed 80 chars; human user will wrap using other tools |
| B3 | Ensure NO accidental changes to data records via git diff | ✓ CRITICAL | Will verify: H lines untouched, L/G energy/J/T/BE2 fields untouched, only cL/cG/c lines edited |
| B4 | Build unique, byte-exact replacement anchor for each edit | ✓ Planned | Will use full line context (old + new) with unique surrounding text |
| B5 | After each edit, reload and verify changed text | ✓ Planned | View file after each edit; diff inspection required before commit |
| B6 | Use VS Code Diff View (mandatory human review layer) | ✓ REQUIRED | Cannot bypass; all `.ens` changes require VS Code diff approval before commit |
| B7 | Do NOT use `git restore` or `git checkout` for error recovery | ✓ Noted | Will use edit tool with unique anchors; diff-aware repair only |

### C. FILE PROTECTION RULES (copilot-instructions.md)

| # | Instruction | Compliance | Evidence / Notes |
|---|---|---|---|
| C1 | Never edit `.old` files | ✓ N/A | File is `Cr60_coulex.ens` (not `.old`); compliant |
| C2 | Never modify H record (Identification) spacing | ✓ CRITICAL | H lines must remain EXACTLY as-is; task spec says "preserve identification/H lines" |
| C3 | Edit `.ens` files in place (never create versions) | ✓ Planned | Direct edit to `Cr60_coulex.ens`; no `_updated`, `_v2`, `_backup` versions |
| C4 | Never create `.ens` files in root or new/old/raw folders | ✓ N/A | Planner role: not creating files; executor will edit in place |
| C5 | Store temp scripts only in `.github\temp` | ✓ N/A | Planner role; no scripts created |

### D. TASK SCOPE & CHANGE BOUNDARIES (User Request)

| # | Requirement | Compliance | Plan Evidence |
|---|---|---|---|
| D1 | Preserve H lines (identification/metadata) | ✓ CRITICAL | H lines: ` 60CR    COULOMB EXCITATION 2012BA31 ...` unchanged |
| D2 | Preserve ground state level (L 0, 0+) | ✓ CRITICAL | L record: ` 60CR  L 0           0+ ` unchanged |
| D3 | Preserve 2+ level at 643(6) keV | ✓ CRITICAL | L record: ` 60CR  L 643       6 2+ ` unchanged |
| D4 | Preserve "23 PS 3" half-life field | ✓ CRITICAL | L record cols 40–49: `23 PS    ` (22–28 PS, uncertainty 3 in cols 50–55) unchanged |
| D5 | Preserve "BE2=0.1105 145" continuation record | ✓ CRITICAL | Continuation L record: ` 60CR2 L BE2=0.1105 145 (2012Ba31)` unchanged |
| D6 | Rewrite cL/cG comments with: CCF, A1900, 81.7, Au, S800/SeGA, cuts, σ=237(17), Mn/Mp, GEANT4/Winther-Alder | ✓ PLANNED | Current vs. Target comments documented below |
| D7 | Fix J field padding at col 23 | ✓ CRITICAL | Current: `0+` unpadded at cols 23–24; Target: left-justify with trailing spaces to fill cols 23–39 |
| D8 | Reorder cL comments: T$ before general | ✓ CRITICAL | Current: mixed order; Target: T$ comment first, then general comments |
| D9 | Do NOT edit any files (Planner role) | ✓ REQUIRED | This IS Planner role: analysis only; no edits |

---

## PART 2: CURRENT FILE STATE ANALYSIS

### Current Structure (READ-ONLY)

```
60CR    COULOMB EXCITATION            2012BA31                  ENSDF    202709
60CR  H TYP=FUL$AUT=LIJIE SUN AND JUN CHEN$CIT=ENSDF$CUT=30-Sep-2027$          
60CR  H TYP=FUL$AUT=E. BROWNE, J. K. TULI$CIT=NDS 114, 1849 (2013)$            
60CR2 H CUT=31-Dec-2012$                                                       
60CR c  2012Ba31: Intermediate-energy Coulomb excitation 197Au(60Cr,60Cr')
60CR2c  {+60}Cr. A secondary beam containing {+60}Cr was produced via the      
...     [9 more comment lines] ...
60CR  L 0           0+                                                         
60CR  L 643       6 2+                 23 PS    3                              
60CR2 L BE2=0.1105 145 (2012Ba31)                                              
60CR cL $ B(E2) deduced from |s=237 mb {I17} (2012Ba31)                        
60CR cL T$ deduced by evaluator from B(E2) using E|g=643 keV.                  
60CR  G 643       6                                                            
```

### Key Observations

1. **H Lines (cols 1–80 exact):** 3 H records + 1 H2 continuation. Identification/metadata safe.
2. **L Records:**
   - L 0: Ground state (0+), no J padding issue (single symbol fits)
   - L 643: **J FIELD ISSUE** → `2+` at cols 23–24, unpadded; spec requires col 23–39 left-justified
3. **L Continuation:** BE2 field (cols 11–80) with numeric value 0.1105 and uncertainty 145; MUST stay unchanged
4. **cL Record Comments:** 
   - Current: 2 lines starting with general comment `$ B(E2)...`, then `T$` comment
   - Expected: T$ before general; rewrite with new physics terms (CCF, A1900, 81.7, Au, S800/SeGA, σ, etc.)
5. **cG Record Comments:** None currently visible; will verify full scan needed

---

## PART 3: REQUIRED PLAN STEPS

### Step 1: Pre-Edit Validation
**Responsibility:** Executor Agent  
**Action:** Run `column_calibrate.py` and `check_gamma_ordering.py` on `Cr60_coulex.ens`

| Check | Expected Outcome | Failure Handling |
|---|---|---|
| Column alignment (80-char lines) | All lines 80 chars; no field overflow | Fix padding with `--fix` flag before comment edits |
| L/G energy ordering | L 0 < L 643; G records (if any) in ascending order | No reordering planned; flag if violated |
| Field positioning | NUCID, CONT, RTYPE, PSYM, E, DE, J, T, etc. in correct cols | Will identify misaligned J field |

**Exit Criteria:** Exit code 0 (all validations pass) OR identified issues documented for executor

---

### Step 2: Identify All Comment Records Requiring Edits
**Responsibility:** Planner Analysis (Complete)

#### Current Comment Structure
| Line Type | Current Content | Edit Required | Reason |
|---|---|---|---|
| `60CR c  ` lines (cols 1–9: `60CR c `) | 2012Ba31 reference + production details | YES | Rewrite with new physics terms |
| `60CR2c` – `60CR7c` lines | Continuation of general comment | YES | Rewrite for new measurement description |
| `60CR  cL $` line | B(E2) deduced comment | YES | Rewrite; must move T$ before this |
| `60CR cL T$` line | Lifetime deduction comment | YES | Rewrite; must PRECEDE general comment |
| `60CR  G 643 6` line | Gamma record | CHECK | No comment visible yet; verify if needed |

#### New Comment Content Requirements
- **Physics Context:** CCF (Coulex), A1900 separator, 81.7 MeV/nucleon beam energy, Au target, S800/SeGA detectors, cuts
- **Result:** σ=237(17) mb, Mn/Mp ratio (if measured), GEANT4/Winther-Alder theory
- **Field Ordering (cL record):** T$ comment BEFORE general comments (per `.github\agents\ENSDF-Agent.agent.md` rules)

---

### Step 3: Fix J Field Padding
**Responsibility:** Executor Agent  
**Current:** L 643: `2+` at cols 23–24 (unpadded; ends at col 24)  
**Target:** `2+` at cols 23–39 (left-justified with trailing spaces)  
**Example:**
```
Current: 60CR  L 643       6 2+                 23 PS    3
Target:  60CR  L 643       6 2+                 23 PS    3
         [col 23 → 39 is J field; must be left-justified]
```

**Validation:** `ensdf_1line_ruler.py --line "..."` for target line

---

### Step 4: Rewrite General Comments (c records)
**Responsibility:** Executor Agent  
**Current:** 11 lines of `c` comments describing 2012Ba31 experiment  
**New Content Structure:**
1. **Opening:** Reference and reaction summary (similar to current)
2. **Beam Production:** 76Ge fragmentation → A1900 selection → Cr-60 beam
3. **Measurement:** Coulomb excitation at 81.7 MeV/nucleon, Au target, S800/SeGA, coincidence, cuts
4. **Results:** B(E2) from σ=237(17) mb, Winther-Alder or GEANT4 calculations
5. **Additional:** Mn/Mp ratio (if applicable)

**Validation:**
- No data record content changes (cols 1–9 identifiers preserved)
- Continuation identifiers (`2c`, `3c`, etc.) sequenced correctly
- Comment text starts at col 10 (or after `$` for cL/cG)

---

### Step 5: Reorder cL Comments (T$ before General)
**Responsibility:** Executor Agent  
**Current Order:**
```
60CR cL $ B(E2) deduced from |s=237 mb {I17} (2012Ba31)      [general]
60CR cL T$ deduced by evaluator from B(E2)...               [T$ field]
```

**Target Order:**
```
60CR cL T$ [new T$ content first]
60CR2cL $ [new general content after]
```

**Validation:** Continuation identifiers (`2cL`) maintained; `SYM$` order enforced per ENSDF rules

---

### Step 6: Post-Edit Full-File Validation
**Responsibility:** Executor Agent  
**Action:** Repeat Step 1 validations + gamma ordering check  
**Exit Criteria:** Exit code 0 for all validations

---

## PART 4: VALIDATION STRATEGY

### 4.1 Ruler Validation (Per-Line)

| Record Type | Fields to Validate | Tool | Expected Exit Code |
|---|---|---|---|
| H record | NUCID (1–5), H identifier (6), content (7–80) | ensdf_1line_ruler.py | 0 (no change) |
| L record (gs, 0+) | NUCID, E, DE, J, T, DT | ensdf_1line_ruler.py | 0 (no data change) |
| L record (643, 2+) | NUCID, E, DE, J (cols 23–39), T, DT | ensdf_1line_ruler.py | 0 after J padding fix |
| L continuation (BE2) | NUCID, CONT (col 6), L record indicator, BE2 value/uncertainty | ensdf_1line_ruler.py | 0 (no change) |
| cL, 2cL records | NUCID, c identifier (col 7), L type (col 8), content (cols 10–80) | ensdf_1line_ruler.py | 0 (after edits) |
| c, 2c records | NUCID, c identifier (col 7), content (cols 10–80) | manual check (comment-only) | N/A |
| G record | NUCID, E, DE, RI, DRI | ensdf_1line_ruler.py | 0 (no data change) |

---

### 4.2 Column Calibration (Full File)

**Tool:** `column_calibrate.py Cr60_coulex.ens`

| Check | Expected | Failure Mode | Mitigation |
|---|---|---|---|
| Line length | 80 chars per line | Truncated/overflow fields | Use `--fix` to pad/trim |
| Field boundaries | Correct col spacing | Misaligned J, T, DT | Reconstruct full record line |
| Continuation records | Valid identifiers in col 6 | Invalid/missing continuations | Verify attachment to preceding record |
| Comment lines | 80 chars (may need padding) | Overflow if comments rewritten | Executor truncates; human wraps later |

**Exit Criteria:** Exit code 0

---

### 4.3 Gamma Ordering Check

**Tool:** `check_gamma_ordering.py Cr60_coulex.ens`

| Check | Expected | Action if Violated |
|---|---|---|
| L records ascending energy | 0 < 643 | No action (violation unlikely) |
| G records ascending (per L block) | Only 1 G record (643) | No action (single gamma) |

**Exit Criteria:** Exit code 0 (no violations)

---

## PART 5: QA APPLICABILITY MATRIX

### Bidirectional Positional Check
**Applicability:** ⚠️ NOT APPLICABLE  
**Reason:** No table/cell-based data transfer; comments are text rewrites, not numeric cell transfers.  
**Applies if:** Executor imports numerical data from table into comment lines (e.g., σ=237(17) with source validation).

### Random Spot Check (15% Sample)
**Applicability:** ⚠️ PARTIALLY APPLICABLE  
**Scope:** Comment text accuracy (new vs. expected content)

| Sample Target | Check | Method |
|---|---|---|
| σ=237(17) value in comments | Transcribed exactly from task spec | Manual verification of comment text |
| "81.7 MeV/nucleon" | Exact phrase matching task spec | Search comment for exact string |
| "Winther-Alder" / "GEANT4" | Theory method names exact | Comment text string match |
| Continuation identifiers | 2cL, 3cL, etc. sequenced correctly | Count continuation records |
| "Au target", "S800/SeGA" | Detector/target names exact | Comment text search |

**Spot Check Criteria:**
- ≥1 sample from new comment content (yes/no match to spec)
- ≥1 sample from continuation sequencing (correct identifier order)
- ≥1 sample from physics values (σ value, beam energy)

**Pass/Fail:** 100% match required; any mismatch = revalidate all similar entries

---

## PART 6: DOWNSIDES & RISKS

### 6.1 High-Risk Areas

| Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|
| **J Field Padding Error** | CRITICAL | Medium | Ruler validation per line; verify cols 23–39 contain J value + trailing spaces |
| **Comment Line Length Overflow** | Medium | High | Comments may exceed 80 chars (acceptable per instructions; human wraps later) |
| **Continuation Identifier Sequencing** | High | Medium | Executor must recount `2cL`, `3cL` after adding/removing comment lines; validate with ruler |
| **Data Record Accidental Edit** | CRITICAL | Low | Git diff review catches any L/G field changes; will verify H record spacing unchanged |
| **BE2 Continuation Preservation** | Critical | Low | Edit-in-place strategy protects BE2 line; verify no space/character changes after edit |

---

### 6.2 Data Integrity Downsides

| Downside | Impact | Mitigation |
|---|---|---|
| **Comment Rewrite Loses Old Content** | Information loss if new text omits prior experimental detail | Executor to preserve key phrases (A1900, 81.7, Au, S800/SeGA, cuts); verify git diff |
| **Multiple Comment Edits Risk Drift** | Each edit introduces small padding/alignment errors | Ruler validate after EACH line edit, before next edit |
| **H Record Preservation Challenge** | 3 H lines + 1 H2 line must be BYTE-IDENTICAL | No editing H lines; verify git diff shows H lines unchanged |
| **No Automated QA for Comment Text** | Spelling, grammar, physics accuracy not validated by tools | Manual review of rewritten content required (Reviewer Agent) |

---

### 6.3 Procedural Limitations

| Limitation | Impact | Workaround |
|---|---|---|
| **Planner Role:** Read-only analysis | Cannot execute edits; must delegate to Executor | Plan fully specified; Executor follows checkpoints A–D |
| **Ruler Tool:** Comment-only tasks skip validation | But mixed task (J padding + comments) requires ruler | Will invoke ruler for L record after J padding fix |
| **80-Char Wrapping:** Comments exceed 80 chars | Executor will not wrap; human user wraps post-commit | Acceptable per copilot-instructions.md |
| **No Bidirectional/Spot Check on Comments** | Comment text accuracy relies on manual review | Reviewer Agent spot-checks σ, beam energy, detector names, continuation sequencing |

---

## PART 7: EXECUTION HANDOFF CHECKLIST

### For Executor Agent

Before starting edits, verify:

- [ ] **Pre-Validation Pass:** `column_calibrate.py` + `check_gamma_ordering.py` both exit code 0
- [ ] **File Reload:** Confirm no concurrent changes by human user since Planner analysis
- [ ] **Unique Anchors:** Prepare byte-exact replacement strings for each edit (H lines, L records, cL comments)
- [ ] **Comment Content Ready:** New text blocks for c records, 2cL, cL records queued (from task spec)
- [ ] **J Field Target:** `2+` → left-justified in cols 23–39 for L 643 record

### During Edits

- [ ] **Step-by-Step:** One edit at a time per ENSDF protocol
- [ ] **Per-Line Ruler Validation:** `ensdf_1line_ruler.py --line "..."` after EACH data record edit
- [ ] **Comment Wrapping:** DO NOT wrap comments to 80 chars (human user wraps post-commit)
- [ ] **Git Diff Review:** View `.ens` file after final edits; must show ONLY comment + J padding changes

### Post-Validation

- [ ] **Full-File Validation:** Repeat `column_calibrate.py` + `check_gamma_ordering.py`
- [ ] **Spot Checks:** Verify σ=237(17), "81.7", "Au", "S800", "SeGA", "Winther-Alder" in comments
- [ ] **Continuation Sequencing:** Count 2cL, 3cL, etc.; verify no gaps
- [ ] **H Record Unchanged:** Git diff shows H lines byte-identical
- [ ] **L/G Data Unchanged:** E, DE, J (gs level), T, DT, BE2 fields untouched
- [ ] **Exit Criteria:** Exit code 0 for all validations

---

## PART 8: SUMMARY TABLE

| Aspect | Status | Confidence |
|---|---|---|
| **Instruction Compliance** | ✓ Fully Mapped | High |
| **File Protection Rules** | ✓ Enforced | High |
| **Task Scope Clarity** | ✓ Clear | High |
| **Validation Strategy** | ✓ Defined | High |
| **Comment Rewrite Feasibility** | ✓ Feasible | Medium (content accuracy = human review) |
| **J Field Padding Fix** | ✓ Feasible | High (ruler validation confirms) |
| **Data Integrity Risk** | ⚠️ Medium | Medium (mitigated by tool validation) |
| **QA Applicability** | ⚠️ Partial | Medium (comments not table-based; spot-check on names/values only) |
| **Execution Readiness** | ✓ Ready | High |

---

## NOTES FOR REVIEWER AGENT

**After Executor completes edits:**

1. **Verify H lines:** Compare bytes with pre-edit state (should be identical)
2. **Verify L/G records:** E, DE, J, T, DT, BE2 unchanged (git diff side-by-side)
3. **Spot-check comments:** 
   - σ=237(17) exactly as written
   - 81.7 MeV/nucleon exactly
   - Au, S800/SeGA, A1900, Winther-Alder, GEANT4 all present
   - Mn/Mp ratio mentioned (if task requires)
4. **Continuation sequencing:** 2cL, 3cL, etc. in correct order (count lines)
5. **Column alignment:** All lines 80 chars (allow comment overflow)
6. **Exit criteria:** Exit code 0 for ruler + column_calibrate + gamma_ordering

---

**End of Planner Checklist**

---

