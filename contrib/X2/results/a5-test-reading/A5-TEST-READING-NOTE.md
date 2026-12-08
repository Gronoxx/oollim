# The single reading of the official test partition for the fixed-window option

Read on 18 November 2026, once per window, and not read again. Amendment 7 asks
for two readings of this partition and one run gives both, because `evaluate.py`
reports S1 and S2 from the same pass: S1 applies the released heads to this
option's features, which is deployment without refit, and S2 refits on the
training manifest, which is the primary reading.

The 20 s window gets no reading. Exactly one recording of the 5000 is longer
than 20 s, at 20.408 s, and it is in the training partition. The longest
recording here is 12.22 s, so this option's features for this partition are the
release's bit for bit, which `a5-test/features-identity.json` measured through
the loader rather than argued: zero difference in all four blocks. A reading
would return the release figures and would spend the partition's single use on a
question already answered.

Reach on this partition, from the durations: the 10 s window re-extracts 12 of
the 2500 recordings, 0.48 per cent, and the 5 s window 371, 14.84 per cent. The
rest are inherited from the release store bit for bit. Over the 5000 recordings
of both partitions the same windows re-extract 79 and 832.

## What it is read against

`contrib/X4/results/metrics.json`, the release reading of the same partition,
same 2500 rows, same coverage of 2500 and 2483, same seed 42 and 2000 resamples.
That file was written by an earlier revision of `evaluate.py` than this reading
used. The two revisions differ in four strings of generated prose, four
semicolons turned into full stops in `write_tables`, and in nothing that
computes a figure. The commit that made the change says no number moved and the
diff is four lines of text in a function that formats tables.

## What the two windows cost on this partition

Thirty rows per window, five selection rules by three constructs by two
systems. The figures below are the mean change in Pearson against the release
reading over the five rules, on T-all. Every interval is in the `metrics.json`
of each window.

| system | construct | 10 s window | 5 s window |
|---|---|---|---|
| S1, released heads | accuracy | -0.0001 | -0.0077 |
| S1, released heads | fluency | -0.0003 | -0.0242 |
| S1, released heads | prosody | -0.0002 | -0.0216 |
| S2, refit | accuracy | -0.0010 | -0.0108 |
| S2, refit | fluency | -0.0003 | -0.0082 |
| S2, refit | prosody | -0.0003 | -0.0088 |

**The 10 s window reproduces the release on this partition.** The largest change
over all thirty rows is 0.0011 in Pearson and two rows move upward. That is the
expected result and it is worth having rather than assuming: the 12 recordings
of this partition longer than the window were re-extracted under it and the
partition did not notice. The 79 of the reach paragraph above are the two
partitions together, and only these 12 are here.

**The 5 s window is a real change and the refit absorbs most of it.** Without a
refit the released heads lose 0.024 of Pearson on fluency and 0.022 on prosody.
With a refit those fall to 0.008 and 0.009. The features shift and a head fitted
on the shifted features recovers about two thirds of the loss.

Accuracy goes the other way. Its loss without a refit is 0.0077 and with a refit
0.0108, so refitting does not help there and slightly hurts. Accuracy is the
construct whose block set is `xeus+phoneticxeus+ipa`, the one the release's own
development split makes potentially optimistic, and both readings mark those
rows as exposed.

The MAE moves with the Pearson in every row: worse by 0.044 on S1 fluency and
prosody at 5 s, by 0.013 and 0.015 on S2, and by 0.0004 to 0.0012 at 10 s.

## What this does not say

It does not say which window to use. It says what each costs on the partition
that may be read once, beside what each reaches, which is the pairing the
protocol asks for. A window that changes 1.6 per cent of recordings and nothing
measurable is cheap in both senses.

The reading is of this option's features, not of a change to the release. The
features of the inherited recordings are the release's own, and the agreement
proof for the re-extracted ones is `A5-AGREEMENT-NOTE.md`.
