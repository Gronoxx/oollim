# Stella305: old versus new speech representations

The API is ready at `http://100.79.147.115:8778` (Tailscale required). It computes all **35 old and 35 new configurations in one job per recording**, returning accuracy and fluency for each. Prosody is unchanged and is not retested here.

## Run

Keep these together:

- `evaluate_stella_layers.py`
- `stella305.csv`
- `client-token` (or `client-token.txt`)
- `stella/`, containing the recordings

From that directory:

```sh
python -m pip install numpy scipy
python evaluate_stella_layers.py
```

The standard Please Call Stella reference is built into the script. Video containers with an audio track are accepted; decoding happens on the API. Limits remain 400 MiB and 120 seconds. The script matches Drive IDs in the CSV's `URL` column with IDs in filenames and rejects ambiguous duplicates. Blank and wholly NaN rows are ignored.

Rerun the same command after an interruption. Completed results are reused; saved jobs are polled rather than resubmitted. Run only one copy for the same output directory. Explicitly retry terminal failures with:

```sh
python evaluate_stella_layers.py --retry-failed
```

A missing/expired saved server job is reported separately. Only use `--retry-expired` when you intend to reprocess those recordings. An uncertain submission older than the retention window requires reconciliation instead of automatic resubmission.

Recalculate statistics without any API requests:

```sh
python evaluate_stella_layers.py --stats-only
```

Optional: `--token-file PATH`, `--audio PATH`, `--csv PATH`, `--output PATH`, `--reference TEXTFILE`, `--speaker-column COLUMN`, `--bootstrap 5000`, or `--skip-stats`.

## Output

Everything goes into the new **`stella_layer_evaluation/`** folder. Existing `stella_evaluation`, `selection_evaluation` and other prior folders are not modified. Original input CSV/audio are never overwritten. The output folder is bound to the input CSV, reference, API profile and model bundle; use a separate folder if any of those change.

- **`comparison_summary.md`**: concise old/new results for the two previously selected leader configurations.
- **`previous_leaders_comparison.csv`**: accuracy koreanocean/1G-S and fluency aesopocean/3RB-C, with paired difference intervals.
- **`matched_comparisons.csv`**: all 35 family/method comparisons, holding family and method constant while changing representations.
- **`against_previous_leaders.csv`**: every new configuration compared directly with the previous leader for that construct.
- **`stella305_layers.csv`**: original columns plus 140 raw machine-score columns, already on the 0–100 scale.
- **`paired_statistics.json`**: complete paired bootstrap details and numerical warnings.
- **`coverage.csv`**: recording-level completion status.
- **`requests/`**: resumable state and locally saved results. Keep this folder.

## What is compared

Seven families: speechocean, korean, aesop, koreanocean, aesopocean, koreanaesop, aesopkoreanocean.

Five methods: **1G-S, 1G-AMAE, 5G-AMAE, 3RB-C, 3RB-A**. Existing public-training splits, corpus-balanced fitting and method-specific development selection are preserved. The original 3RB accuracy recipe uses refined scalar ridge; the three penalty ratios apply to the fluency encoder blocks. The new accuracy blocks are XEUS final + XLS-R L16 + PhoneticXeus L17 + IPA; new fluency uses XEUS L17 + XLS-R L16.

“Old” means the verified existing matched family/selection bundles. It does not mean the legacy SpeechOcean deployment represented by some early `s-` CSV columns. The client recomputes old and new scores together, so it does not need to guess which historical CSV version is compatible. Identical results for some methods are legitimate when development selection picks identical coefficients.

## Statistics and interpretation

The human reference is the arithmetic mean of **all three** raters; no partial means. Scores use 0–100. Spearman and MAE use raw predictions; QWK clips machine predictions to 0–100 and rounds human and machine values half up to integer categories. Clipping counts are reported, and raw scores remain available.

All differences are **new minus old**: positive favors new for Spearman/QWK; negative favors new for MAE. Relative MAE reduction is also reported in the matched table. Bootstrap samples preserve recording pairing and resample speaker clusters. The default assumes each Drive ID identifies one speaker, consistent with the previous Stella analysis. Supply `--speaker-column` if people have multiple recordings.

The two fixed previous-leader comparisons use at least 5,000 bootstrap draws and intervals adjusted for six comparisons (two constructs × three metrics). The full sweep defaults to 2,000 draws and reports descriptive 95% paired intervals. Its much more extreme multiplicity-adjusted intervals in the JSON are flagged when under-resolved; do not use those flagged intervals to claim significance. An observed improvement and a statistically supported improvement are reported separately, not conflated with an automatic model-promotion decision.

No new calibration is fitted. All 70 new scoring heads were trained and selected using public corpora. The API receives audio and reference text only; private human ratings and the CSV remain on your computer. Repeated external comparisons remain evaluation of a finite exploratory set, not a new untouched confirmation set.

## Service and validation

Profile: `layer-family-comparison-v1`; contract: `oollim-representation-comparison-v1`.

Routes: authenticated `GET /v3/health`, `GET /v3/profile`, `POST /v3/representation-evaluations`, `GET /v3/representation-evaluations/{id}`, `GET /v3/representation-evaluations/{id}/scores.csv`, and `DELETE /v3/representation-evaluations/{id}`. CSV contains 70 rows. Scores and model checksums are validated by the client against the pinned bundle. There is no sentence splitting.

WSL user service: `oollim-layer-family-comparison-v1.service`. The selected-head API remains available separately on 8776. A shared inference lock prevents those two APIs from loading encoder sets simultaneously. Input audio/reference/temporary representations are removed at terminal completion; server results expire after 24 hours. The client saves each completed result immediately, so a multi-day batch does not depend on retaining early server jobs.

Public end-to-end validation passed: all 140 predictions matched cached-feature calculations within 0.000061/100; the two selected new heads exactly matched the previously published v3 coefficients; authentication, 70-row CSV, input cleanup and deletion were checked. Resume, matching, identity checks, paired statistics and report generation also have automated tests. No private recordings were used for these tests.
