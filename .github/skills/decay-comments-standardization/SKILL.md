---
name: decay-comments-standardization
description: "Writes and standardizes NSR-keyed `c` general comments on experiments in ENSDF decay datasets (EC, beta+, beta-, and delayed-particle decay), covering production, separation, implantation, detection, measurements, and deductions. Use when checking, writing, or revising general comments."
argument-hint: "[decay .ens file, paper or NSR key]"
---

# ENSDF Decay General Comments Standardization

For comment uncertainty notation, see the "Uncertainty Format in Comment Lines" section of `.github/agents/ENSDF-Agent.agent.md`.

## Paragraph structure

Replace uppercase placeholders in patterns with details supported by the cited source. Examples illustrate formatting.

### NSR Key, produced via, selected by, and implanted into

`NSR: A secondary beam containing {+A}ELEMENT at INTENSITY pps and PURITY% purity was produced via REACTION of a ENERGY-MeV/nucleon {+B}ELEMENT primary beam impinging on a THICKNESS-thick target, selected by LAB SEPARATOR / SPECTROMETER using METHOD, and implanted into a THICKNESS-thick DETECTOR / FOIL.`

`1999AaAA: A secondary beam containing {+35}Ca at 10 pps and 90% purity was produced via projectile fragmentation of a 100-MeV/nucleon {+40}Ca primary beam impinging on a 100-|mg/cm{+2}-thick {+nat}Ni primary target, selected by the GANIL LISE3 spectrometer using |DE-ToF-B|r, and implanted into a 500-|mm-thick DSSD.`

`2026Bb01: A secondary beam containing {+60}Ti at 1 pps and 30% purity was produced via projectile fragmentation of a 200-MeV/nucleon {+82}Se primary beam impinging on a 5-mm-thick {+12}C primary target, selected by the FRIB ARIS separator using |DE-ToF-B|r, and implanted into a segmented YSO scintillator.`

### Detected

`PARTICLES1 were detected by DETECTOR1. PARTICLES2 were detected by DETECTOR2. PARTICLES3 were detected by DETECTOR3.`

`|b particles and protons were detected by the implantation detector at the FRIB Decay Station (FDS). |g rays were detected by the CLARION array of 11 HPGe clover detectors. Neutrons were detected by the VANDLE array.`

### Measured

`Measured OBSERVABLE1, OBSERVABLE2, and OBSERVABLE3.`

`Measured E{-p}, I{-p}, E{-n}, I{-n}, E|g, I|g, |bp-coin, |b|g-coin, p|g-coin, implant-|b correlations, and implant-|b|g correlations.`

### Deduced

`Deduced QUANTITY1, QUANTITY2, and QUANTITY3.`

`Deduced parent T{-1/2}, decay scheme, decay branching ratios, P{-n}, log {Ift}, and B(GT).`

### Optional details

**Total implanted ions:**

`A total of 3.5|*10{+4} {+35}Ca ions were implanted.`

## Rules

- **Traceability:** Include only source-supported details; do not infer unavailable information.
- **Scope:** Edit general comments only; confirm by `git diff` that no data records changed.
- **Exactness:** Transcribe source-reported values, units, and signs exactly; express uncertainties in ENSDF comment notation.
- **Measured versus Deduced:** Place observed quantities (E|g, I|g, coincidences, DCO, POL) under Measured and derived quantities (levels, J, |p, multipolarities, lifetimes) under Deduced. It is preferable to specify which method was used to obtain the lifetimes.
- **Scientific writing style:** Use concise, telegraphic prose, Oxford commas, standard hyphenation, and consistent capitalization.
