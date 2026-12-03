# interlanguage.ai: oollim layer-leaders-v3

## Ready endpoint

Base URL: `http://100.79.147.115:8776` over Tailscale, server-to-server only. Profile: `layer-leaders-v3`. Contract: `oollim-utterance-assessment-v1`. The `/v2/` routes remain unchanged because the request/response contract is unchanged; the scoring profile is new.

Use the existing oollim client token, not the website's Azure/Praat key. Supply `Authorization: Bearer <token>`, `Content-Type: application/json`, an identifying `User-Agent`, and a unique persisted `Idempotency-Key` for each recording/profile/reference combination. Never expose the token in browser code.

This is an explicitly selectable new profile, not a silent replacement of `qwk-leaders-v2`. No website code has been changed. Existing callers must deliberately change the base URL and profile together. Keep previous results labelled with their original profile.

## Scoring configuration

| Construct | Training family | Selection method | Representations |
|---|---|---|---|
| Accuracy | koreanocean | 1G-S | XEUS final + XLS-R layer 16 + PhoneticXeus layer 17 + reference IPA diagnostics |
| Fluency | aesopocean | 3RB-C | XEUS layer 17 + XLS-R layer 16 |
| Prosody | koreanocean | 5G-AMAE | XEUS final + XLS-R final; original checkpoint unchanged |

Layer numbers are one-based encoder-block outputs. Neural weights remain frozen. Accuracy and fluency coefficients were retrained using public corpus training speakers, with the existing family-specific development selection rules. Fluency's three-ratio search selected the equal-penalty ratio (1); retaining the search method does not require a nonunit winning ratio. Internal `historical_grid_damae` is the legacy identifier for 5G-AMAE, not a new method.

The new profile has public-development results and runtime parity checks. Earlier private evaluation statistics belong to their original profiles and are not validation of these replacement heads. No private recordings or ratings were used in this rollout.

## Whole utterance only

Send the full supplied recording and its full intended reference text. The API does not split sentences, average sentence scores, or produce word scores. Any sentence/word workflow is a separate website decision and is not validated by whole-utterance results. Do not label utterance scores as word-level accuracy.

Supported: en-US, required reference text with pinned-dictionary coverage, 0.25–120 seconds, audio-bearing containers up to 400 MiB. FFmpeg decodes the audio; encoder preprocessing averages channels and resamples to 16 kHz. The upper duration limit is retained from the previous service; this rollout's live parity tests used three short public recordings, not a new full duration sweep.

## Request and polling

`POST /v2/utterance-evaluations`

```json
{
  "profile": "layer-leaders-v3",
  "sample_language": "en-US",
  "reference_text": "The intended spoken text.",
  "audio": {"name": "recording.m4a", "content_base64": "<base64 bytes>"}
}
```

A successful submission returns HTTP 202 (or 200 for a replay), an `evaluation_id`, `state`, `profile`, and `status_url`. Persist the ID immediately. Poll `GET /v2/utterance-evaluations/{evaluation_id}` until `completed` or `failed`; never submit another job merely because inference is slow.

The service serializes CPU inference and large uploads to control memory. HTTP 429 during inference is normal for a new upload or replay attempt: honor `Retry-After: 30`. Polling existing IDs remains available. If a submission response was lost, reuse the exact same idempotency key and payload after the busy period; never mint a fresh key for an uncertain submission. Changed payload with a reused key returns 409.

Example completed `result.utterance` from the public acceptance recording:

```json
{
  "accuracy_raw_score": 78.34221209953877,
  "accuracy_score": 78.34221209953877,
  "accuracy_clipped": false,
  "fluency_raw_score": 84.18118614679213,
  "fluency_score": 84.18118614679213,
  "fluency_clipped": false,
  "prosody_raw_score": 75.20553847769082,
  "prosody_score": 75.20553847769082,
  "prosody_clipped": false
}
```

**Both raw and display fields are already on the 0–100 scale. Do not multiply by 10 again.** Raw values may exceed the scale; display fields are bounded and the clipping flag preserves that fact. Keep raw values for analyses. `result.models` records family, selection, representation blocks, model version and checkpoint hash for each construct.

`GET /v2/utterance-evaluations/{evaluation_id}/scores.csv` returns exactly one data row. Download results before the 24-hour expiry. `DELETE /v2/utterance-evaluations/{evaluation_id}` deletes completed results; deleting a running evaluation returns 409.

Errors: 401 bad token; 413 upload size; 415 content type; 422 reference/audio/profile/locale validation; 409 conflict or not ready; 429 busy. Worker failures return terminal `failed` with an error code and no substituted scores. A restarted worker produces `worker_restarted`; only after that explicit terminal failure should a retry use a new key.

## Retention, operation and checks

Original upload, reference text, decoded audio and temporary worker outputs are removed on terminal completion/failure. Status and scores persist for up to 24 hours, unless explicitly deleted. Credentials and audio are not logged.

WSL user service: `oollim-layer-leaders-v3.service`; code: `/home/speechtrain/xlsr-layers-v1/code`; jobs: `/home/speechtrain/api-layer-v3/jobs`. CPU only, four compute threads, one inference worker. Other services and the old profile were not reconfigured. User-service autostart is enabled; Windows/WSL and Tailscale still need to be running. The shared Python environment must not be upgraded without repeat validation.

Readiness: authenticated `GET /v2/health` must report `profile: layer-leaders-v3`, `status: ready`. The service verifies bundle checksums before listening; encoder adapters verify pinned model files on inference.

Acceptance passed: three live public-recording predictions versus experiment caches (maximum score discrepancy below 0.001/100); end-to-end authenticated API scoring; wrong-token/old-profile rejection; replay identity; conflict detection; one-row CSV; input cleanup; explicit result deletion. See accompanying acceptance and smoke reports. No paid compute or website deployment was performed.
