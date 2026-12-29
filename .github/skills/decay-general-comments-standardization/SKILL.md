---
name: decay-general-comments-standardization
description: "Writes and standardizes general comments that summarize a paper's experiment in individual ENSDF decay datasets (EC, beta+, beta-, delayed-particle): production, separation, implantation, detection, Measured, Deduced. Use when adding or revising NSR-keyed `c` comments from a publication in a decay .ens file. Not for Adopted datasets or record comments."
argument-hint: "[decay .ens file, paper or NSR key]"
---

# ENSDF Decay General Comments Standardization

## Paragraph Structure

One paragraph per literature, sentences in the order below. Each subsection shows the template (uppercase placeholders) followed by a concrete example.

### NSR Key and Production: Fragmentation

`NSR: {+A}El secondary beam at RATE pps and PURITY% purity was produced via projectile fragmentation of a ENERGY-MeV/nucleon PRIMARY{+Q+} primary beam impinging on a rotating TARGET primary target.`
`1999Tr04: {+35}Ca secondary beam at 0.3 pps and 98% purity was produced via projectile fragmentation of a 95-MeV/nucleon {+40}Ca{+20+} primary beam impinging on a rotating {+nat}Ni primary target.`

### NSR Key and Production: Reaction

`NSR: {+A}El was produced via the REACTION reaction using a ENERGY-MeV PROJECTILE beam bombarding a THICKNESS TARGET target, ENRICHMENT%-enriched in ISOTOPE, at LAB.`
`1973Go33: {+34}P was produced via the {+18}O({+18}O,pn) reaction using a 42-MeV {+18}O beam bombarding a 3-mg/cm{+2} Ta{-2}O{-5} target, 99%-enriched in {+18}O, at BNL.`

### Separation and Implantation

`The beam was selected by the LAB SPECTROMETER using METHOD and implanted into a THICKNESS-UNIT-thick DETECTOR.`
`The beam was selected by the GANIL LISE3 spectrometer using |DE-ToF-B|r and implanted into a 500-|mm-thick DSSD.`

### Particle Detection

`PARTICLES were detected by the DETECTOR.`
`|e+|b{++}-delayed protons were detected by the implantation detector.`

### Gamma Detection

`DECAY-delayed |g rays were detected by N1 TYPE1 detectors and N2 TYPE2 detectors.`
`|e+|b{++}-delayed |g rays were detected by three Ge detectors and two NaI detectors.`

### Measured

`Measured QUANTITY1, QUANTITY2, ..., and QUANTITYn.`
`Measured E{-p}, I{-p}, E|g, I|g, |bp-coin, |b|g-coin, p|g-coin, implant-p correlations, and implant-|b|g correlations.`

### Deduced

`Deduced QUANTITY1, QUANTITY2, ..., and QUANTITYn.`
`Deduced parent T{-1/2}, decay scheme, decay branching ratios, log {Ift}, and B(GT).`

### Implanted Ions

`A total of NUMBER {+A}El ions were implanted.`
`A total of 3.5|*10{+4} {+35}Ca ions were implanted.`

## Rules

- **Source only:** Write what the paper reports. Omit any sentence or phrase it does not support (e.g., rate, purity, "rotating", ion total); never infer or borrow from another paper.
- **Exactness:** Copy numbers and units as published; write uncertainties in comment notation without changing digits (`1.2(3) keV` becomes `1.2 keV {I3}`).
- **Measured vs. Deduced:** `Measured` lists observables the experiment recorded; `Deduced` lists quantities the authors derived from them. Follow the paper's own statements.
- **Keys:** Publications of the same experiment share one paragraph and prefix (`1999Tr04, 1998Le45:`); if their setups or results differ, attribute each separately. Keep the evaluator's paragraph order.
- **Lists:** Use the Oxford comma and `and` before the last item in prose lists.
- **Layout:** First line `c` with blank column 6; continuations `2c`-`9c`, then `Ac`, `Bc`, ...; text starts at column 10.
- **Scope:** Edit general comments only; confirm by `git diff` that no data record changed.

## Final Check

Trace every number, isotope, facility, detector count, and listed quantity back to the paper. Never add unverifiable content; leave such existing evaluator text unchanged and flag it.
