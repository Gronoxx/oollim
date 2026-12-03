# Seven-family matched final/intermediate layer heads v1

All seven existing corpus families; two fixed representation configurations per
construct;42 fresh heads,63 paired development comparisons. Previous/new means
matched refits, not historical deployed checkpoints. Original public train/dev
partitions and eligible rows unchanged. No official tests or private data.

Previous: XEUS-final + PhoneticXeus-final + IPA for accuracy; XLS-R-final +
XEUS-final for fluency/prosody. New: the three locked Spearman leaders from
all-encoder-layers-v1/decisions.json. No layer reselection.

Reuse verified SpeechOcean layer caches and Korean/AESOP development extraction
from layer-transfer-v1. Extract missing training rows on CPU2threads with same
pinned adapters, valid-frame mean/std, no truncation, no neural weight updates.
Cached IPA unchanged. Resume bound to manifests/source/checkpoints/config.

Both configurations select alpha [.001,.01,.1,1,10,100] using identical three
speaker-disjoint folds within each included corpus's training partition,
seed20261202. Selection: mean included-corpus/fold construct Spearman, lower
mean MAE, larger alpha. Corpus-balanced normalized loss; train-only weighted
scaling; gain sqrt(2048/feature width). Then refit included training data only.

Evaluate all three original public development partitions, label whether corpus
is included in training. Report raw0–10 MAE/Spearman and paired speaker-bootstrap
95% differences,2000 seed20261201. Do not average MAE across different rubrics.
Korean fluency/prosody share a source label. Results exploratory; no automatic
promotion, API or paper edits. Save all42 heads and63 comparisons. No paid compute.
