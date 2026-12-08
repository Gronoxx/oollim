# Three threads do not reproduce the store, and the baseline is what says so

Run on 1 December 2026, to settle whether the passes that produce features can
run two at a time at three threads each rather than four. Six physical cores
cannot give two passes four threads each without oversubscription, so three
would be the thread count that fits. It does not fit for a different reason.

The script is the probe of 19 November, byte for byte, with two changes: its
output directory, and `--threads 3` in place of `--threads 4` in both arms.

## What happened

| arm | threads | exit | largest difference on `xeus`, recording `000010011` |
|---|---|---|---|
| A0, the baseline | 4 | 0 | 0.0, and 24 of 24 readings at 0.0 |
| A0, the baseline | 3 | 1 | 4.530e-06 |
| A1 forced onto four blocks | 4 | 1 | 1.907e-06 |
| A1 forced onto four blocks | 3 | 1 | 4.292e-06 |

The four-thread rows are in `../store-probe-2026-12-01/`. The three-thread rows
are the two logs beside this note.

## What it means, and the baseline is the part that matters

Arm A0 changes nothing. It is the release with the memory hook, and the store it
is checked against was built by the X4 pass at four threads, which notes C9 and
C10 of that module record. At four threads this runner reproduces that store in
every column of every block. At three it does not, and the pass stops at the
first recording on a block the option does not touch.

So the difference is not a property of any option. It is the reduction order of
the matrix multiply changing with the thread count, and the store carries the
order of four threads. The thread count is therefore part of what makes a
feature file comparable with the store, in the same way the option is.

## The figure that settles the thread count

The three-thread disagreement of the baseline, 4.530e-06, is **2.4 times** the
four-thread disagreement that arm A1 produces on the same block and the same
recording, 1.907e-06. That second figure is the one the store probe of 19
November uses to show the check can fail, and it sits in the same order as the
worst score change the acceptance rule of A1 measures.

So running at three threads would put the arithmetic noise of the thread count
above the quantity this module measures. The passes stay at four threads, the
oversubscription of two passes is accepted as a cost in wall clock and not in
result, and every run records its thread count as the condition it is.

## What this does not say

It says nothing about which thread count is faster, and no time in these files
is a measurement. It says nothing about the agreement of any option with human
scores. And it is not a defect of the store or of the runner: two reduction
orders giving different last bits is what floating point addition does, and the
check exists because they do.
