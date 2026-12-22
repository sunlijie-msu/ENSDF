---
name: ensdf-normalization-record-format
description: "Defines ENSDF normalization (N) and production-normalization (PN) records. Use when checking, interpreting, or formatting normalization factors and absolute intensities."
---

# Normalization Record (N-record)

ENSDF 80-column rules and uncertainty notation: `.github/agents/ENSDF-Agent.agent.md`.

Normalization record for decay and capture data. Fields use 1-based columns:

```text
Example:
12345678901234567890123456789012345678901234567890123456789012345678901234567890
 35P   N 0.500     1 1.000   1 0.500   1 2.000   1     1.000  1                 
 34CL PN 0.250     1 0.500   1           1.000   1     1.000  1                 
```

| Field | Columns | Meaning |
| :--- | :--- | :--- |
| NUCID | 1-5 | Nuclide identification |
| CONT | 6 | Blank or continuation identifier |
| RECORD ID | 7-8 | ` N` |
| Sequence | 9 | Blank unless an integer links an `N` record to its associated `P` record |
| NR / DNR | 10-19 / 20-21 | Photon normalization and uncertainty |
| NT / DNT | 22-29 / 30-31 | Transition normalization and uncertainty |
| BR / DBR | 32-39 / 40-41 | Branching-ratio multiplier and uncertainty |
| NB / DNB | 42-49 / 50-55 | Beta/EC normalization and uncertainty |
| NP / DNP | 56-62 / 63-64 | Delayed-particle normalization and uncertainty |

Use `NR` for relative photon intensity (`RI`), `NT` for relative transition intensity (`TI`), `NB` for relative beta/EC intensity, and `NP` for delayed-transition intensity. `BR` converts branch-normalized intensities to parent-decay normalization.

# Production Normalization Record (PN-record)

Production-normalization record; field layout:

| Field | Columns | Meaning |
| :--- | :--- | :--- |
| NUCID | 1-5 | Nuclide identification |
| CONT | 6 | Blank or continuation identifier |
| RECORD ID | 7-8 | `PN` |
| NRxBR / UNC1 | 10-19 / 20-21 | Combined photon normalization and uncertainty |
| NTxBR / UNC2 | 22-29 / 30-31 | Combined transition normalization and uncertainty |
| NBxBR / UNC3 | 42-49 / 50-55 | Combined beta/EC normalization and uncertainty |
| NP / UNC4 | 56-62 / 63-64 | Delayed-particle normalization and uncertainty |
| C | 77 | Comment flag |

## Placement and Use

- Place normalization records before `L`, `G`, `B`, `E`, `A`, `DP`, and `DN` records.
- Place `PN` after `N` when both are present; include production normalization when required to establish absolute intensities.
- Use combined PN factors directly; do not multiply by `BR` again.
- Follow `.github/docs/ENSDF_normalization.md` for absolute-intensity equations and field-specific application.

## References

- [ENSDF Manual](https://nds.iaea.org/public/documents/ensdf/ensdf-manual.pdf), record formats and normalization sections.
