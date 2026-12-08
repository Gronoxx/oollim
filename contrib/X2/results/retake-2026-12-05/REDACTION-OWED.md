# These files cannot go to a public branch as they stand

Written 5 December 2026, at the same time as the records, so that it is not
discovered later.

Every record in this directory carries absolute paths of the machine that
produced it, and the project directory's own name is in each one. `retake.log`
holds 102 such lines, each cost record holds 10, and the driver and the diary
hold one each. The strings that must not reach the public fork appear here:

| string | where |
|---|---|
| the project directory path, including its name | every cost record, the log, the driver, the diary |
| a scratch path under `/tmp` | the driver, and one line of the log |
| a `pytest` temporary directory of the other job on this machine | one line of the diary |

## Why they are committed like this anyway

This remote is private, and these are the runner's own output. Rewriting a
machine written record before it is first committed would mean the committed
record is not what the runner produced, with nothing to say what changed. The
record is kept as it is, and the redaction is a step with its own commit.

## What the redaction is

The same treatment the other modules received: each path rewritten to
`<repo>/...`, with the `<repo>` prefix standing for the checkout root. For X9
this was `agreement.json`, for X15 `segment_evaluation.json`. The rewrite is
textual and changes no figure.

The arithmetic has to be checked after the rewrite, because a record whose
paths have been edited is a record that has been edited. `check_figures.py` of
the module reads the records and recomputes, and it is what proves the rewrite
touched nothing but prose.

## Where this is tracked besides here

In the ordering constraints of the plan the branch is built from, so that the
step is read by whoever builds it rather than only by whoever opens this
directory.
