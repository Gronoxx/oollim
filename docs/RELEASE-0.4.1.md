# oollim 0.4.1: inference efficiency and independent audit

This release retains all existing trained heads, feature definitions, input context,
score scales and selection options. No private ratings were used for optimization.

## Implementation

- Integrates the contributed PhoneticXeus attention-map cleanup (PR #1), public-resource
  audit (PR #2), and official SpeechOcean test evaluation (PR #3), preserving authorship.
- Reuses SHA-256 digests within a process while file identity, size and nanosecond
  modification/change timestamps remain unchanged. Every expected checksum is still
  compared. Changed files are rehashed; files changing during verification are rejected.
  No persistent cross-process trust cache is created.
- Uses inference-only PyTorch scaled-dot-product attention for the pinned ESPnet and
  PhoneticXeus attention classes, preserving relative-position terms and masks. The
  implementation is independently reconstructed from the contributor's record, not a
  copy of the private experimental branch. Training/gradient-enabled calls retain the
  original implementation. Set `OOLLIM_ATTENTION=original` for numerical comparison.
- Applies the optimization to whole-utterance and sentence/word GUI processing.

The submitted E1 patch is score-preserving. SDPA can introduce floating-point rounding
changes; validation reports those differences rather than claiming bitwise identity.
The contributor's performance figures belong to their implementation and hardware,
not this reconstruction. Windowing, quantization, new encoders and retraining are not
included. Existing manuscript measurements describe the earlier software version.

## Reproduction notes

The public-resource audit identifies unresolved Korean archive provenance/exclusion
records and J-AESOP rating-file identifiers. The actual training archive is needed to
resolve those discrepancies; this release does not silently change corpus preparation.
The contributed official-test results are supplemental evidence and do not replace
or change the private-evaluation tables. Their PhoneticXeus exposure caveat applies.

## Distribution

The Mac installer is unsigned and must be signed/notarized again by the publisher.
Windows builds are unsigned. Release-specific validation is recorded separately;
previous installer tests are not presented as tests of this update.

## Local validation

On Apple Silicon, checksum reuse produced bit-identical feature blocks and all 126 head outputs for the 8.21-second public SpeechOcean fixture. SDPA changed scores by at most 0.000000662 on that fixture and 0.0000131 on a 120-second repeated-speech stress input, on the raw 0–10 scale (acceptance threshold 0.0001). All 38 intended attention instances ran through SDPA. Sentence and word score changes were below 0.0000032. The full repository suite passed 89 tests; the offscreen Qt controller completed audio processing and PDF export. See [machine-readable validation](runtime-validation-0.4.1.json). These checks establish numerical preservation on the tested inputs, not corpus-wide statistical equivalence.

The reproduction table renderer now uses the same 1G-S, 1G-AMAE, 5G-AMAE, 3RB-C and 3RB-A names as the manuscript; numerical results are unchanged. On Windows, checksum reuse is scoped to inference and retains read-only handles that deny ordinary writes, deletion and replacement. Handles and cached digests are released when the final inference scope exits, including error paths; at most 128 handles are retained. Outside inference, Windows rehashes normally so installer downloads and renames remain unaffected. This replaces an unsuccessful timestamp-only Windows cache; the mechanism is not protection against a malicious process or previously established writable mappings.

## Windows validation

The rebuilt NSIS installer passed fresh application setup, dependency/model acquisition, CLI inference and resume, and native Qt controller-driven audio-to-PDF processing on an active Windows Server 2022 desktop. The 8.21-second public fixture produced 126 head outputs; the largest original-versus-SDPA difference was 0.000001602 on the raw 0–10 scale, below the 0.0001 tolerance, with all 38 attention calls covered. Installed scoring-source checksums matched the release. Native read-lock tests passed digest reuse, normal-reader compatibility, blocked writes/deletion/replacement, post-release rehashing, nested/error cleanup, installer-file rename and the handle limit. Windows 11 and manual file-picker interaction were not tested; the test account had administrator membership with the scheduled task using a limited token.
