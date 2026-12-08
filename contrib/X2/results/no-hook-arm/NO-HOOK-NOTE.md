# The arm without the release memory hook

19 November 2026. Four threads, one recording per duration, verified against the
record by sha256 before each call. Every run in this directory was held inside a
process ceiling of 11 GiB with swap denied to it, which is why one of them is a
kill code rather than a number.

The question the arm asks is narrow and it is not the protocol question. The
release installs a memory hook, called E1 in this repository, and every cost
figure of this module is taken with it installed. That makes the figures of the
release, and it makes one thing invisible: whether the saving an option reports
is the option's own or the hook's. The artifacts here say of themselves that
they are not the protocol arm, in the `arm` field, so no reader can take one of
them for a release figure by accident.

## What was measured

| option | hook | duration | peak resident GiB | resident before the measured work |
| --- | --- | --- | --- | --- |
| A0 | yes | 60 s | 5.278 | 2.993 |
| A0 | no | 60 s | 9.236 | 1.760 |
| A1 | yes | 60 s | 5.302 | 3.043 |
| A1 | no | 60 s | 5.172 | 2.930 |
| A0 | yes | 120 s | 7.781 | 3.012 |
| A0 | no | 120 s | does not complete under 11 GiB | |
| A1 | yes | 120 s | 5.823 | 3.151 |
| A1 | no | 120 s | 5.631 | 2.928 |

The two rows with the hook at 120 s and the A0 row with the hook at 60 s come
from `../a1a3-redo/cost-120s-A0-4.json`. The A1 rows with the hook come from
`../a1a3-redo/cost-120s-A1-4-quiet.json`, the remeasurement of 19 November on a
quiet machine. The rows without the hook are the four files beside this note.

## Reading 1: the size of the A1 claim depends on the hook, and almost entirely

**Which A1 record the "with hook" rows are.** Added 5 December 2026. Two A1
ladders exist at four threads, `../a1-fixed/cost-120s-A1-4.json` and
`../a1a3-redo/cost-120s-A1-4-quiet.json`, and the rows above are the **quiet**
one. The card of this module had followed this file and `../a1a3-redo/` had
followed the other, which is how the two came to report 1.958 and 1.962 GiB for
the same saving. Every figure of this file that compares across directories is
therefore one of two readings, and the other is given beside it below.

With the hook installed, A1 costs 0.024 GiB more than the baseline at 60 s and
saves 1.96 GiB at 120 s, against the quiet record. Against the other A1 record
those read 0.053 more and 1.96 saved. The saving is quoted to two decimals
because the two records differ by more than the third. Without it, the gap at 60 s is 4.065 GiB in A1's
favour, and at 120 s it is not a gap at all but a difference in kind: A1
completes at 5.631 GiB and the baseline is killed by the ceiling.

A1 without the hook at 120 s is also 2.150 GiB under the baseline with the hook,
which is the comparison a reader reaches for when asking whether the option could
stand in for the hook. It can, on this host, at this duration, by this measure.
One pair of readings is not a recommendation and this note makes none.

## Reading 2: the two mechanisms do not add, and the second one taken costs

The hook takes the baseline from 9.236 to 5.278 GiB at 60 s, a saving of 3.959.
Taken on top of A1 it saves nothing, **and that is the one conclusion here that
holds under either A1 record**. Against the quiet one A1 goes from 5.172 to
5.302 at 60 s and from 5.631 to 5.823 at 120 s, so the hook costs 0.130 and
0.192 GiB. Against the other it goes to 5.330 and 5.819, so the hook costs 0.158
and 0.188. The cost is between **0.130 and 0.158** at 60 s and between **0.188
and 0.192** at 120 s, it is positive at both durations under both records, and
the hook costs rather than
saving. The straightforward account is that both work on the same memory. A1
removes the materialised attention product the hook was there to manage, and once
it is gone the hook has nothing left to take and what is left of it is its own
overhead.

Those two figures are small, so the question is whether they are above the noise.
Two readings of the A1 ladder at four threads, one of them on a machine under
load and one on a quiet machine, differ by at most 0.053 GiB at any duration.
0.130 and 0.192 are 2.5 and **3.7** times that spread, and the other record's
0.158 and 0.188 are 3.0 and 3.6 times it. This file said 3.6 for the second of
those from the day it was written, and a figure checker recomputed it on 5
December: 0.191868 over 0.052525 is 3.65, which is 3.7 and not 3.6. The smallest
of the four multiples is **2.47**, at 60 s against the quiet record, so the
hook's cost is between about two and a half and nearly four times the spread
between two readings of the same thing. They are above the noise of
this measurement and each of them still rests on a single artifact on the side
without the hook.

## Reading 3: A1's own figure hardly moves, and the baseline's moves by four

A1 reads 5.172 and 5.302 at 60 s across the two arms, and 5.631 and 5.823 at
120 s. The baseline reads 9.236 and 5.278 at 60 s. Put the other way: most of
what the release reports as the baseline's memory behaviour at 60 s is the hook,
and almost none of what it reports for A1 is.

## The control reproduced three times

The point of running the baseline without the hook was to check a number that had
been assembled by hand. It reads 9.214 GiB in that hand-made file, 9.231 in the
first pass of this arm and 9.236 here, three readings with a spread of 0.022 GiB.
The hand-made figure stands.

## The non-completion is a result, and it has a receipt

`no-e1-A0-120-killed.log` and `no-e1-A0-120-killed-first.log` are two independent
runs of the baseline without the hook at 120 s, killed with 137 at 17:04:15 and
at 16:45:30. In each, the one line from the shell that reports the kill was in
the language of this machine's locale and is given in English. 137 is the cgroup refusing to let the process past `MemoryMax=11G`
with `MemorySwapMax=0`. It is a bound and not a peak: the configuration needs
more than 11 GiB on this host, and how much more this arm does not say.

Why that distinction is worth the paragraph: at 15:53 on this same day a run of
this same class took the host to the floor, the queue above it died with it, and
`earlyoom` had to terminate what was left. The reading was lost and so was an
hour of work that had nothing to do with it. The ceiling turns that into a line
in a log. During the two kills recorded here, the host kept half of its memory
free.

## The machine, from the host's own record rather than from mine

`earlyoom` logs the state of the host every five minutes, and that log is the
audit for the window these runs occupy. Between 16:43:49 and 17:08:49 it printed
six readings. Available memory never fell below 50.69 per cent and free swap
never below 90.10 per cent, and it terminated nothing. The lowest of the six,
7140 of 14086 MiB at 16:43:49, falls inside the baseline run that the ceiling
killed, which is the shape the ceiling was installed to produce: the run dies and
the host does not notice.

## The first pass measured all three and wrote none of them

Four logs here end in `-refused`. The first pass of this arm ran the three
measurements and then the runner refused to write their artifacts, because a cost
file covering one duration out of the six the protocol names is confusable with
the ladder, and the flag that says the omission is deliberate had not been
passed. The guard was right and the script was wrong. The second pass passes
`--reason-for-missing`, the refusal is in the `durations_missing` field of each
file, and the logs of the first pass are kept because the numbers in them are
what the second pass had to reproduce.

## What this arm does not say

One host, one recording per duration, four threads, one artifact per cell on the
side without the hook, and a single kill code where the eighth cell should have a
number. A3 is absent: it fails the score half of the acceptance rule on the
development sample by between 35 and 49 times the margin, and failing one half is
enough. Nothing here is a statement about which profile the release should carry
by default.
