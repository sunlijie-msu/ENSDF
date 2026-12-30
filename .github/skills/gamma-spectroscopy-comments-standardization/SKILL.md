---
name: gamma-spectroscopy-comments-standardization
description: "Writes and standardizes NSR-keyed general comments that summarize in-beam gamma-spectroscopy experiments in ENSDF in-beam datasets: beam, target, reaction, detector array, measured and deduced quantities, and comparisons. Use when adding or revising `c` general comments from a gamma-ray spectroscopy paper in an in-beam ENS data file."
argument-hint: "[in-beam .ens file, paper or NSR key]"
---

# ENSDF In-Beam Gamma-Spectroscopy General Comments Standardization

For comment uncertainty notation, see the "Uncertainty Format in Comment Lines" section of `.github/agents/ENSDF-Agent.agent.md`.

## Paragraph Structure

Replace uppercase placeholders with details supported by the cited source. Examples illustrate formatting.

### NSR Key, beam, and target

`NSR: E=ENERGY MeV BEAM beam was produced from FACILITY and bombarded a THICKNESS-thick TARGET.`

`2020Ke03: a 95-MeV {+24}Mg beam was produced from the ATLAS accelerator at ANL and bombarded a |?200-|mg/cm{+2} {+12}C target.`

`2026BaAA: E=40 MeV |a beam was produced from the K-130 cyclotron facility at VECC, Kolkata.`

### Reaction and populating mechanism

`States of NUCLEUS were populated via the REACTION REACTION_TYPE reaction and the deexciting |g rays were detected by ARRAY.`

`States of {+34}Cl were populated via the {+27}Al({+12}C,|an){+34}Cl heavy-ion reaction and the deexciting |g rays were detected using the Indian National Gamma Array.`

### Detector array and geometry

`ARRAY consisting of N DETECTOR_TYPE detectors. N1 detectors were placed at ANGLE1, N2 at ANGLE2, and N3 at ANGLE3.`

`Four detectors were placed at 90|', two at 125|', and one at 40|'.`

### Measured and Deduced

`Measured OBSERVABLE1, OBSERVABLE2, and OBSERVABLE3.`

`Measured E|g, I|g, |g|g-coin, |g|g(|q)(DCO), |g|g(|q)(POL), and integrated polarization asymmetry (IPDCO).`

`Measured E|g, I|g, |g|g-coin, |g|g(|q)(DCO), |g|g(|q)(ADO), and linear polarization (POL).`

`Deduced levels, J, |p, and |g-ray multipolarities.`

`Deduced levels, J, |p, multipolarities, lifetimes, transition strengths, and bands.`

### Comparisons

`Comparisons with shell-model calculations.`

`Comparisons with semiclassical calculations and cranked Nilsson-Strutinsky calculations.`

`Comparisons with mirror nuclei and Particle Rotor Model (PRM) calculations.`

### Optional, if available

`Lifetimes from DSAM lineshape analysis.`

`Calculated astrophysical REACTION rate and discussed its implications.`

## Rules

- **Traceability:** Include only source-supported details; do not infer unavailable information. Pattern phrases such as reaction type, detector type, and calculation type apply only when the source reports them.
- **Scope:** Edit general comments only; confirm by `git diff` that no data records changed.
- **Exactness:** Transcribe source-reported energies, thicknesses, angles, and detector counts exactly; format uncertainties using ENSDF comment notation.
- **Measured versus Deduced:** Place observed quantities (E|g, I|g, coincidences, DCO, POL) under Measured and derived quantities (levels, J, |p, multipolarities, lifetimes) under Deduced.
- **Scientific writing style:** Use concise, telegraphic prose, Oxford commas, standard hyphenation, and consistent capitalization.
