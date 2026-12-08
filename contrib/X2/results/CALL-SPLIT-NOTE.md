# Where a scoring call spends its time

Measured to decide between three ways of walking the corpus. It answered that
and it overturned the premise of the question, including the part of it that was
mine.

## The split

Five recordings of the development sample, four threads, exclusive times, with
no hashing cache, which is what the release does on every call.

| step | seconds per call | share | calls per recording |
|---|---|---|---|
| sha256 | 16.15 | 66.6% | 450 |
| build_encoder | 2.96 | 12.2% | 2 |
| build_phoneticxeus | 2.48 | 10.2% | 1 |
| the forwards and the pooling | 2.38 | 9.8% | |
| load_dictionary | 0.28 | 1.2% | 1 |
| masked_pool | 0.00 | 0.0% | 3 |
| read_audio | 0.00 | 0.0% | 1 |
| text_to_phones | 0.00 | 0.0% | 1 |
| | 24.25 | | |

Two thirds of a scoring call is checksum verification, in 450 calls to sha256
per recording. Building the three encoders is 22.4 per cent. The neural network
forwards, which is the work the call exists to do, are 9.8 per cent. The audio
decode and the reference generation are nil, and the dictionary, which the
release reparses on every call at `fusion.py` line 101, is 1.2 per cent.

The times are exclusive: each step excludes the wrapped steps it calls. The
first version timed inclusively, and since sha256 is called from inside
build_encoder through verify_file, the named steps summed to 187.6 s of a 139.4 s
call. The refusal at the end of the script caught that and nothing was
published.

## What follows for the passes

Our own passes already cache the hashing, through `--verify-once`, which is why
a pass measures about 11 s per recording where an uncached call measures 24.25.
That economy was in place before any of this.

What remains after it is about 8.1 s, of which the builds are 5.44 and the
forwards 2.38. So removing the builds, by holding the encoders or by walking the
corpus once per encoder, takes a pass from about 8 to about 2.7 s per recording.
A factor of three, and not the order of magnitude the arithmetic of 7.6 GiB of
weights per call suggested. Every figure in this paragraph is derived from the
table above and the three paths are measured separately before any of it reaches
a card.

An objection of mine that the measurement refuted, stated here because it was
made with confidence: that walking once per encoder pays the audio decode and
the reference generation three times and might therefore lose to holding all
three encoders. Both measure 0.00 s per call. What it does pay three times is
the hashing, and `--verify-once` answers that within each process.

## What follows for the protocol's time figures

`cost_run.py` does not cache the hashing, and should not: it measures the
application, and the application verifies on every call. So the protocol's
seconds per minute of audio carry a fixed cost of about 22 s per call, two
thirds of which is hashing, and that is a property of the release rather than an
artefact of the measurement code.

It explains the shape of those figures. A0 reads 132.4 s per minute of audio at
15 s, 92.9 at 30 s and 137.1 at 120 s. The dip and the rise are a fixed cost
divided by a growing denominator, and then a term that grows faster than the
audio taking over.

And it explains why the linear fit in `cost-with-e1.json` does not work. That
fit reports a fixed cost per call of -25.1 s for A0, 8.2 for A1 and 10.0 for A3,
with largest residuals of 80, 20 and 25 per cent. The direct measurement here
puts the fixed cost at about 21.8 s. A line fitted to a cost with a term growing
faster than its input pushes the intercept down, to a negative number in A0's
case. So the residuals were not noise and the intercept is not a measurement of
the fixed cost. The fixed cost is the figure in this note, and the fitted one
should be read as what it is, a parameter of a model that does not hold.

## Scope

Five recordings of 2.4 to 5.6 s, on a machine shared with another project. The
absolute times are not a measurement and are marked as such in the file. The
ratio is what this is for, and contention slows every step, so it survives
better than the times do. A clean measurement of the per-recording cost of each
of the three paths is item 4 of the queue and needs the machine to itself.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
