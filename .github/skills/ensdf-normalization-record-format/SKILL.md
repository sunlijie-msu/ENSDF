---
name: ensdf-normalization-record-format
description: "Defines ENSDF normalization (N) and production-normalization (PN) records. Use when checking, interpreting, or formatting normalization factors and absolute intensities."
---

# Normalization Record (`N` record)

```text
Example:
12345678901234567890123456789012345678901234567890123456789012345678901234567890
 MMXX  N NR        DRNT      DTBR      DBNB      DNB   NP     DP                
 35P   N 0.5       1 1.0     1 0.5     1 1.0     1     1.0    1                 
```

| Field | Columns | Description                                                       |
| :---- | :------ | :---------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification (e.g., ` 35P `, ` 76AS`, `127I `, `152GD`) |
| CONT  | 6       | Blank, or an alphanumeric continuation identifier other than `1`  |
| SPACE | 7       | Must be blank                                                     |
| RTYPE | 8       | Record type `N` for normalization                                 |
| SEQ   | 9       | Blank, or integer linking this `N` record to its `P` record       |
| NR    | 10–19   | Photon normalization                                              |
| DNR   | 20–21   | Uncertainty in NR                                                 |
| NT    | 22–29   | Transition normalization                                          |
| DNT   | 30–31   | Uncertainty in NT                                                 |
| BR    | 32–39   | Branching-ratio multiplier. BR value must ≤1.0                    |
| DBR   | 40–41   | Uncertainty in BR                                                 |
| NB    | 42–49   | Beta/EC normalization                                             |
| DNB   | 50–55   | Uncertainty in NB                                                 |
| NP    | 56–62   | Delayed-particle normalization                                    |
| DNP   | 63–64   | Uncertainty in NP                                                 |
| SPACE | 65–80   | Must be blank                                                     |

## `N-record` Rules

- Must precede `L`, `G`, `B`, `E`, `A`, and `DP` records, and must follow the `P` record, if present.
- Required if an absolute normalization is possible.
- Used mainly with decay and (n,γ) reaction data sets.
- Omit fields in the `N` record when there are no corresponding fields in the data records. For example, if no `B` records contain `IB`, the `NB` field in the `N` record should be blank; if no `G` records contain `RI` or `TI`, the `NR` and `NT` fields in the `N` record should be blank.

# Production Normalization Record (`PN` record)

```text
Example:
12345678901234567890123456789012345678901234567890123456789012345678901234567890
 MMXX PN NRxBR     U1NTxBR   U2          NBxBR   UNC3  NP     U4            CO  
 35P  PN 0.25      1 0.5     1           1.0     1     1.0    1              6  
```

| Field | Columns | Description                                                       |
| :---- | :------ | :---------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification (e.g., ` 35P `, ` 76AS`, `127I `, `152GD`) |
| CONT  | 6       | Blank, or an alphanumeric continuation identifier other than `1`  |
| RTYPE | 7–8     | Record type `PN` for production normalization                     |
| SPACE | 9       | Must be blank                                                     |
| NRxBR | 10–19   | Combined photon normalization                                     |
| UNC1  | 20–21   | Uncertainty in NRxBR                                              |
| NTxBR | 22–29   | Combined transition normalization                                 |
| UNC2  | 30–31   | Uncertainty in NTxBR                                              |
| SPACE | 32–41   | Must be blank                                                     |
| NBxBR | 42–49   | Combined beta/EC normalization                                    |
| UNC3  | 50–55   | Uncertainty in NBxBR                                              |
| NP    | 56–62   | Delayed-particle normalization (never used)                       |
| UNC4  | 63–64   | Uncertainty in NP                                                 |
| SPACE | 65–76   | Must be blank                                                     |
| C     | 77      | Comment flag                                                      |
| OPT   | 78      | Intensity option for Nuclear Data Sheets drawings                 |
| SPACE | 79–80   | Must be blank                                                     |

## `PN-record` Rules

- `PN` record follows the `N` record, if present.
- Should be given when `G` records with intensities are present.
- The `OPT` field in `PN` records is frequently used. Other fields in `PN` records are rarely used.

### OPT (Column 78)

| OPT  | Intensity Displayed                  | Comment in Drawing                        | Typical Use                        |
| :--- | :----------------------------------- | :---------------------------------------- | :--------------------------------- |
| 1    | TI or RI × (1+α)                     | Relative I(γ+ce)                          |                                    |
| 2    | TI × NT or RI × NR × (1+α)           | I(γ+ce) per 100 (mode) decays             |                                    |
| 3    | TI × NT × BR or RI × BR × NR × (1+α) | I(γ+ce) per 100 parent decays             |                                    |
| 4    | RI × NT × BR                         | I(γ) per 100 parent decays                |                                    |
| 5    | RI                                   | Relative I(γ)                             | Most common for reaction data sets |
| 6    | RI                                   | Relative photon branching from each level | Adopted data sets                  |
| 7    | RI                                   | % photon branching from each level        |                                    |

# Normalization Multipliers

| Multiplier | Full Name                         | Apply To                                                                     | Local Normalization (to Branch Decay)      | Global Normalization (to Parent Decay)                    |
| :--------- | :-------------------------------- | :--------------------------------------------------------------------------- | :----------------------------------------- | :-------------------------------------------------------- |
| **NR**     | Photon Multiplier                 | Relative photon intensity (**RI** in `G` records)                            | Photon intensity per 100 branch decays     | Absolute photon intensity per 100 parent decays           |
| **NT**     | Transition Multiplier             | Relative transition intensity (**TI** in `G` records)                        | Transition intensity per 100 branch decays | Absolute transition intensity per 100 parent decays       |
| **BR**     | Branching-Ratio Multiplier (≤1.0) | **NR, NT, NB** (bridge)                                                      | N/A                                        | Bridge from per branch decay to per parent decay          |
| **NB**     | Beta/EC Multiplier                | Relative beta intensity (**IB** in `B` records; **IB/IE/TI** in `E` records) | Beta intensity per 100 branch decays       | Absolute beta intensity per 100 parent decays             |
| **NP**     | Delayed-Particle Multiplier       | Delayed transitions (**IP** in `DP` records)                                 | **N/A** (direct to parent decays)          | Absolute delayed particle intensity per 100 parent decays |

# Absolute Intensity Formulas

The following formulas calculate the **absolute intensity** (per 100 decays of the parent/precursor nuclide):

1.  **Absolute Photon Intensity ($\%I_\gamma$) per 100 parent decays:**
    $$I_\gamma (\text{abs}) = RI \times (NR \times BR)$$
    *(Note: $NR \times BR$ is the combined multiplier in the `PN` record.)*
    *$RI \times NR$: photon intensity per 100 decays through this branch.*

2.  **Absolute Transition Intensity ($\%I_{tot}$) per 100 parent decays:**
    $$I_{tot} (\text{abs}) = TI \times (NT \times BR)$$
    *(Note: This includes conversion electrons; PN Option 3 in the NDS drawing.)*
    *$TI \times NT$: transition intensity per 100 decays through this branch.*

3.  **Absolute Beta/EC Intensity ($I_\beta$ or $I_\epsilon$ or $I_{tot}$) per 100 parent decays:**
    $$I_\beta (\text{abs}) = I_\beta (\text{rel}) \times (NB \times BR)$$
    *(Technicality: Since $\beta$ intensities are normally reported as absolute, the convention is $NB = 1/BR$ to ensure the product is 1.)*

4.  **Absolute Delayed Transition Intensity ($I_{delayed}$):**
    $$I_{delayed} (\text{abs}) = I_{delayed} (\text{rel}) \times NP$$
    *(Distinct from others: NP converts directly to per 100 parent decays.)*
