# A2 and A4 against the release, and why the average would have adopted one of them

Measured on 4 December 2026. Three refits over the 2,000 training utterances
with cross-validated predictions, then the equivalence test of amendment 3 for
each option against A0: two one-sided tests at alpha = .05 per construct, group
and measure, read off the 90 per cent interval of the paired difference, with
2,000 speaker resamples at seed 42. No test number enters any of this.

## The verdict first

**Neither option is equivalent to the release, so neither is eligible.** The
rule has 81 cells per option: fifteen over everybody, five measures by three
constructs, and 66 by group. **A2 fails 56 of the 81, of which 48 are group
cells, and A4 fails 47, of which 40 are group cells.** Sixteen of A2's failures
and nine of A4's also exclude zero, which the rule reports as a shift and not
merely as something not shown, and all but one of A2's sixteen are group cells.
The counts are labelled because an earlier form of this note gave 48 and 40
without saying they were the group cells, which reads as the whole rule and
undercounts it.

## The result that matters, and it is about the rule and not the options

A2 is one encoder in place of three, XEUS alone with the phone diagnostics kept
for accuracy, and **it is better than the release on the average of every
construct**.

| option | accuracy | fluency | prosody |
|---|---|---|---|
| A0, the release | 0.6821 | 0.7728 | 0.7658 |
| A2, XEUS alone | 0.6845 | 0.7809 | 0.7735 |
| A4, one intermediate layer | 0.6748 | 0.7752 | 0.7732 |

A procedure that picks the option with the best average correlation would have
adopted A2, and it would have been adopting this:

| construct | age gap, release | age gap, A2 | widened by | overall signed error, verdict |
|---|---|---|---|---|
| accuracy | +0.4755 | +0.5768 | **+0.1013** | **equivalent** |
| fluency | +0.1892 | +0.2643 | +0.0751 | not shown, and excludes zero |
| prosody | +0.1913 | +0.3020 | **+0.1106** | not shown |

The age gap is the mean signed error for speakers 18 and over minus the same for
speakers under 18, prediction minus human score, on the 0 to 10 scale.

**In accuracy the overall signed error is certified equivalent while the gap
widens by 0.1013.** That is not a contradiction, it is arithmetic: the option
moves the two groups in opposite directions and they cancel in the mean.

| accuracy, signed error | n | release | A2 | difference | 90 per cent interval |
|---|---|---|---|---|---|
| under 18 | 1,020 | -0.2058 | -0.2620 | -0.0562 | -0.0880 to -0.0254 |
| 18 and over | 980 | +0.2697 | +0.3148 | +0.0451 | +0.0097 to +0.0817 |
| everyone | 2,000 | +0.0272 | +0.0206 | -0.0066 | inside the 0.04 margin |

Both group intervals exclude zero and both lie outside the margin of 0.04. The
overall difference is -0.0066, which passes. So the option becomes **more severe
on speakers under 18 and more generous on speakers 18 and over**, relative to
the scores each group received from humans, and an average-case check certifies
it as equivalent.

A4 shows the same shape in prosody: the gap widens by 0.1189 and the overall
signed error is certified equivalent at a difference of -0.0062. In accuracy A4
narrows the gap slightly, by 0.0247, so the effect is not a fixed property of
cutting cost.

## Why this is worth more than the two rejections

Amendment 3 was recorded on 11 November 2026, before any of these figures
existed, and its reason was written then: a lower-cost option can keep the
correlation while shifting the level of the scores for one group, and a
correlation alone cannot show that. **This is that case, measured.** The
amendment is not a precaution that found nothing. It changed the answer on the
cheapest option this module has, and the option it rejected is the one a
conventional selection on average agreement would have shipped.

It also connects to the one measured group result elsewhere in this
contribution. Module X20 found on 4 December that the age gap of the released
heads is established for accuracy, and that its size and sign depend on which
rater a head was fitted on. So the gap these options widen is a property the
release already has, not one they introduce, and what they do is make it worse
while looking equivalent on average.

## What is not claimed

- **Nothing here is a statement about the test partition**, which no part of this
  measurement reads.
- **Neither option is rejected on cost**, because neither was measured for cost.
  They are rejected on agreement, which is the half that can be measured from the
  saved features with no new pass over the corpus.
- **A2's better average is not a claim that one encoder is enough.** It is a
  cross-validated correlation on the training partition, and the option that
  produced it fails the module's own eligibility rule.
- The age gap is a difference of mean signed errors in two groups of a corpus of
  read speech by Mandarin speakers, and it is not a measure of fairness in any
  wider sense. What it supports is the narrow claim above: the average hid it.

## Where each part is

- The three refits, one option per store because the driver refuses a store with
  more than one: `refit-A0.json`, `refit-A2.json`, `refit-A4.json`
- The two equivalence reports with every cell: `equivalence-A2.json`,
  `equivalence-A4.json`
- The logs, including the driver's self-check: `refits.log`, `equivalence.log`.
  In these and in `refit-combined.log` the lines around each run, which say
  when it started, when it ended, what status the program left, what the
  machine's load was, which comparison follows and why one refit is run per
  store, were typed in the language this work was discussed in and are given in
  English. Nothing a program printed is touched.
- A fourth refit of the three options together, kept only as the reading of the
  correlations that first showed A2 ahead: `refit-combined.log`. The three
  separate refits reproduce its figures exactly, and A4's chosen layers are
  identical in both, which is the check that the split changed nothing.
