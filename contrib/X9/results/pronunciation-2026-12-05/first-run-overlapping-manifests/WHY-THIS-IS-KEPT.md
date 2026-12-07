# The first run of the pronunciation reading, kept because of what it got wrong

This is the run of 03:21 on 5 December 2026. The run that replaced it is in the
published request, at
`contrib/X9/results/pronunciation-2026-12-05/pronunciation.json`. Its held-out
figures are the same as that one's, to the last digit, because the held-out
words come from the pinned dictionary and no manifest touches them. **Its corpus-word table is
wrong** and this directory exists so that the reason is readable rather than
only recorded.

Three manifests were passed, the training manifest, the development manifest and
the test manifest. The twenty rows of the development manifest are all inside the training one, so 5,020
references held 5,000 distinct identifiers, and five of the twenty duplicates
carry a word the pinned dictionary lacks: `balt`, `liya`, `dora's`, `hadi` and
`deeps`. Each was measured twice.

| | first run | corrected |
|---|---|---|
| references checked | 5,020 | 5,000 |
| occurrences | 44 | 39 |
| reference phones | 204 | 184 |
| G1 phone edits | 16 | 15 |
| G2 phone edits | 17 | 15 |
| G1 rates | 0.0784 and 0.3409 | 0.0815 and 0.3590 |
| G2 rates | 0.0833 and 0.3636 | 0.0815 and 0.3590 |

**The error changed a conclusion, which is why it is kept.** The first run made
G1 look better than G2 by one phone edit and one word. With the duplicates
removed the two models read identically, and the reason is that they disagree on
exactly two words of the twenty six, trading one error each: G1 misses
`birdbath` and G2 misses `liya`. A reader of the first table would have thought
the corpus words ordered the two models. They do not.

`pronounce.py` now refuses a recording identifier that appears in more than one
manifest, which `survey.py` has refused since it was written. Two self-check
cases hold that guard, because knowing which manifests to pass is not a guard.
