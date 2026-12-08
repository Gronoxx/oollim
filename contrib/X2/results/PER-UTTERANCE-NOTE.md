# The cost of one recording, and of a pass over the corpus

Item 4 of the queue, on a machine the guard declared clean: no paging, 12 GiB
available without this process, and no other process above 1 GiB. Fifty
development recordings, every tenth of the partition, four threads, with
`--verify-once` and `--trim`, which is what a pass of ours uses.

Rewritten on 19 November 2026 against the corrected pass. The figures first
written here came from a run in which A1 and A3 each kept a set of `id(module)`
as its memory of what it had changed, and the release path frees every encoder
after every utterance, so a module landing on the address of a freed one was
never reached while the receipt counted the skip as a success. A1 was 12
instances short of 760 over twenty recordings and A3 left an unknown number of
linear layers in single precision. Everything below is the corrected pass,
`a1a3-redo/per-utterance-A0`, `-A1` and `-A3`. Where a reading changed, it says
so.

## Measured

| option | seconds per recording | against A0 |
|---|---|---|
| A0 | 10.03 | |
| A1 | 9.37 | 6.6 per cent faster |
| A3 | 17.38 | 73.3 per cent slower |

A3 is the finding here. Dynamic int8 quantization makes a recording cost almost
twice what the release costs, on this host, which the protocol's own note on the
instruction set predicts: `lscpu` reports avx and avx2 and no VNNI of any kind,
so integer dot products run without acceleration. The pass with the defect read
73 per cent as well, from 16.08 against 9.31, so this reading did not depend on
the layers the defect left unconverted.

A1's 6.6 per cent is not a result, and the reason is in this module's own
control. The A0 arm of these two passes differs by 7.7 per cent, 9.31 against
10.03 on the same fifty recordings with nothing changed but the day. An
advantage the size of the drift of the thing it is measured against is not an
advantage this host can see. The earlier pass put A1 at 4.5 per cent faster and
this one at 6.6, so the direction is stable and the size is not resolvable here.
A1's case rests on the memory figures.

## The first recording of a run is not like the others

A0's first recording took 57.07 s against a median of 8.52 s for the other
forty-nine, on 2.56 s of audio. That is the page cache: 5.47 GiB of weights read
from disk for the first time. A1's first took 33.56 s and A3's 31.03 s, both
lower because they ran after A0 had already brought those files into memory,
which is itself a reason not to read the first recording of any run as a
measurement of the option. Every figure below is reported twice, with that
recording and without it, because excluding it is a choice and a reader should
see what it costs.

Residuals below are the largest as a percentage of the reading itself. The
projection files report the same quantity against the mean instead, so their
figures are larger and are not these.

| option | fit with it | largest residual | R squared | fit without it | largest residual | R squared |
|---|---|---|---|---|---|---|
| A0 | 8.70 s + 0.29 s/s | 83.5% | 1.0% | 5.95 s + 0.66 s/s | 3.2% | 99.4% |
| A1 | 7.37 s + 0.43 s/s | 74.8% | 7.2% | 5.93 s + 0.63 s/s | 2.4% | 99.6% |
| A3 | 15.63 s + 0.38 s/s | 46.5% | 15.2% | 14.79 s + 0.49 s/s | 4.3% | 96.5% |

With the first recording in, the model explains one per cent of the variance of
A0 and is worthless. Without it, 99.4 and 99.6 per cent for A0 and A1, with the
largest residual under four per cent.

A3's fit is the reading that changed. In the pass with the defect it explained
59 per cent of the variance with a largest residual of 11.4 per cent, and this
note concluded that A3's cost varied in a way a fixed cost plus a rate does not
capture and that its projection was the least trustworthy of the three. In the
corrected pass it explains 96.5 per cent with a largest residual of 4.3 per
cent. The variance was the defect. An option that converts a different,
unpredictable subset of the linear layers on each recording costs a different
amount on each recording, and that is what the old fit was picking up. Once
every instance is asked about itself, A3 is as regular as the other two and its
projection stands with theirs.

## The fixed cost agrees with a measurement taken another way

The fit puts A0's fixed cost at 5.95 s per recording. `CALL-SPLIT-NOTE.md`,
which times the steps of a call in place rather than fitting anything, puts the
building of the three encoders at 5.44 s, which is 2.96 for the two encoders and
2.48 for PhoneticXeus. Two measurements with nothing in common but the subject
agree to within ten per cent.

They do not agree as well on the audio part, and the earlier version of this
note claimed they did. The fitted rate of 0.66 s per second over the sample's
mean of 4.66 s is 3.08 s, against 2.38 s measured for the forwards and the
pooling, 29 per cent apart. The two agree in order and in which part dominates,
and not in size.

So the decomposition is a measured fact in its larger half: a recording costs
about 5.5 to 6 s of encoder construction, which does not depend on the audio,
and about 2.5 to 3 s of inference, which does. The construction is the part two
instruments agree on.

## Derived: a pass over the corpus

From `project_pass.py`, which fits the sample and reads each partition's audio
from the file headers rather than from the rounded `duration_s` of the manifest.
Test is 2,500 recordings and 161.48 minutes, train 2,000 and 133.04, validation
500 and 39.53. The projection has a per-recording term as well as a per-second
one, so the counts matter as much as the minutes. Sources:
`a1a3-redo/projection-A0.json`, `-A1.json` and `-A3.json`, each with its log.

| option | test | train | validation | train and test |
|---|---|---|---|---|
| A0 | 5.92 h | 4.78 h | 1.26 h | 10.69 h |
| A1 | 5.80 h | 4.68 h | 1.24 h | 10.48 h |
| A3 | 11.59 h | 9.31 h | 2.38 h | 20.90 h |

Those are the figures without the first recording of a run. With it the same
files give 6.81, 5.47 and 1.40 h for A0, which is the first recording's 57 s
spread over a partition it has nothing to do with, and is the reason the column
without it is the one quoted.

A0 needs no pass: the X4 store is the A0 of this module, to the bit, which the
store probe of 19 November checked again over six recordings and twenty-four
readings of exactly zero. So the passes that remain are A1 at about ten and a
half hours and A3 at about twenty-one, plus A5, which inherits all but 912 of
its 15,000 extractions.

Derived, and from a sample whose mean duration sits 1.65 per cent below the
development population, 4.66 s against 4.74, which `project_pass.py` reports
itself from the headers. The sample is the development partition and the
projection reaches the test partition, whose mean is 3.87 s, so the test figures
lean on the per-recording term more than the sample does.

## What the persistent and per-encoder paths would do to this

If the fixed cost is the encoder construction, as the two measurements agree,
then building once per process instead of once per recording removes about 5.9 s
of the 8.5 s a recording costs after the first. For A1 over train and test that
is 10.48 h becoming about 3.1 h. That is derived twice over, and it is the reason
those two paths exist.

Both are now measured rather than projected, and they change no feature:
`persistent-identity-pair/PERSISTENT-PAIR-NOTE.md` holds A0, A1 and A3 agreeing
bitwise between the per-call path and the persistent one under `--verify-once`,
over twenty recordings and four blocks, with a planted single-bit change
detected to show the comparison can fail.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host, which the
7.7 per cent drift of the A0 control between two passes of the same fifty
recordings is enough to show. The peaks depend less on the hardware and are
recorded the same way. The hardware and what it changes for this module are in
`contrib/X2/results/HOST-NOTE.md`, with the block itself in
`contrib/X2/results/HOST.json`.
