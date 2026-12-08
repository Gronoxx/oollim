# The store probe run again, on the machine of 1 December 2026

The probe of 19 November asked whether this runner reproduces the X4 store
bitwise and whether the check that asks notices when it does not. It was run
again on 1 December 2026, after the measuring host changed, because the work
that produces features rather than costs is bitwise determined and a bitwise
claim has to be tested on the machine that will make it.

The script is the one of 19 November, byte for byte, except for its output
directory. Both arms ran under the process ceiling of 11 GiB with swap denied,
which `contrib/X2/AMENDMENT-8.md` records as unchanged in value.

## Arm A0, which is the claim

Exit 0. Twenty-four reference readings, four blocks on each of six recordings,
every one of them exactly 0.0, with no failure and with the twenty-four readings
the report says it expected. The recordings are the first six of the development
manifest, `000010011` to `000010075`, and the blocks are `xeus`, `xlsr`,
`phoneticxeus` and `ipa`. From `probe-A0-report.json`.

So the runner reproduces the store on this host as it did on the other one, and
a pass of this module that inherits features from the store inherits them
correctly here.

## Arm A1 forced, which is the control

Exit 1. A check that cannot fail is not a check, and this arm points the check at
a difference already measured: A1 is forced to verify all four blocks, including
the three it reaches, so the check must stop the pass.

It stopped at the first recording with 1.907e-06 on `xeus`, in
`probe-A1-caught.log`.

That is the same figure as 19 November, on the same recording and the same
block, to the digit. The old reading is in
`contrib/X2/results/store-probe/probe-A1-caught.log`. Two things follow. The
instrument still detects on this machine, which is what the arm exists to show.
And what it detects did not move with the hardware, which is what an identical
processor running identical arithmetic should give, so the figure is a property
of the patch and not of the machine that measured it.

## What this does not say

Nothing here is a cost figure and no time in these files is a measurement. The
persistent path held 5.47 GiB of weights and avoided ten of twelve encoder
builds, and those counts are reported because they say what path ran, not
because they are figures of this host.

The arm that is tested here is A0 against the store and A1 against the blocks it
does not touch. It says nothing about the agreement of any option with human
scores, which is a different question with its own margins.
