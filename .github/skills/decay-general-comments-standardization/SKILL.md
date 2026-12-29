---
name: decay-general-comments-standardization
description: "Writes and standardizes general comments that summarize a paper's experiment in individual ENSDF decay datasets (EC, beta+, beta-, delayed-particle): production, separation, implantation, detection, Measured, Deduced. Use when adding or revising NSR-keyed `c` comments from a publication in a decay .ens file. Not for Adopted datasets or record comments."
argument-hint: "[decay .ens file, paper or NSR key]"
---

# ENSDF Decay General Comments Standardization

## Paragraph Structure

One paragraph per literature.

### NSR Key: produced via, selected by, and implanted into

`NSR: A secondary beam containing {+A}ELEMENT at INTENSITY pps and PURITY% purity was produced via REACTION of a ENERGY-MeV/nucleon {+B}ELEMENT primary beam impinging on a THICKNESS-thick target, selected by LAB SEPARATOR / SPECTROMETER using METHOD, and implanted into a THICKNESS-thick DETECTOR.`

`1999AaAA: A secondary beam containing {+35}Ca at 10 pps and 90% purity was produced via projectile fragmentation of a 100-MeV/nucleon {+40}Ca primary beam impinging on a 100-|mg/cm{+2}-thick {+nat}Ni primary target, selected by the GANIL LISE3 spectrometer using |DE-ToF-B|r, and implanted into a 500-|mm-thick DSSD.`

`2026On01: A secondary beam containing {+60}Ti at 1 pps and 30% purity was produced via projectile fragmentation of a 200-MeV/nucleon {+82}Se primary beam impinging on a 5-mm-thick {+12}C primary target, selected by the FRIB ARIS separator using |DE-ToF-B|r, and implanted into a segmented YSO scintillator.`



### Detected by


`PARTICLES1 were detected by DETECTOR1. PARTICLES2 were detected by DETECTOR2. PARTICLES3 were detected by DETECTOR3.`
`|b particles and protons were detected by the implantation detector. |g rays were detected by 12 Ge detectors. Neutrons were detected by a neutron time-of-flight array.`

### Measured and Deduced

`Measured observables1, observables2, ..., and observablesn.`
`Measured E{-p}, I{-p}, E|g, I|g, |bp-coin, |b|g-coin, p|g-coin, implant-p correlations, and implant-|b|g correlations.`


`Deduced QUANTITY1, QUANTITY2, ..., and QUANTITYn.`
`Deduced parent T{-1/2}, decay scheme, decay branching ratios, log {Ift}, and B(GT).`

`A total of 3.5|*10{+4} {+35}Ca ions were implanted.`
## Rules

- **Source only:** Write only what the paper reports; omit unsupported phrases. Flag, do not alter, unverifiable evaluator text.
- **Exactness:** Copy numbers and units; `1.2(3) keV` becomes `1.2 keV {I3}`.
- **Keys:** Same experiment shares one prefix (`1999Tr04, 1998Le45:`).
- **Layout:** `c`, `2c`-`9c`, `Ac`, ...; text starts at column 10.
- **Scope:** General comments only; no data records changed.
- **Source only:** Write what the paper reports. Omit any sentence or phrase it does not support (e.g., rate, purity, "rotating", ion total); never infer or borrow from another paper.
- **Exactness:** Copy numbers and units as published; write uncertainties in comment notation without changing digits (`1.2(3) keV` becomes `1.2 keV {I3}`).
- **Measured vs. Deduced:** `Measured` lists observables the experiment recorded; `Deduced` lists quantities the authors derived from them. Follow the paper's own statements.
- **Keys:** Publications of the same experiment share one paragraph and prefix (`1999Tr04, 1998Le45:`); if their setups or results differ, attribute each separately. Keep the evaluator's paragraph order.
- **Lists:** Use the Oxford comma and `and` before the last item in prose lists.
- **Layout:** First line `c` with blank column 6; continuations `2c`-`9c`, then `Ac`, `Bc`, ...; text starts at column 10.
- **Scope:** Edit general comments only; confirm by `git diff` that no data record changed.

## Final Check

Trace every number, isotope, facility, detector count, and listed quantity back to the paper. Never add unverifiable content; leave such existing evaluator text unchanged and flag it.
