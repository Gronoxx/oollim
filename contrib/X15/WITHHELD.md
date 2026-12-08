# What the published branch of X15 does not carry

The card of this module says in one line that the full figure checkers of the
two notes, the complete run logs, the first development log and the dated
corrections of the two notes are on the branch `evidence/X15`, at the same
paths. This file is the list, so the card spends a line on the branch and not
a line on every path.

Not on the published branch, and on `evidence/X15` at the same path:

- `results/development-2026-12-04/check_figures.py`, the full figure checker of
  that reading, which recomputes every figure of the note from the record and
  requires each one in the note's own words.
- `results/test-2026-12-04/check_figures.py`, the same for the reading of the
  official test partition, which also runs `evaluate_segments.py --self-check`
  to count the properties it states.
- `results/development-2026-12-04/x15-development.log`, the log of the
  evaluation as it ran on 4 December 2026. The published branch carries
  `x15-development-2026-12-07.log`, the re-run over the same saved scores,
  which prints every field of the record.
- `WITHHELD.md`, this file.

The published branch carries `results/check_card.py` in place of the two
figure checkers. It derives every figure of Results and Limits from the two
records, the diphthong count, the two scoring logs and the programs that
printed what no record holds, and requires each one in the words the card
states it in.

Sections of files that the published branch carries, removed there and kept on
`evidence/X15` in full:

- `## Deviations and corrections` of
  `results/development-2026-12-04/DEVELOPMENT-NOTE.md`, the dated deviations
  and corrections of that reading.
- `### The two label means, and why they are read from the record` of
  `results/test-2026-12-04/TEST-NOTE.md`.
- In each of the three logs, the published branch carries the program's own
  output between `start` and `end` and not the lines the runner wrote around
  it. Every figure any document reads from these logs is in the part it keeps,
  and each block removed there is on `evidence/X15` in full:
  - `results/development-2026-12-04/scores-train-split.log`, from "the first
    attempt was killed at 1h45 of CPU for giving no progress output, and this
    one gives it" to "the machine is shared, so no duration here is a cost
    measurement", and the dated block that opens "######## Corrected at 20:11
    on 7 December 2026 ########" to the end of the file.
  - `results/test-2026-12-04/scores-test-partition.log`, from "This is the
    single pass the protocol allows over the test partition. No time" to
    "load: 1.40 2.53 2.24", and the dated block that opens "######## Corrected
    at 20:50 on 6 December 2026 ########" to the end of the file.
  - `results/test-2026-12-04/x15-test-reading.log`, from "This is a re-run of
    the evaluation over the scores already saved, and the" to "load: 19.81
    17.41 13.87".
