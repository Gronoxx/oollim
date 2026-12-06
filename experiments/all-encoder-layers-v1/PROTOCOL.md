# All-encoder layer and combination ablation v1

Registered before new extraction/selection. Extends the completed XLS-R-only
experiment; its results remain separate and unchanged. Offline public
SpeechOcean original train/development only (2000/500 utterances). Official
test and private Stella remain closed. No shipped weights or API changes.

Encoders: XLS-R raw blocks8,12,14,16,19,22,24; XEUS and PhoneticXeus raw
blocks6,10,11,13,15,17,19 (nearest corresponding relative depths of19 blocks).
Retain actual deployed final representation separately when distinct.
Normal pretrained forward passes, no weight updates; PhoneticXeus interCTC
conditioning and final IPA decoding unchanged. Use hooks, not a return_all_hs
switch that could bypass conditioning. IPA17 features reused byte-for-byte.
Cache intermediate pooled means/std only, baseline epsilon1e-5. Verify audio
hashes, frame lengths, hook outputs, finite2048vectors and saved feature schema.

Stage1: each encoder alone, all candidate layers, all three constructs.
Select one candidate block per encoder/construct (including a raw final block
when distinct from the deployed baseline) by three-fold grouped
cross-validation INSIDE original training speakers (seed20261202); jointly
select alpha from [.001,.01,.1,1,10,100] by mean validation Spearman, then
lower MAE, larger alpha, shallower layer. No development labels for shortlist.
Stage2: all seven nonempty encoder combinations, with/without IPA. For each
construct, cross each included encoder's deployed-final and shortlisted-layer
choices (up to8 variants), and select alpha with the same training-only folds.
Fit on all original training rows; evaluate all variants on identical original
development rows. Also reproduce cached archived final controls and include
matched final-layer controls using the same inner-fold rule as new variants.
Train-only scaling per fold; normalized mean-square ridge loss; feature gain
sqrt(2048/block_width), including IPA. Target scale0..10; no clipping.

Report Spearman, MAE, coverage, paired speaker-bootstrap95% intervals for each
configuration versus its matched final control and for construct best versus
matched incumbent (X+P+IPA accuracy, X+R fluency/prosody). Bootstrap2000,
seed20261201, exploratory development intervals. Nominate only delta>=.01,
MAE increase<=.05 and positive lower interval; never automatic deployment.
No new cross-corpus extraction until this screen completes and results reviewed.

Baseline gates: archived head/refit agreement1e-7; fresh final score error<=1e-4
on smoke; cached pooled feature allclose atol1e-3/rtol1e-5 (predeclared backend
float32 allowance from XLS-R diagnostics); unchanged vs hooked same-device
output <=1e-6. Fail closed; no silent exclusion or truncation. Cache hashes bind
source, models, manifests, layers and preprocessing. Fresh final features used
for matched layer comparisons; original cache controls reported separately.

One model resident at a time within this worker, shared GPU lock, allocator fraction.4 and equal
active-time cooldown. CPU2threads for extraction and4 for fitting. Resumable
per-recording receipts and per-fit results; no paid compute. Failures stop queue.
