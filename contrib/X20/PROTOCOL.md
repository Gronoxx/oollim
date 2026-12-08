# X20 protocol: whose judgments the heads learn

Recorded on 10 November 2026, before any head is fitted on single-rater targets. Base: `cburst/oollim` at `31318b5`, with E1 applied.

## SpeechOcean762, public part

- Targets: for each construct (accuracy, fluency, prosody) and each column k = 0 to 4 of `scores-detail.json`, the score in column k. Two reference targets: the mean of the five columns, and their median, which is the release target in `resource/scores.json`. Columns are treated as raters within an utterance, as an assumption.
- Heads: the released `spearman__speechocean` block sets, fitted with the release code on the 2,000 training utterances, the penalty chosen by inner speaker-grouped 5-fold cross-validation (folds by sha256 of the speaker ID). Seven heads per construct: one per column, one on the mean and one on the median.
- Evaluation on the official test partition, once: for every head against every column, the mean and the median, Spearman correlation, MAE and mean signed error (prediction minus score), with speaker bootstrap intervals (2,000 draws, seed 42).
- Groups: the difference in mean signed error between speakers under 18 and speakers 18 and over, for every column as rater and for every head. Reported next to each other, so that a head can be compared with the rater it was trained on.
- All results are descriptive.

## J-AESOP, data owner part

- Rater groups, four raters each, from the rater IDs: native English (`eng1` to `eng4`), Japanese (`jpn1` to `jpn4`), European (`deu1`, `fra1`, `pol1`, `spa1`) and other (`kor1`, `pan1`, `yue1`, `zho1`).
- Targets: for each group and construct, the mean of its raters over the three sections, mapped with 10(y − 1)/9, as in the release.
- Heads: only the ridge heads of the families that contain J-AESOP are refitted, once per group. Features and every other choice are unchanged. The native English group reproduces the former X3f.
- Evaluation: development agreement on the 36 J-AESOP development recordings against every group target (Spearman, MAE, mean signed error and SMD as defined in X6), descriptive, and external agreement through X6 against the release targets.
- Requirement: the mapping between the `J_` speaker IDs of the corpus archive and the `JF` and `JM` IDs of the Zenodo file (open question in E2).

## Exposure

Test rows for heads that use PhoneticXeus are marked as potentially optimistic, following X4.

## Cost

Refits only, on saved features: minutes of CPU for the public part. The data owner part refits a few heads per family.

## Added on 6 December 2026, after the results

Three things this protocol asked for and the run did not deliver, recorded here
rather than by changing the sentences above.

**The exposure mark.** The Exposure section says test rows for heads that use
PhoneticXeus are marked as potentially optimistic. `results/raters.json` does
not carry that mark. Every head uses the same feature blocks as the released
head for its construct, so the exposure is the released one, and this record
does not separate it per head. The card says so.

**The rater side of the age difference.** The protocol asks for the age
difference "for every column as rater" and the run recorded only each head's
gap. That left the claim that a head inherits the difference from its rater
with no rater side measured. It is measured now, by
`results/rater_age.py` into `results/rater-age.json`.

What it supports is this. Each head's own age difference has the same sign as
its rater's in 15 of 15 cells, Pearson +0.9452 and slope +0.4430, so a head
reproduces about 44 per cent of its rater's difference. The Pearson of -0.9643
between the rater's difference and the head's gap is largely built by the
definition: the gap is the head's own difference minus the rater's, so a head
with no age difference at all would give exactly -1.0000 there. It cannot
distinguish the two readings it was offered as deciding between, and neither
reading is established here. Whether any head treats younger speakers
unfairly is not measured in this module, and the quantity that would bear on
it, a conditional standardised difference, is not computed.

**The dependencies named above.** The sections before this addendum name X3f
and X6 as where the saved features and partitions come from. What this module
reads is X4's saved features and the two speaker-disjoint partitions, which is
what the card states.

**The chance baseline.** Nothing in this protocol declared one, and the first
write-up compared 7 of 15 against a chance of 3 of 15. That baseline assumes
the five columns are equally easy to predict and they are not. The comparison
is withdrawn and replaced by the own-column residual of
`results/own_column.py`, which removes the row and column effects before
reading the diagonal.
