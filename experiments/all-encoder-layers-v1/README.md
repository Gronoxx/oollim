# Running the layer/combinations experiment

Isolated experiment; no changes to app, API, released weights or manuscript.
See PROTOCOL.md for the registered selection and comparison rules.

Remote worker: tmux `all-encoder-layers` on the existing speechtrain WSL account.
Remote log: `/home/speechtrain/all-encoder-layers-v1/run.log`.
Outputs: `/home/speechtrain/all-encoder-layers-v1/comparison/`.

```
bash experiments/all-encoder-layers-v1/run.sh
```

The runner refuses duplicate workers, smoke-tests each encoder, resumes verified
per-recording caches, then runs the training-fold shortlist and156 development
comparison rows. All final-layer controls are refitted with the same inner-fold
penalty selection as candidate configurations. The previous matched1G-S cache
controls are reproduced separately, not conflated with these controls.

All seven nonempty subsets of XLS-R/XEUS/PhoneticXeus, with and without IPA:
3 singles x2 layer choices +3 pairs x4 +1 triple x8 =26 variants;
x2 IPA choices x3 constructs =156 rows. A shortlisted raw block can equal the
baseline numerically; duplicate numerical outcomes are valid controls.

`shortlist.json`: training-speaker-fold layer selections.
`metrics.csv` and `metrics.json`: all development comparisons.
`decisions.json`: best development configuration per construct, compared with
its matched incumbent, with exploratory paired-speaker intervals.
`complete.json`: only written after the entire sweep succeeds.

The bootstrap helper uses seed20261201; inner folds use seed20261202.
No private recordings/ratings or official test rows are loaded.
Failures stop the queue and are recorded in the log and failure JSON. A stopped
worker requires diagnosis; a live tmux session alone is not proof of completion.
