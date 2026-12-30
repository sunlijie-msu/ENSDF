---
name: ensdf-footnote-comment-format
description: "Defines ENSDF footnote-comment fields, SYM(FLAG)$ syntax, FLAG rules, BAND labels, and LABEL= relabeling. Use when checking or formatting footnote comments that precede `L`, `G`, `B`, `E`, `A`, `DP`, `P`, `N`, or `PN` records."
---

# Footnote Comment

| Field | Columns | Description                                                                                        |
| :---- | :------ | :------------------------------------------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification (e.g., ` 35P `, ` 76AS`, `127I `, `152GD`)                                  |
| CONT  | 6       | Blank, or an alphanumeric continuation identifier other than `1`                                   |
| C     | 7       | Comment identifier: `c`                                                                            |
| RTYPE | 8       | Blank, or Record type being commented on                                                           |
| PSYM  | 9       | Blank, or Particle symbol `N` or `P`                                                               |
| SYM   | 10–80   | Symbols of data fields being commented on `SYM$`, `SYM,SYM$`, `SYM(FLAG)$`, `SYM(FLAG),SYM(FLAG)$` |
| CTEXT | 10–80   | Comment text follows the `$` delimiter                                                             |

## Notes

1. Footnote comments must precede all `L`, `G`, `B`, `E`, `A`, `DP`, `P`, `N`, and `PN` records.
2. `SYM` cannot be omitted.
3. `SYM` can be any data field of an `L`, `G`, `B`, `E`, `A`, or `DP` record (e.g., `E`, `J`, `T`, `S`, `RI`, `M`, `MR`, or `BAND`).
4. Without `(FLAG)`: applies to the `SYM` field of all `RTYPE` records in the dataset.
   - Example: ` 34S  cL E$From a least-squares fit to |g-ray energies.` applies to the `E` field of all `L` records in the dataset.
5. With `(FLAG)`: applies to the `SYM` field of the `RTYPE` records that carry the `FLAG`.
   - Example: ` 34S  cL E(A),J(A)$From {+30}Si(|a,|g):resonances.` applies to the `E` and `J` fields of the `L` records that carry the `A` flag, such as ` 34S   L 9981      5  1-                                                    A   `.
6. `FLAG` is placed in column 77 of the record (single character), or assigned in a `FLAG=` continuation record (character string).
7. `LABEL=name` is special case of `CTEXT`, which is only used to relabel the standard heading of a field in the output table, e.g., ` 34S  S$LABEL=C{+2}S`.
