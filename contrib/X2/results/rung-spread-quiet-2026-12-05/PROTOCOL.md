# The quiet window of 5 December 2026: bounding the spread of the 120 s rung

Written before 17:29 on 5 December 2026, which is the instant of the commit that
introduced it, `5616552`, and committed before any arm of it runs. The figures it
predicts do not exist yet. The first version of this line said 17:42, a time that
had not happened yet: it was guessed from how long the work felt rather than
read from the clock, and the commit it sits in proves it wrong. Nothing else in
this protocol depends on it, but a pre-registration whose own timestamp is
invented is worth less than one that is late. It exists because
`results/rung-120s-spread-2026-12-05/RUNG-SPREAD-NOTE.md` names three things as
owed before this module quotes a saving again, and the first of them is
replicates on a quiet machine.

## What is being measured, and what is not

The quantity is the **run to run spread of the 120 s rung**, for the release arm
and for A1, on this host and under the flags of the retake of this morning. It
is not a new saving, not a new arm and not a new option. If the spread turns out
wider than the saving, the saving this module publishes stops being quotable,
which is a result and not a failure of the window.

The readings this is measured against are the nine pairs the census of
`results/rung-120s-spread-2026-12-05/` admits, and they are these:

| arm | 120 s peaks, GiB | spread |
|---|---|---|
| A0, three readings | 8.209, 8.228, 8.240 | 0.031 |
| A1, three readings | 5.805, 5.823, 6.001 | 0.196 |

with savings from 2.21 to 2.43 GiB over the nine pairs. Three consecutive
readings of one arm bound the spread at 0.033 and six readings across days bound
it at 0.476, so the question this window answers is which of the two a set of
readings taken minutes apart but in separate processes resembles.

## The machine, and why the window is the design

A cost figure needs a quiet machine. This machine is shared with another job
and the window was agreed with it: it stops its test suite, its cell on
the card, its training process and its half-hourly copy for the duration, and it
starts nothing until this work says the window is closed. One event is not
suspended, because it is the owner's instruction and not that job's choice:
a watch on the pod opens one ssh connection on the hour, for about three
seconds. **19:00 falls inside this window**, so the driver below refuses to start
a ladder when the hour is less than fourteen minutes away and waits for it to
pass. That is the retake's practice of this morning carried forward: it
timestamped every line so that a duration containing the other job on this machine's hourly
event could be found and measured again, and a gate that avoids the event is
better than a log that documents it.

## The arms

Each arm is one full ladder of the six durations 15, 30, 45, 60, 90 and 120 s,
with the release memory hook installed, four threads, an 11 GiB ceiling on the
process with swap denied, and the same recordings and resources as the retake.
**The whole ladder is run and not the 120 s rung alone**, because the position of
a duration in its ladder changes its figure, so an isolated 120 s reading would
not be comparable to the readings above.

The order alternates, and that is deliberate:

    A0/q1, A1/q1, A0/q2, A1/q2, A0/q3, A1/q3

Three consecutive readings of one arm are what bounded the spread at 0.033, and
that is the number this window is suspicious of. Alternating puts a ladder of the
other arm, a separate process and about thirteen minutes between any two
readings of the same arm, so the spread measured here cannot be the artefact of
back to back repetition. The pairs are also the pairs a saving is quoted from, by
amendment 14.

The window may not hold all six. The arms are run in the order above and
whichever finish are the measurement, so stopping early loses pairs and biases
nothing. **The first ladder is a measurement and is kept whatever it says.** It is
not a warm-up, because a window where the first reading may be discarded is a
window that chooses its own readings.

## The predictions

Committed before the first arm runs. Each one can fail, and a failure is
reported as a failure.

1. **Every new 120 s reading of the release falls between 8.15 and 8.30 GiB.**
   That is the range of the three existing readings widened by about 0.06 at each
   end. Fails if any new reading falls outside it.
2. **The three new release readings spread at most 0.10 GiB among themselves.**
   Wider than the 0.033 of three back to back readings, far narrower than the
   0.476 across days. Fails on a spread above 0.10.
3. **The three new A1 readings spread more than the three new release readings
   do.** The existing A1 spread, 0.196, is six times the existing release spread,
   0.031. If that is a property of the arm it repeats here. If the two new
   spreads come out comparable, the existing difference was an accident of three
   readings and this prediction has failed.
4. **Every new pair's saving at 120 s falls inside 2.21 to 2.43 GiB**, the
   interval this module publishes. Fails on any pair outside it.
5. **At 15, 30, 45 and 60 s the new pairs put A1 within 0.06 GiB of the
   release**, in either direction. This is the weaker joint claim the card now
   makes about the short durations, and it is tested rather than restated.
6. **No arm is ended by the ceiling.** None of the seven ceilinged arms of the
   retake was, and nothing here asks for more memory than they did.
7. **Within each arm, the 120 s peak does not track the machine state before the
   run.** Pooled over every comparable reading including the new ones, the
   correlation between the peak and `memory_available_gib_before` is below 0.5 in
   absolute value in both arms. The allocator state at the moment the attention
   map is allocated is the suspect the note names and is not instrumented here;
   what can be tested with the fields the records already carry is whether the
   coarse machine state explains the spread, and the prediction is that it does
   not. A correlation above 0.5 would be the more interesting outcome and would
   be reported as such.

## What this window cannot settle

The mechanism. The records rule out the input, the thread count, the ceiling, the
software version and the ladder order, and nothing here instruments the
allocator. If the spread reproduces, this window bounds it on this host under
these flags and says nothing about why.

The number of readings needed is also not known in advance, and six ladders is
what the window holds rather than what the question deserves. If the new spread
lands near the 0.10 of prediction 2, three readings an arm will not have settled
it either, and the note written afterwards will say so.
