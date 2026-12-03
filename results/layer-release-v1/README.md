# Layer-release evaluation aggregates

These files contain no private recording-level predictions, ratings, names, URLs, or file identifiers.

- `two-reference-all.csv`: 70 accuracy, 70 fluency, and 35 prosody configurations, plus human/Azure baselines for each construct; Spearman, QWK, MAE, and marginal 95% intervals. All use 305 recordings and the average of the three separate two-human-reference comparisons. Marginal bootstrap: 2,000 draws, seed 42.
- `paired-two-reference-seed42.json`: 20,000 paired bootstrap draws for the retained-family accuracy/fluency old/new contrast and new-versus-human contrast. Bonferroni correction covers 12 comparisons (two constructs, two contrasts, three metrics), separately from the original final-layer 510-comparison analysis.
- `public-family-comparison.json`: 63 public-development comparisons of matched final/intermediate heads, across seven families, three constructs, and three corpora. These use training-fold-selected ridge controls, not the deployed final-layer heads.
- `encoder-screen/`: complete 156-configuration SpeechOcean development layer screen and the training-only shortlist/protocol. Speaker identifiers in that public protocol refer to the public SpeechOcean corpus, never the private evaluation cohort.

New-head public-development metrics are also retained at `experiments/layer-family-v1/reports/metrics.json` (210 rows). Corpus labels share endpoint mappings but differ in rubric; public MAE is on the 0–10 scale, external MAE on the 0–100 scale. Original final-layer evidence remains in its previous results folders.

The current-leaders profile retains final-layer 1G-S-koreanocean accuracy, intermediate-layer 3RB-C-aesopocean fluency, and final-layer 5G-AMAE-koreanocean prosody. Different heads lead Spearman or MAE; profile choice prioritizes numerical agreement. External comparisons are descriptive and cannot be treated as prospective selection on an untouched test set.

Reproduce the current main table from these aggregates:

```bash
python -m reproduce.layer_leader_tables --output output/layer-leaders
```

Recalculating the statistics requires authorized private inputs. The scripts in `evaluation/layer-release/` read those archives in memory and write aggregates only. They do not run neural inference or fit scoring models.
