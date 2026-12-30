---
name: gamma-spectroscopy-comments-standardization
description: "Writes and standardizes NSR-keyed general comments that summarize in-beam gamma-spectroscopy experiments in ENSDF in-beam γ-spectroscopy datasets: beam, target, reaction, detector array, measured and deduced quantities, and comparisons. Use when adding or revising `c` general comments from a gamma-ray spectroscopy paper in an in-beam ENS data file."
argument-hint: "[in-beam .ens file, paper or NSR key]"
---

# ENSDF In-Beam Gamma-Spectroscopy General Comments Standardization

For comment uncertainty notation, see the "Uncertainty Format in Comment Lines" section of `.github/agents/ENSDF-Agent.agent.md`.

## Paragraph Structure

Replace uppercase placeholders with details supported by the cited source. Examples illustrate formatting.

### NSR Key, beam, and target

`NSR: E=ENERGY MeV BEAM beam was produced from FACILITY and bombarded a THICKNESS-thick TARGET.`

`1999AaAA: E=95 MeV {+24}Mg beam was produced from the ANL ATLAS accelerator and bombarded a |?200-|mg/cm{+2}-thick {+12}C target.`

### Reaction and populating mechanism

`Reaction products, containing {+60}Cr, were identified by the S800 spectrograph.`

`States of NUCLEUS were populated via the REACTION_TYPE reaction and the deexciting |g rays were detected by DETECTOR.`

`States of {+34}Cl were populated via the {+27}Al({+12}C,|an){+34}Cl heavy-ion reaction and the deexciting |g rays were detected using the Indian National Gamma Array.`

### Detector array and geometry

`ARRAY consisting of N DETECTOR_TYPE detectors. N1 detectors were placed at ANGLE1, N2 at ANGLE2, and N3 at ANGLE3.`

`Four detectors were placed at 90|', two at 125|', and one at 40|'.`

### Measured and Deduced

`Measured OBSERVABLE1, OBSERVABLE2, and OBSERVABLE3.`

`Measured E|g, I|g, (residual)|g-coin, |g|g-coin, |g|g(|q)(DCO), |g|g(|q)(ADO), and |g|g(|q)(POL).`

`Deduced QUANTITY1, QUANTITY2, and QUANTITY3.`

`Deduced levels, J, |p, and |g-ray multipolarities.`

`Deduced levels, J, |p, multipolarities, lifetimes, transition strengths, and bands.`

### Optional, if available
A detailed reaction description:
`Intermediate-energy {+9}Be-induced inelastic scattering of {+60}Cr.`
`Proton inelastic scattering on {+60}Cr in inverse kinematics.`

Lifetime method:
`Lifetimes from DSAM lineshape analysis.`

Additional details:
`Calculated astrophysical REACTION rate and discussed its implications.`

## Rules

- **Traceability:** Include only source-supported details; do not infer unavailable information. Pattern phrases such as reaction type, detector type, and calculation type apply only when the source reports them.
- **Scope:** Edit general comments only; confirm by `git diff` that no data records changed.
- **Exactness:** Transcribe source-reported energies, thicknesses, angles, and detector counts exactly; format uncertainties using ENSDF comment notation.
- **Measured versus Deduced:** Place observed quantities (E|g, I|g, coincidences, DCO, POL) under Measured and derived quantities (levels, J, |p, multipolarities, lifetimes) under Deduced.
- **Scientific writing style:** Use concise, telegraphic prose, Oxford commas, standard hyphenation, and consistent capitalization.
