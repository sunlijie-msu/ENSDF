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
 34CL  PN0.250     1 0.500   1           1.000   1     1.000  1                 
```

| Field | Columns | Description                                                       |
| :---- | :------ | :---------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification (e.g., ` 35P `, ` 76AS`, `127I `, `152GD`) |
| CONT  | 6       | Blank, or an alphanumeric continuation identifier other than `1`  |
| SPACE | 7       | Must be blank                                                     |
| RTYPE | 8       | Record type `N` for normalization                                 |
| Sequence | 9 | Blank unless an integer links this `N` record to its associated `P` record |
| NR / DNR | 10-19 / 20-21 | Photon normalization and uncertainty |
| NT / DNT | 22-29 / 30-31 | Transition normalization and uncertainty |
| BR / DBR | 32-39 / 40-41 | Branching-ratio multiplier and uncertainty |
| NB / DNB | 42-49 / 50-55 | Beta/EC normalization and uncertainty |
| NP / DNP | 56-62 / 63-64 | Delayed-particle normalization and uncertainty |
| SPACE | 65-80 | Blank |

Must precede L, G, B, E, A, DP records.
Required if an absolute normalization is possible;
used mainly with decay and (n,g) reaction data sets.

# Production Normalization Record (PN-record)

Production-normalization record; field layout:

| Field | Columns | Meaning |
| :--- | :--- | :--- |
| NUCID | 1-5 | Nuclide identification |
| CONT | 6 | Blank or continuation identifier |
| SPACE | 7 | Must be blank |
| RTYPE | 8-9 | `PN` |
| NRxBR / UNC1 | 10-19 / 20-21 | Combined photon normalization and uncertainty |
| NTxBR / UNC2 | 22-29 / 30-31 | Combined transition normalization and uncertainty |
| SPACE | 32-41 | Blank |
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
