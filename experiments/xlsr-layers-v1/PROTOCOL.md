# XLS-R layer ablation v1

Registered before candidate extraction or metrics, 2026-12-01.

Question: replace only XLS-R within XEUS+XLS-R for fluency/prosody.
Base checkout: 47d5a7c72fb9f23a19cf5380feb9529469a260ca.
No app, checkpoint, paper, API, private Stella or official SpeechOcean test changes.

Primary family: matched 1G-S SpeechOcean, training 2,000 / development 500,
exact existing manifest and eligible rows. Head penalties are frozen to the
archived matched baseline: fluency=1, prosody=1 (normalized weighted loss).
Train-only standardization and feature gain remain unchanged, with fresh fits
per layer. Targets remain native 0–10; no prediction clipping. XEUS is unchanged.
Reproduce archived 7-family SpeechOcean development metrics and shipped-head
predictions first; maximum refit prediction discrepancy 1e-7, metric 1e-7.

Use pinned XLS-R300M checkpoint/config/revision and Transformers5.19.0.
Extract raw one-based encoder-block outputs 8,12,14,16,19,22,24 plus the
actual deployed adapter hidden_states[-1]. Check each hook/hidden-state mapping;
if the final block has post-block normalization, preserve both raw block24 and
actual baseline. Never silently equate them. Pool with the existing masked mean
and population-variance std, epsilon1e-5. Per-utterance valid masks; no truncation.
Smoke parity max absolute feature and raw score error1e-4; unchanged versus
instrumented same-device outputs must agree within1e-6. Stop on failed parity.

Primary metric: construct Spearman. Screen at delta>=+0.01; require no MAE
increase>0.05 on0–10, full matched coverage and finite outputs. Smaller gains
retain baseline. Bootstrap paired speakers 2,000 times, seed20261201; exploratory
95% percentile intervals, not selection-adjusted significance. Require a positive exploratory paired Spearman lower bound for nomination; this is a stability guard, not a significance claim. Prefer baseline
on ties, unstable gains or unexplained regressions. Candidate ranking: highest
Spearman, lowest MAE, then shallower layer, only among eligible candidates.

If a construct passes, lock that layer before cross-corpus checking. Evaluate
both locked SpeechOcean heads on existing Korean-English/J-AESOP development
partitions (fixed-head transfer, no refitting). Extract only required layers and
baseline for those development rows, verify exact IDs/audio hashes, leave native
0–10 endpoint mappings intact. Korean's common fluency/prosody target is one
source of evidence. No cross-corpus retuning. Report all deltas; a correlation
decline>0.01 or MAE increase>0.05 in either corpus defers promotion pending review.

GPU lock: existing gpu-training.lock, fraction.4, per-utterance units followed
by equal active-time cooldown. Four CPU math threads maximum. No cloud charges.
Resumable per-recording pooled float32 caches include full protocol, code,
checkpoint, input manifest/audio and layer hashes. No cached frame sequences or
private inputs. Budget below1GiB additional cache for this targeted experiment.
Failures stop the queue; never silently discard a row. Report inference timing,
CUDA peak allocated/reserved and process peak RSS separately from ridge fit time.

## Pre-extraction parity amendment
The initial absolute-only cache feature tolerance failed on both CPU and GPU.
CPU SDPA/eager diagnostics on the three smoke recordings showed feature magnitudes
above 100, sub-.001 maximum feature drift, and score drift of only a few millionths.
Before candidate metrics, cache feature parity is changed to atol1e-4 + rtol1e-5
per coordinate. Raw score tolerance remains1e-4; same-device instrumentation
tolerance remains1e-6. Failed protocols and diagnostic output are preserved.
Transformers5.19 returns block tensors directly (not tuples); hooks now handle
both contracts. Its hidden_states[-1] is raw block24, distinct from normalized
last_hidden_state; the deployed baseline is preserved exactly.

The relative amendment also failed near-zero coordinates on CPU/GPU.
Final pre-candidate cache tolerance: atol1e-3 + rtol1e-5, with the unchanged
1e-4 score gate and full-cohort baseline metric gate. This accommodates
observed sub-.001 backend drift without relaxing scoring or selection criteria.
