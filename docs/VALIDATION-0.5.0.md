# Release 0.5.0 verification

A fresh Apple Silicon installation completed dependency and all 49 pinned resource downloads, PDF-library verification, and runtime checks. Its native ARM64 Python 3.11.17 / PyTorch 2.11 CPU environment scored the public 8.21-second fixture, including whole-recording scores, one sentence, six word highlights and PDF export. The Qt controller test used the offscreen rendering platform; no manual Mac UI interaction is claimed.

All 71 portable bundles (213 head predictions) were checked on that public fixture. Original and optimized attention differed by at most 6.8e-7 on the 0–10 scale, against a 1e-4 acceptance tolerance. Final-layer vectors agreed with the previously validated implementation within 2e-6. No private recording was used in runtime testing.

The self-contained Platypus installer is supplied unsigned for author signing and notarization. Native Windows acceptance and cleanup evidence are delivered beside the installer. Windows Server 2022 test results do not establish separate Windows 11 verification.

See release artifact JSON reports for exact checksums, numerical results, and platform evidence. The main paper content and disclosure occupy four Interspeech pages, with references continuing onto page five; supplementary material is separate.

## Windows acceptance

A fresh Windows Server 2022 AMD64 instance built and installed the NSIS executable, completed first-run dependency/model setup, and ran the Qt GUI in an active desktop session. The default public audio evaluation produced CSV scores and a PDF; the advanced/simple toggle passed. All 71 bundles (213 predictions) matched the Mac fixture within 0.00002587 on the 0–10 scale (acceptance tolerance 0.001). The executable is unsigned. Windows 11 remains a separate, unverified operating-system target.

The complete local test suite passed 114 tests; the native-Windows-only file-sharing unit test was skipped on Mac. The native Windows inference run exercised the Windows verification path.
