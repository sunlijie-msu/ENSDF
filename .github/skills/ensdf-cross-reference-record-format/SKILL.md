---
name: ensdf-cross-reference-record-format
description: "Defines ENSDF cross-reference (`X` record) 80-column fields, DSSYM, DSID matching, and placement rules. Use when checking, adding, reordering, or formatting `X` records in an Adopted dataset."
---

# Cross-Reference Record (`X` record)

Given only in Adopted datasets.

```text
Example:
12345678901234567890123456789012345678901234567890123456789012345678901234567890
 34CL  XA34AR EC+B+ DECAY (0.84646 S)                                           
 35S   XD24MG(14N,3PG)                                                          
```

| Field | Columns | Description                                                        |
| :---- | :------ | :----------------------------------------------------------------- |
| NUCID | 1–5     | Nuclide identification                                             |
| CONT  | 6       | Blank                                                              |
| SPACE | 7       | Must be blank                                                      |
| RTYPE | 8       | Record type: `X` (required)                                        |
| DSSYM | 9       | Any ASCII character uniquely identifying the dataset of this DSID  |
| DSID  | 10–39   | Must exactly match the DSID (cols 10–39, line 1) of a dataset      |
| SPACE | 40–80   | Blank                                                              |

## Rules

- `X` records must precede all `L`, `G`, `B`, `E`, `A`, and `DP` records.
- Every `X` record must have a corresponding dataset.
- DSID continued onto a second identification record: match the first record's DSID exactly, including its terminating `,` (printed as an ellipsis).
- Published letters follow `X` record order (first = `A`, second = `B`), irrespective of DSSYM.
- Only the first 14 `X` records get distinct published letters; all others print as `O`. Reorder `X` records to choose which datasets are identified; this affects printed output only.

## Related

- `XREF=` labels on `L` records: `.github/agents/ENSDF-Agent.agent.md` § Cross-Reference Record.
- Adding, removing, or swapping datasets: `.github/skills/xref-label-update/SKILL.md`.
- Dataset names quoted in comments: `.github/skills/comment-quoted-values-check/SKILL.md` § 6.

## Check

`X` record ↔ ENS file name ↔ ENS file line 1 ↔ comment quotation mapping is scripted: `.github/skills/comment-quoted-values-check/SKILL.md` § 6.
