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
 35P   N 0.5       1 1.0     1 0.5     1 1.0     1     1.0    1                 
 35P  PN 0.25      1 0.5     1           1.0     1     1.0    1              6  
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

## Rules
Must precede L, G, B, E, A, DP records.
Required if an absolute normalization is possible.
Used mainly with decay and (n,g) reaction data sets.

# Production Normalization Record (PN-record)

| Field | Columns | Description                                                       |
| :---- | :------ | :---------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification (e.g., ` 35P `, ` 76AS`, `127I `, `152GD`) |
| CONT  | 6       | Blank, or an alphanumeric continuation identifier other than `1`  |
| RTYPE | 7-8 | `PN` |
| SPACE | 9 | Blank |
| NRxBR / UNC1 | 10-19 / 20-21 | Combined photon normalization and uncertainty |
| NTxBR / UNC2 | 22-29 / 30-31 | Combined transition normalization and uncertainty |
| SPACE | 32-41 | Blank |
| NBxBR / UNC3 | 42-49 / 50-55 | Combined beta/EC normalization and uncertainty |
| NP / UNC4 | 56-62 / 63-64 | Delayed-particle normalization and uncertainty |
| SPACE | 65-76 | Blank |
| C  | 77 | Comment flag |
| OPT | 78 | Intensity option for Nuclear Data Sheets drawings |
| SPACE | 79-80 | Blank |

## OPT (Column 78)

| OPT | Intensity displayed | Comment in drawing |
| :-- | :------------------ | :----------------- |
| 1 | TI or RI×(1+α) | Relative I(γ+ce) |
| 2 | TI×NT or RI×NR×(1+α) | I(γ+ce) per 100 (mode) decays |
| 3 | TI×NT×BR or RI×BR×NR×(1+α) | I(γ+ce) per 100 parent decays |
| 4 | RI×NT×BR | I(γ) per 100 parent decays |
| 5 | RI | Relative I(γ) | Most common for reaction data sets |
| 6 | RI | Relative photon branching from each level | Adopted data sets |
| 7 | RI | % photon branching from each level |

## Rules

Must follow N record, if N record present.
It should be given when G records with intensities are present.


| Multiplier | Full Name | Apply To | Local Normalization (To Branch Level) | Global Normalization (To Parent Level) |
| :--- | :--- | :--- | :--- | :--- |
| **NR** | Photon Multiplier | Relative Photons (**RI**) | Photons per 100 branch decays | $RI \times (NR \times BR)$ |
| **NT** | Transition Multiplier | Relative Transitions (**TI** in Gamma records) | Transitions per 100 branch decays | $TI \times (NT \times BR)$ |
| **BR** | Branching Ratio Multiplier | **N/A** (Bridge) | Bridge from Branch $\rightarrow$ Parent | Multiplies NR, NT, and NB |
| **NB** | Beta/EC Multiplier | Rel. **IB** in Beta records; **IB/IE/TI** in EC records | Intensity per 100 branch decays | $IB \times (NB \times BR)$ |
| **NP** | Delayed Particle Multiplier | Delayed Transitions | **N/A** (Direct Step) | Intensity per 100 decays of precursor |

### **Absolute Intensity Formulas**

The following formulas calculate the **absolute intensity** (per 100 decays of the parent/precursor nuclide):

1.  **Absolute Photon Intensity ($I_\gamma$):**
    $$I_\gamma (\text{abs}) = RI \times (NR \times BR)$$
    *(Note: $NR \times BR$ is the combined multiplier in the PN-record.)*

2.  **Absolute Total Transition Intensity ($I_{tot}$):**
    $$I_{tot} (\text{abs}) = TI \times (NT \times BR)$$
    *(Note: This includes conversion electrons; $TI \times NT \times BR$ is Option 3 in the NDS drawing logic.)*

3.  **Absolute Beta/EC Intensity ($I_\beta$ or $I_\epsilon$ or $I_{tot}$):**
    $$I_\beta (\text{abs}) = I_\beta (\text{rel}) \times (NB \times BR)$$
    *(Technicality: Since $\beta$ intensities are normally reported as absolute, the convention is $NB = 1/BR$ to ensure the product is 1.)*

4.  **Absolute Delayed Transition Intensity ($I_{delayed}$):**
    $$I_{delayed} (\text{abs}) = I_{delayed} (\text{rel}) \times NP$$
    *(Distinct from others: NP converts directly to per 100 decays of the precursor.)*
