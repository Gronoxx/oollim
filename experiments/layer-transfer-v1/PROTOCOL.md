# Fixed-head cross-corpus layer comparison

User-authorized follow-up to all-encoder-layers-v1. Compare previous matched
final-layer configurations against the three frozen Spearman leaders selected
in that experiment. Use existing public development partitions only: SpeechOcean,
Korean and J-AESOP. No private Stella, official test, new layer search or retuning.

Reconstruct each head from original SpeechOcean training features and the exact
previously selected alpha; require development predictions to match saved sweep
predictions within1e-7. Reuse original training-only scaling and IPA gain.
Apply those fixed heads to Korean and J-AESOP: this is cross-corpus transfer,
not training on those corpora. All scales retain their existing0–10 endpoint
mappings; compare errors within each corpus, never pool rubrics as interchangeable.
Korean fluency and prosody share a source label.

Extract fresh final and locked candidate representations for identical eligible
development rows; reuse cached IPA. Public audio hashes verified, no truncation.
CPU extraction with2threads avoids long-recording GPU pressure. No preprocessing,
encoder weights, final IPA decoding or deployed models changed. Report same-input
cached-versus-fresh final feature drift as a diagnostic. Source/model/cache hashes
recorded; resume refuses mismatched protocols. One encoder at a time.

Report N, speakers, previous/new MAE, relative error reduction, previous/new
Spearman and paired speaker-bootstrap95% differences (2000,seed20261201).
SpeechOcean selection results remain exploratory. Cross-corpus output is a
locked development check, not a new independent human evaluation. No automatic
promotion; failure stops queue. All3 comparisons are requested even though the
previous+.01 nomination threshold was not met.
