# oollim 0.5.0

The default Current leaders profile combines final-layer koreanocean / 1G-S accuracy, intermediate-layer aesopocean / 3RB-C fluency, and final-layer koreanocean / 5G-AMAE prosody. The release preserves all original coefficients and adds portable packaging for the evaluated intermediate-layer heads. No private ratings are used to fit or calibrate these models.

Advanced options reveals per-construct family, ridge, layer and representation controls. Menus offer only combinations with packaged trained weights. Simple options returns to the default profile. Command-line legacy family/selection and model-file options remain supported.

Intermediate representations use full encoder forward passes and capture XEUS block 17, XLS-R block 16 and, for alternative accuracy heads, PhoneticXeus block 17. Final PhoneticXeus outputs still supply IPA evidence. Encoders remain frozen. Accuracy alternatives add XLS-R; fluency alternatives retain XEUS + XLS-R. Prosody retains the original representations.

Whole-recording raw scores remain on the 0–10 training scale, without clipping or private-data calibration. Sentence scoring and word phone-support highlights retain their experimental status. Installer signing and native test evidence are supplied with the release artifacts; unsigned builds must not be described as notarized.

The release includes revised papers with layer ablations, mean absolute error and matched two-rater comparisons. A higher point estimate does not alone establish statistical superiority: the new fluency QWK comparison with humans crosses zero after the prespecified multiple-comparison adjustment.

## Numerical checks

On the public 8.21-second acceptance recording, 71 portable profiles (213 head predictions) were checked on Apple Silicon. Original attention and optimized attention differed by at most 0.00000068 on the 0–10 score scale, below the 0.0001 acceptance tolerance. Final-layer features also matched the previous validated runtime within 0.000002; IPA features were identical. These are numerical-parity checks, not new validity estimates.
