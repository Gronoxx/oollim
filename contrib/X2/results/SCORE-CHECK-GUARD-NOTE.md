# The guard that refused to report A3, and what replaced it

19 November 2026.

## What the guard was

score_check.py compared each block of the feature vector and then raised if the
worst block differed by more than 1.0:

```
 raise ValueError('a block differs by more than one, which is not an attention path
                   difference but a wrong split of the flat vector')
```

That was a sanity check on the cut of the flat vector into its blocks. It was
never the acceptance criterion and nothing about it was ever reported as one.
The acceptance criterion is unchanged by this note and by the change it
describes: a score change of at most 0.01 on the 0 to 10 scale and a Spearman
change of at most 0.001 on the development utterances, with the heads unchanged,
measured against A0 through the same runner.

## Why it had to go

The guard inferred a wrong cut from the size of the difference, which is a proxy,
and a proxy that reads a correct measurement of a quantizing option as a broken
one. A1 binds the scaled dot product path, so a whole unit of movement in a
feature really is impossible for it and the guard was sound. A3 replaces the
arithmetic of every linear layer it reaches, 2268 of them over 12 modules, so
movement of that size is the thing being measured.

Run at 16:04 on 19 November, the A3 check printed its four blocks and then
refused:

```
block xeus           width  2048  max abs difference 7.392e+00
block xlsr           width  2048  max abs difference 3.539e+01
block phoneticxeus   width  2048  max abs difference 8.680e-01
block ipa            width    17  max abs difference 1.590e+00
ValueError: a block differs by more than one, which is not an attention path
            difference but a wrong split of the flat vector
```

So A3 had no score check at all, and the score check is what decides whether an
option is acceptable. The option that changes the arithmetic most was the one
option the checker would not report on.

## What replaced it

The failure the guard was standing in for can be checked exactly rather than
guessed at. Every npz written by extract_option.py carries each block as its own
array beside the flat vector, so the cut by the declared widths can be compared
with the blocks the same file already holds. verify_the_split does that, for the
option file and for the baseline file, and raises if they are not equal bitwise.
Both files pass:

| file | cut equals the stored blocks | summed width | vector width |
| --- | --- | --- | --- |
| per-utterance-A0/features-A0.npz | yes, bitwise | 6161 | 6161 |
| per-utterance-A3/features-A3.npz | yes, bitwise | 6161 | 6161 |

The recording ids of the two files are equal in order, which is what makes the
comparison paired.

The magnitude refusal is kept where it is a true statement about the mechanism
and dropped where it is not. judge_the_blocks refuses a block above 1.0, and a
block outside the reach of the option that moved at all, only for an option
whose reach is the attention path. For an option that replaces the arithmetic of
every linear layer there is nothing left to bound: the cut is checked directly
and the magnitude is reported.

## The magnitudes, as reported figures

A difference means little without the scale of the block it sits in. The xlsr
block spans about 296 and the phonetic block about 5, so the same absolute number
is a rounding error in one and a visible change in the other. Each block now
carries its own range and the ratio.

| block | width | range of A0 | A1 difference | ratio | A3 difference | ratio |
| --- | --- | --- | --- | --- | --- | --- |
| xeus | 2048 | 49.266 | 5.722e-06 | 1.16e-07 | 7.392 | 0.150 |
| xlsr | 2048 | 296.303 | 0.000e+00 | 0.00e+00 | 35.390 | 0.119 |
| phoneticxeus | 2048 | 5.033 | 1.639e-06 | 3.26e-07 | 0.868 | 0.172 |
| ipa | 17 | 7.738 | 3.391e-06 | 4.38e-07 | 1.590 | 0.205 |

These ratios are figures, not a verdict. The verdict on A3 comes from the score
check and from nothing else.

For a sense of what a wrong cut would look like in the same units, the A0 blocks
were deliberately compared against each other in rotated order:

| compared | ratio of the range |
| --- | --- |
| xeus against xlsr | 3.60 |
| xlsr against phoneticxeus | 0.597 |
| phoneticxeus against ipa | 1.65 |
| ipa against xeus | 1.11 |

Three of the four are far above anything A3 produced and one is close enough
that a threshold on this ratio would be a poor check, which is the second reason
the cut is now checked against the stored blocks instead.

## The readings the tool makes about itself

score_check.py now has --self-check, with eight readings, and the pair that
matters is the fourth and the fifth: the same four per-block numbers are refused
under A1 and reported under A3, and the reach of the option is the only thing
that differs between the two readings. The sixth and seventh are the other pair,
on a block outside the reach of the option: 3.3e-04 is refused and 0.0 passes.

```
ok   a cut that matches the stored blocks is bitwise equal
ok   a cut that reads one block where another begins is refused
ok   a file without the separate blocks reports that it was not checked
ok   an option that only binds the attention path cannot move a feature by a whole unit, so these numbers are refused
ok   the same numbers under an option that replaces every linear layer are a result and not a defect
ok   a block the option cannot reach that moved anyway is refused
ok   the same with that block bitwise equal passes
ok   widths that do not sum to the vector width are refused

8 leituras, 0 falhas
```

## Order of events

This note and the change it describes are committed and pushed before the A3
score check is run again, so that the checker that produced the A3 figure is in
the history ahead of the figure.
