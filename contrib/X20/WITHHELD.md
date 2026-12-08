# What the published branch of X20 does not carry

The card of this module says in one line that the run logs and the full figure
checker are on the branch `evidence/X20`, at the same paths. This file is the
list, so the card spends a line on the branch and not a line on every path.

Not on the published branch, and on `evidence/X20` at the same path:

- `results/raters.log`, the log of the run that wrote `results/raters.json`.
- `results/raters-train-only.log`, the log of the run that wrote
  `results/raters-train-only.json`.
- `results/check_figures.py`, the full figure checker, which recomputes the
  figures of the card and of the note that carry a construct or a column label,
  and requires each in the document or documents that state it. The published
  branch carries `results/check_card.py` instead, which derives the figures of
  the card and requires the 21 fits of the two records to agree field by field.
- `WITHHELD.md`, this file.
- `PROTOCOL.md`, with the dated section `## Added on 6 December 2026, after the
  results` at its end. The published branch carries the protocol as recorded on
  10 November 2026, and what the section recorded is in
  `results/RATERS-NOTE.md`, in its last section.
