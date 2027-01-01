---
name: gamma-spectroscopy-comments-standardization
description: "Writes and standardizes NSR-keyed `c` general comments in ENSDF in-beam gamma-ray spectroscopy datasets, covering beams, targets, reactions, detectors, and measured and deduced quantities. Use when checking, writing, or revising general comments."
argument-hint: "[reaction .ens file, paper or NSR key]"
---

# ENSDF In-Beam Gamma-Spectroscopy General Comments Standardization

For comment uncertainty notation, see the "Uncertainty Format in Comment Lines" section of `.github/agents/ENSDF-Agent.agent.md`.

## Paragraph structure

Write the sections below in the order shown, omitting any that the cited source does not support. Replace uppercase placeholders with source-supported details. Examples are independent and illustrate formatting only; never copy their values into a new comment.

### Opening reaction description (optional)

`REACTION_DESCRIPTION. J|p=SPIN_PARITY for NUCLEUS ground state.`

`Intermediate-energy {+9}Be-induced inelastic scattering of {+60}Cr.`

`Proton inelastic scattering of {+60}Cr in inverse kinematics.`

`{+86}Kr(d,p|g){+87}Kr in inverse kinematics. J|p=0+ for {+86}Kr ground state.`

### NSR key, beam, and target

Stable beam:

`NSR: E=ENERGY MeV BEAM beam was produced from FACILITY and bombarded a THICKNESS-thick TARGET.`

`1999AaAA: E=95 MeV {+24}Mg beam was produced from the ANL ATLAS accelerator and bombarded a |?200-|mg/cm{+2}-thick {+12}C target.`

Secondary beam:

`NSR: E=ENERGY MeV/nucleon SECONDARY_BEAM secondary beam was produced via REACTION of a PRIMARY_BEAM primary beam on a THICKNESS-thick PRODUCTION_TARGET, separated by SEPARATOR, and impinged on a THICKNESS-thick TARGET.`

Target backing:

`The target was backed by a THICKNESS-thick BACKING.`

### Reaction, population, and |g-ray detection

`States of NUCLEUS were populated via the REACTION_NOTATION REACTION_TYPE reaction, and the deexciting |g rays were detected by ARRAY consisting of N DETECTOR_TYPE detectors.`

`States of {+34}Cl were populated via the {+27}Al({+12}C,|an){+34}Cl heavy-ion reaction, and the deexciting |g rays were detected by the Indian National Gamma Array (INGA) consisting of 15 Compton-suppressed clover detectors.`

### Reaction products detection and residue/recoil identification

`PARTICLES were detected by DETECTOR consisting of N DETECTOR_TYPE detectors.`

`Protons and deuterons were detected by the Silicon Highly-segmented Array for Reactions and Coulex (SHARC) consisting of 12 double-sided silicon strip detectors (DSSDs).`

`Reaction products containing NUCLEUS were identified by SPECTROGRAPH.`

`Reaction products containing {+60}Cr were analyzed and identified by the S800 spectrograph.`

### Measured

`Measured OBSERVABLE1, OBSERVABLE2, and OBSERVABLE3.`

`Measured E|g, I|g, (residue)|g-coin, |g|g-coin, |g|g(|q)(DCO), |g|g(|q)(ADO), and |g|g(|q)(POL).`

### Deduced

`Deduced QUANTITY1, QUANTITY2, and QUANTITY3.`

`Deduced levels, J, |p, and |g-ray multipolarities.`

`Deduced levels, J, |p, multipolarities, transition strengths, bands, and lifetimes from DSAM lineshape analysis.`

### Additional details (optional)

`Calculated astrophysical REACTION rate and discussed its implications.`

## Rules

- **Traceability:** Include only source-supported details; do not infer unavailable information.
- **Nuclide relevance:** For a paper reporting multi-experiments, include only the target, reaction, and array setup that produced this nuclide's data.
- **Scope:** Edit general comments only; confirm by `git diff` that no data records changed.
- **Exactness:** Transcribe source-reported values, units, and signs exactly; express uncertainties in ENSDF comment notation.
- **Measured versus Deduced:** Place observed quantities (E|g, I|g, coincidences, DCO, POL) under Measured and derived quantities (levels, J, |p, multipolarities, lifetimes) under Deduced. It is preferable to specify which method was used to obtain the lifetimes.
- **Kinematics:** Distinguish beam from target, especially in inverse kinematics, and name the ground-state J|p if involving transfer reactions.
- **Scientific writing style:** Use concise, telegraphic prose, Oxford commas, standard hyphenation, and consistent capitalization.
