# Which host each cost figure of this module was measured on

Two configurations have run this corpus and a cost figure belongs to a host.
Configuration 1 is a GTX 1660 SUPER with 15.52 GiB of memory and 11.88 of swap,
digest `6f52df75`, the host of `results/HOST.json`. Configuration 2 is an RTX
5060 Ti with 23.37 GiB and 13.84 of swap, digest `82f98147`, the host of
`results/HOST-2026-12-01.json`, which held the machine from 1 to 4 December
2026. On 4 December 2026 configuration 1 returned and its digest was reproduced
bit for bit.

The attribution below is not written by hand. It is produced by
`cost_hosts.py`, so it can be rerun after any new figure and cannot drift away
from the records it describes:

    python contrib/X2/cost_hosts.py --results contrib/X2/results --markdown

## The result

Sixty nine cost figures, sixty on configuration 1, nine on configuration 2, and
**none undetermined**. No figure of this module is unattributed, so none has to
be marked as not sustaining a decision.

Two further files carry a host and are **not figures**, and the table marks each
as such: the confirmation pass that gated the retake window, which runs one
duration under the real flags to prove the flags are the ones the window will
use, and a record that a failed driver wrote to the wrong path and which is kept
as evidence of that failure. The census refuses to print if the count by
configuration does not equal the count of figures, because the first walk of the
retake directory reported 71 figures for a module that had measured 69.

## The order of evidence, and what was refused as evidence

Strongest first: a recorded `host_digest`, then the file being a host block and
carrying its own digest, then the date of the commit that added the file against
the swap window. A digest beats a date, so a figure measured on a swap day with
its host recorded is still attributed.

Two things were tried as evidence and both gave a wrong answer:

- **The file's modification time.** A file checked out of git carries the time
  of the checkout. Every worktree of this repository would give a different
  answer for the same figure, and the first pass over these records dated
  fifty nine figures by mtime before that was noticed.
- **The word "card" in the file.** It occurs in `discarded`, which is ordinary
  prose in these records, and a substring match on it reported a host fact for
  files that name none.

A third error was in the reader rather than the evidence: the records carry
`host_digest` and the first version looked up `digest`, so every file read as
having no host at all and the answer was fifty nine unattributed figures. Each
of the three has a case in the self-check of `cost_hosts.py`, which prints the
count of cases it ran.

## What rides on a configuration 2 figure

One decision does. Amendment 9's memory table, which is where the eligibility
of A1 as the default lower-cost profile is read, comes from
`results/ladders-2026-12-02/` and is configuration 2. Amendment 9 already says
so in its own prose, "measured at 120 s on the host of 1 December", so the
attribution was recorded at the time and is not being corrected here.

The verdict is reported as resting on that host, and three things are worth
stating next to it rather than discovered later:

- **Every arm of that table was measured on the same host**, so the comparison
  between arms is internally valid whatever the host does to the absolute
  numbers.
- **The target is absolute, not relative.** Amendment 3 asks for a peak within
  8 GB, and an absolute threshold read against a figure from another host is
  exactly the comparability problem. A1 reads 5.8500 and 6.0424 GiB against
  8.0000, which is over 2 GiB of margin, and A3 reads 9.0096 and 9.0142, which
  fails by a GiB. Both verdicts would survive a host effect far larger than any
  this measurement could plausibly carry.
- **The direction of the remaining risk is known, and it is the opposite of
  what this note first said.** The first version read "a retake on
  configuration 1 could read higher rather than lower", which is backwards. The
  ceiling of these passes is `MemoryMax=11G` with `MemorySwapMax=0`, and with
  swap denied to the cgroup its anonymous pages cannot be evicted at all, so the
  anonymous part of the peak is not something reclaim can lower. What can be
  evicted is file backed, the mapped model weights above all, and configuration
  1 has 15.52 GiB against 23.37, so an 11 GiB cgroup leaves it about 4 GiB for
  everything else rather than about 12. Eviction of file backed pages is
  therefore likelier there, and a measured peak under eviction understates the
  demand. **A retake on configuration 1 should read equal or lower, not
  higher.**

  That changes which verdict the retake could disturb, which is why it is worth
  getting right rather than leaving as a hedge:

  - A1 at 5.8500 and 6.0424 GiB is nowhere near the ceiling on either host, so
    neither reclaim nor eviction applies to it. Its eligibility is the verdict
    least exposed, not the most.
  - A3 at 9.0096 and 9.0142 could only fall, and it would have to fall a full
    GiB to stop failing. Its failure is safe.
  - The release arm at 8.2246, 8.2410 and 8.2572 is the exposed one. It sits
    0.22 GiB above 8.0000, and amendment 9's ambiguity band is
    [7.4506, 8.0000]. A retake that reads lower by that much would put the
    release inside the band, where its eligibility depends on whether 8 GB
    means 8 GiB or 8 x 10^9 bytes. Amendment 9 already records that this module
    has had one figure in that band before, on the host of 13 November.

## What a retake would cost

Every cost pass of the configuration 2 window, the three A0 replicates and the
two each of A1 and A3, totals 2,594 seconds of compute, which is forty three
minutes. It is cheap in compute and not cheap in scheduling: a cost measurement
needs a quiet machine, so it needs an exclusive window rather than forty three
minutes of a shared one.

The reason to want it is not the verdict, which holds either way, but the table:
a retake would put every cost figure of this module on one host with one digest,
and the module would stop carrying a two host table at all. The A3 persistent
rate is also owed and is also a cost measurement, so one quiet window could
produce both and leave nothing of this kind outstanding.

That is a decision about spending a quiet window and it is not taken here.

**Taken and done on 5 December 2026.** The window ran 01:31 to 03:11 and the
eight records were retaken on configuration 1, in
`results/retake-2026-12-05/`, with the predictions committed first. The nine
configuration 2 files stay where they are and keep their attribution, because a
record is not deleted when it is reproduced. What changed is that each of them
now has a counterpart on the host of every other figure, so no table of this
module has to mix the two: the memory rows of amendment 9 can be stated from
configuration 1 alone.

The retake also settled what the mixing would have cost. **Peaks reproduce
across the two hosts to about a thousandth**, so a memory table that mixed them
would have been right by luck rather than by construction. **Times do not**: 22
of 46 paired rates read 10.2 to 19.4 per cent faster on configuration 1, with
the same i5-10400F, so a time table that mixed them would have been wrong by up
to a fifth. The rule against mixing them now has a magnitude. See
`results/retake-2026-12-05/RETAKE-NOTE.md`, including the three predictions
that failed.

The A3 persistent rate is still owed and is still a cost measurement.

## The full attribution

| figure | configuration | evidence |
|---|---|---|
| `HOST-2026-12-01.json` | config 2 | own digest, this file is a host block 82f98147 |
| `HOST.json` | config 1 | own digest, this file is a host block 6f52df75 |
| `a0-baseline-2026-12-02/cost-A0-b.json` | config 2 | recorded host_digest 82f98147 |
| `a0-baseline-2026-12-02/cost-A0-no-ceiling.json` | config 2 | recorded host_digest 82f98147 |
| `a0-baseline-2026-12-02/cost-A0.json` | config 2 | added 2026-12-02 20:59, strictly inside the configuration 2 window |
| `a1-fixed/cost-120s-A1-2.json` | config 1 | added 2026-11-18 21:36, before configuration 2 arrived |
| `a1-fixed/cost-120s-A1-3.json` | config 1 | added 2026-11-18 21:36, before configuration 2 arrived |
| `a1-fixed/cost-120s-A1-4.json` | config 1 | added 2026-11-18 21:36, before configuration 2 arrived |
| `a1-fixed/phases-A1-no-e1.json` | config 1 | added 2026-11-18 21:36, before configuration 2 arrived |
| `a1-fixed/phases-A1-with-e1.json` | config 1 | added 2026-11-18 21:36, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A0-2.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A0-3.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A0-4.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A1-4-quiet.json` | config 1 | added 2026-11-19 18:14, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A3-2.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A3-3.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/cost-120s-A3-4.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/phases-A3-no-e1-killed.partial.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/phases-A3-no-e1-short.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a1a3-redo/phases-A3-with-e1.json` | config 1 | added 2026-11-19 16:17, before configuration 2 arrived |
| `a5-cost/a5-cost.json` | config 1 | added 2026-11-13 07:53, before configuration 2 arrived |
| `cost-with-e1.json` | config 1 | added 2026-11-12 12:22, before configuration 2 arrived |
| `cost-without-e1.json` | config 1 | added 2026-11-12 11:27, before configuration 2 arrived |
| `fact3-phases-A0-notrim.json` | config 1 | added 2026-11-12 19:06, before configuration 2 arrived |
| `fact3-phases-A0-trim.json` | config 1 | added 2026-11-12 19:06, before configuration 2 arrived |
| `fact4-extract-A1-no-e1.json` | config 1 | added 2026-11-12 19:11, before configuration 2 arrived |
| `ladders-2026-12-02/cost-A0-no-e1.json` | config 2 | recorded host_digest 82f98147 |
| `ladders-2026-12-02/cost-A1-b.json` | config 2 | recorded host_digest 82f98147 |
| `ladders-2026-12-02/cost-A1.json` | config 2 | recorded host_digest 82f98147 |
| `ladders-2026-12-02/cost-A3-b.json` | config 2 | recorded host_digest 82f98147 |
| `ladders-2026-12-02/cost-A3.json` | config 2 | recorded host_digest 82f98147 |
| `no-hook-arm/no-e1-A0-60.json` | config 1 | added 2026-11-19 18:14, before configuration 2 arrived |
| `no-hook-arm/no-e1-A1-120.json` | config 1 | added 2026-11-19 18:14, before configuration 2 arrived |
| `no-hook-arm/no-e1-A1-60.json` | config 1 | added 2026-11-19 18:14, before configuration 2 arrived |
| `phases-A0-no-e1.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `phases-A0.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `phases-A1-no-e1.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `phases-A1.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `phases-A3-no-e1.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `phases-A3.json` | config 1 | added 2026-11-12 17:28, before configuration 2 arrived |
| `receipt-phases-A0.json` | config 1 | added 2026-11-12 17:48, before configuration 2 arrived |
| `receipt-phases-A1.json` | config 1 | added 2026-11-12 17:48, before configuration 2 arrived |
| `receipt-phases-A3.json` | config 1 | added 2026-11-12 17:48, before configuration 2 arrived |
| `retake-2026-12-05/cost-A0-b.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0-no-ceiling-swap-denied-30s-redo.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0-no-ceiling-swap-denied.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0-no-ceiling.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0-no-e1.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0-not-a-measurement.json` | config 1 **not a figure** | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A0.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A1-b.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A1.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A3-b.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/cost-A3.json` | config 1 | recorded host_digest 6f52df75 |
| `retake-2026-12-05/first-attempt-wrong-output-path/cost-A0-not-a-measurement.json` | config 1 **not a figure** | recorded host_digest 6f52df75 |
| `trim-cell/cost-A0-1.json` | config 1 | added 2026-11-13 01:57, before configuration 2 arrived |
| `trim-cell/cost-A0-2.json` | config 1 | added 2026-11-13 01:57, before configuration 2 arrived |
| `trim-cell/cost-A0-3.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-4.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-5.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-6.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-7.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-8.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-1.json` | config 1 | added 2026-11-13 01:57, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-2.json` | config 1 | added 2026-11-13 01:57, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-3.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-4.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-5.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-6.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-7.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
| `trim-cell/cost-A0-trim-8.json` | config 1 | added 2026-11-13 09:22, before configuration 2 arrived |
