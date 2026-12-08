# What the release's per-call asset verification costs, measured on both sides

The release verifies every asset it loads on every call: it reads the file and
hashes it and compares the digest against the one its configuration records.
That is the right behaviour for a released scorer and it is paid once per
utterance, including for the phonetic weights of 2.2 GiB.

`../call-split.json` already attributed 66.6 per cent of an uncached release call
to that checksum, 16.15 s of 24.25 s over 450 calls and 8.18 GiB. That figure is
for the per-call path, where every utterance also rebuilds the three encoders.
Once the persistent path holds the encoders, the question is what share of what
is left the checksum is, and the answer decides whether the card is worth using
for the context-window grid: if the remainder of a pass is mostly a checksum,
moving the encoders to the card buys little, because the card cannot make a
file read faster.

So it was measured directly, on the persistent path, in two arms.

## The two arms

Both arms are `persistent_timing.py` over the same twenty recordings, the first
twenty rows of the training manifest, in one process, with the three encoders
held. The arms differ in one flag. `as-released` hashes every asset on every
call, the way the release does. `hashed-once` passes `--verify-once`, which
memoises `encoders.sha256` on the resolved path, the device, the inode, the size
and the modification time, so a file that changes under the process is hashed
again.

They ran one after the other, with nothing else of this project running and the
card idle, which both files record. The recording ids of the two arms are equal,
so the difference is not a difference between samples.

| arm | first utterance | each one after it | twenty utterances |
|---|---|---|---|
| as-released | 30.979 s | 7.0453 s | 164.84 s |
| hashed-once | 26.552 s | 2.5436 s | 74.88 s |

**The checksum is 4.5017 s per utterance, 63.9 per cent of a pass.** Over the
twenty it is 89.96 s of 164.84 s.

The per-call path measured 66.6 per cent and the persistent path measures 63.9.
The two paths are different and the two figures are not the same measurement,
but the share is two thirds in both, which is the thing that was in doubt.

## What is in the remainder once the checksum is out of it

`gpu_timing.py` measured the three encoders and the pooling of the same twenty
recordings on this processor at 1.9240 s per utterance. The remainder of a pass
is what is left after them: the audio decode, the reference, the phone
diagnostics, the scorer, and the verification.

| arm | pass | encoders and pooling | remainder | remainder share |
|---|---|---|---|---|
| as-released | 7.0453 s | 1.9240 s | 5.1213 s | 72.7 % |
| hashed-once | 2.5436 s | 1.9240 s | 0.6196 s | 24.4 % |

That inverts the arithmetic the card decision rested on. As the release runs,
three quarters of a pass is something the card cannot touch. With each asset
hashed once, three quarters of a pass is the encoders, which is exactly what the
card is for. The consequence for the context-window grid is in
`contrib/X13/results/COST-NOTE.md`.

## What the flag does and does not change

The cache counted 983 verifications over the twenty utterances, 49.15 per
utterance, of 50 distinct assets totalling 5.476 GiB. The `hashed-once` arm read
those 5.476 GiB once. The `as-released` arm read the same assets 983 times.

The flag is a deviation from the release behaviour in speed only, and every file
it is used in records whether it was on. It does not change what is compared:
the digest of each asset is still computed and still checked, once per process
instead of once per utterance, and a file whose inode, size or modification time
moves is hashed again.

That is an argument from the code and not a measurement, and this module's
standard is a measurement. **The per-option identity proof does not cover this
flag yet.** `persistent_check.py` proves the persistent path against the release
per-call path with the checksum behaving as released in both, so the pair of
deviations the passes will carry, `--persistent --verify-once`, is proved only
in half. The other half is being proved before any pass uses it.

## The host

The times are for this host only, and the hardware is in
`contrib/X2/results/HOST-NOTE.md`. Both files carry the host block and its
digest, and `persistent_timing.py` refuses to run unless the committed block is
this machine.

## Figures derived here

Added at 12:30 on 5 December 2026, with the pointer in the first paragraph
corrected in the same edit: it said `call_split.json`, with an underscore, and
no such file exists in this module. The record is `../call-split.json`, and the
program that writes it is `../../call_split.py`, which is where the underscore
came from. Every figure below was checked against the records named, and none of
them is stored in a record: each is an arithmetic step this note takes, which is
why the checker that reads the figures of each note against the records beside it asks for them to be written down.

- 164.84 s: the sum of `all_seconds` in `as-released.json`, over its 20 entries
- 74.88 s: the same sum in `hashed-once.json`
- 7.0453 s: 164.84 less the 30.9793 of `first_utterance_seconds`, over the 19
  that remain, which is the rate with the first utterance of the process out
- 2.5436 s: the same for `hashed-once.json`, 74.88 less 26.5516 over 19
- 4.5017 s: 7.0453 less 2.5436, the checksum per utterance
- 63.9 per cent: 4.5017 of 7.0453
- 89.96 s: 164.84 less 74.88, the checksum over the twenty
- 5.1213 s: 7.0453 less the 1.9240 below
- 0.6196 s: 2.5436 less the same 1.9240
- 72.7 per cent: 5.1213 of 7.0453
- 24.4 per cent: 0.6196 of 2.5436
- 66.6 per cent: `../call-split.json` gives `sha256.seconds_exclusive` of
  80.7307 over 5 recordings, so 16.15 s per recording against a
  `seconds_per_call` of 24.2510, and `calls` of 450 is 90 per recording. The
  note's "16.15 s of 24.25 s over 450 calls" is that, and the record carries the
  share as `share_of_the_call` rather than as a percentage
- 1.9240 s: the processor rate of `contrib/X13/results/COST-NOTE.md`. It is
  another module's figure and this note uses it to say what the remainder of a
  pass would cost without the checksum. It was measured on this host, which
  `contrib/X13/AMENDMENT-3.md` establishes by digest

What this section cannot do is check the arithmetic, and the program that asks
for it says so. It makes the steps visible, so a figure that stops following
from the records has somewhere to be found.
