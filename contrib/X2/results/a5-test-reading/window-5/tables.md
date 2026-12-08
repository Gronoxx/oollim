# X4 results: the official SpeechOcean762 test partition

Written by `contrib/X4/evaluate.py`. Every figure and every interval is in
`metrics.json`. The predictions are in `predictions.npz`, so these tables can
be rebuilt without extracting again.

Resamples 2000, seed 42. Coverage: T-all 2500, T-cov 2483.

Intervals are 95 per cent speaker cluster bootstrap intervals. The column
"exposed" marks a system whose blocks include `phoneticxeus` or `ipa`. The
released PhoneticXeus configuration lists a development set whose transcripts
come from a split named after this test partition, and `phone_evidence`
derives the `ipa` block from the same checkpoint. Those rows are potentially
optimistic.

## S1. The released heads, exactly as distributed

### T-all

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7089 [0.6491, 0.7533] | 0.7043 [0.6435, 0.7530] | 0.792 [0.725, 0.866] | 0.7089 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7640 [0.7033, 0.8137] | 0.7784 [0.7289, 0.8177] | 0.660 [0.600, 0.732] | 0.7642 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7662 [0.7136, 0.8105] | 0.7786 [0.7236, 0.8185] | 0.674 [0.614, 0.748] | 0.7662 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7089 [0.6491, 0.7533] | 0.7043 [0.6435, 0.7530] | 0.792 [0.725, 0.866] | 0.7089 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7595 [0.6966, 0.8125] | 0.7840 [0.7375, 0.8212] | 0.670 [0.601, 0.752] | 0.7595 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7635 [0.7054, 0.8126] | 0.7842 [0.7328, 0.8219] | 0.682 [0.614, 0.764] | 0.7635 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7150 [0.6552, 0.7578] | 0.7062 [0.6455, 0.7542] | 0.789 [0.724, 0.859] | 0.7150 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7682 [0.7065, 0.8202] | 0.7898 [0.7427, 0.8259] | 0.656 [0.591, 0.735] | 0.7682 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7704 [0.7151, 0.8173] | 0.7879 [0.7348, 0.8257] | 0.670 [0.607, 0.749] | 0.7704 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7150 [0.6552, 0.7578] | 0.7062 [0.6455, 0.7542] | 0.789 [0.724, 0.859] | 0.7150 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7706 [0.7093, 0.8210] | 0.7890 [0.7414, 0.8261] | 0.652 [0.589, 0.727] | 0.7707 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7724 [0.7193, 0.8176] | 0.7871 [0.7341, 0.8263] | 0.666 [0.605, 0.743] | 0.7724 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7150 [0.6552, 0.7578] | 0.7062 [0.6455, 0.7542] | 0.789 [0.724, 0.859] | 0.7150 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7706 [0.7092, 0.8217] | 0.7902 [0.7426, 0.8270] | 0.652 [0.589, 0.731] | 0.7706 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7724 [0.7187, 0.8182] | 0.7880 [0.7353, 0.8265] | 0.667 [0.605, 0.744] | 0.7724 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7100 [0.6507, 0.7546] | 0.7045 [0.6431, 0.7531] | 0.792 [0.725, 0.865] | 0.7100 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7649 [0.7044, 0.8139] | 0.7787 [0.7291, 0.8182] | 0.659 [0.601, 0.732] | 0.7650 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7672 [0.7145, 0.8114] | 0.7794 [0.7236, 0.8192] | 0.673 [0.613, 0.745] | 0.7672 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7100 [0.6507, 0.7546] | 0.7045 [0.6431, 0.7531] | 0.792 [0.725, 0.865] | 0.7100 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7608 [0.6995, 0.8126] | 0.7845 [0.7376, 0.8217] | 0.670 [0.601, 0.749] | 0.7608 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7654 [0.7085, 0.8134] | 0.7852 [0.7334, 0.8228] | 0.680 [0.613, 0.759] | 0.7654 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7160 [0.6561, 0.7591] | 0.7063 [0.6458, 0.7543] | 0.789 [0.724, 0.858] | 0.7160 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7694 [0.7085, 0.8210] | 0.7902 [0.7430, 0.8263] | 0.656 [0.591, 0.733] | 0.7694 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7720 [0.7173, 0.8182] | 0.7887 [0.7362, 0.8266] | 0.669 [0.605, 0.744] | 0.7720 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7160 [0.6561, 0.7591] | 0.7063 [0.6458, 0.7543] | 0.789 [0.724, 0.858] | 0.7160 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7716 [0.7111, 0.8212] | 0.7893 [0.7417, 0.8265] | 0.651 [0.590, 0.726] | 0.7716 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7737 [0.7207, 0.8183] | 0.7879 [0.7340, 0.8267] | 0.665 [0.604, 0.738] | 0.7737 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7160 [0.6561, 0.7591] | 0.7063 [0.6458, 0.7543] | 0.789 [0.724, 0.858] | 0.7160 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7716 [0.7106, 0.8219] | 0.7905 [0.7431, 0.8275] | 0.652 [0.589, 0.728] | 0.7716 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7738 [0.7203, 0.8187] | 0.7888 [0.7359, 0.8271] | 0.665 [0.604, 0.739] | 0.7738 | no |

## S2. The same blocks and penalties refitted on all 2,500 train rows

### T-all

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7057 [0.6421, 0.7540] | 0.6994 [0.6382, 0.7484] | 0.795 [0.732, 0.864] | 0.7057 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7831 [0.7117, 0.8375] | 0.7857 [0.7369, 0.8255] | 0.626 [0.576, 0.685] | 0.7832 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7785 [0.7138, 0.8289] | 0.7788 [0.7226, 0.8220] | 0.643 [0.592, 0.706] | 0.7785 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7057 [0.6421, 0.7540] | 0.6994 [0.6382, 0.7484] | 0.795 [0.732, 0.864] | 0.7057 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7797 [0.7092, 0.8331] | 0.7905 [0.7442, 0.8277] | 0.632 [0.579, 0.695] | 0.7797 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7772 [0.7119, 0.8294] | 0.7854 [0.7325, 0.8245] | 0.644 [0.589, 0.711] | 0.7772 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7124 [0.6490, 0.7604] | 0.7035 [0.6429, 0.7520] | 0.788 [0.728, 0.855] | 0.7124 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7847 [0.7136, 0.8382] | 0.7946 [0.7479, 0.8313] | 0.623 [0.572, 0.686] | 0.7847 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7813 [0.7163, 0.8321] | 0.7880 [0.7354, 0.8280] | 0.637 [0.584, 0.703] | 0.7813 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7124 [0.6490, 0.7604] | 0.7035 [0.6429, 0.7520] | 0.788 [0.728, 0.855] | 0.7124 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7866 [0.7155, 0.8400] | 0.7942 [0.7471, 0.8314] | 0.620 [0.570, 0.682] | 0.7866 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7826 [0.7175, 0.8324] | 0.7869 [0.7339, 0.8279] | 0.636 [0.583, 0.701] | 0.7826 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7124 [0.6490, 0.7604] | 0.7035 [0.6429, 0.7520] | 0.788 [0.728, 0.855] | 0.7124 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7863 [0.7152, 0.8397] | 0.7950 [0.7479, 0.8321] | 0.620 [0.570, 0.683] | 0.7863 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7825 [0.7175, 0.8325] | 0.7878 [0.7349, 0.8284] | 0.635 [0.583, 0.701] | 0.7825 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7071 [0.6431, 0.7556] | 0.6998 [0.6387, 0.7487] | 0.793 [0.731, 0.862] | 0.7071 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7842 [0.7133, 0.8380] | 0.7861 [0.7372, 0.8256] | 0.625 [0.577, 0.683] | 0.7843 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7802 [0.7162, 0.8300] | 0.7799 [0.7242, 0.8229] | 0.641 [0.590, 0.703] | 0.7802 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7071 [0.6431, 0.7556] | 0.6998 [0.6387, 0.7487] | 0.793 [0.731, 0.862] | 0.7071 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7807 [0.7109, 0.8333] | 0.7907 [0.7445, 0.8279] | 0.631 [0.579, 0.694] | 0.7807 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7790 [0.7142, 0.8302] | 0.7863 [0.7336, 0.8255] | 0.641 [0.588, 0.708] | 0.7790 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7141 [0.6506, 0.7621] | 0.7038 [0.6426, 0.7528] | 0.787 [0.727, 0.854] | 0.7141 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7858 [0.7156, 0.8383] | 0.7949 [0.7479, 0.8317] | 0.622 [0.572, 0.683] | 0.7858 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7830 [0.7195, 0.8332] | 0.7889 [0.7364, 0.8288] | 0.635 [0.583, 0.698] | 0.7830 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7141 [0.6506, 0.7621] | 0.7038 [0.6426, 0.7528] | 0.787 [0.727, 0.854] | 0.7141 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7878 [0.7175, 0.8402] | 0.7945 [0.7476, 0.8320] | 0.619 [0.570, 0.679] | 0.7878 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7843 [0.7202, 0.8333] | 0.7879 [0.7344, 0.8283] | 0.633 [0.582, 0.697] | 0.7843 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7141 [0.6506, 0.7621] | 0.7038 [0.6426, 0.7528] | 0.787 [0.727, 0.854] | 0.7141 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7875 [0.7173, 0.8398] | 0.7953 [0.7481, 0.8325] | 0.619 [0.570, 0.680] | 0.7875 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7842 [0.7201, 0.8335] | 0.7887 [0.7357, 0.8288] | 0.633 [0.582, 0.697] | 0.7842 | no |

## Upstream exposure, reported side by side

Both sides of the pairing are fixed in advance, so that neither side
gains the advantage of having been picked by the test partition.

The exposed side is the released application default, the `spearman`
rule, for S1 and S2. For S3 it is the exposed block combination chosen
by the same rule the clean side uses, the highest development Spearman
correlation with ties broken by the lower development mean absolute
error. For S4 it is the network whose block set is the one the released
head uses for that construct, reported as mean and standard deviation
over the five seeds.

The clean side is the S3 system whose blocks contain neither
`phoneticxeus` nor `ipa`, chosen by the rule module X6 uses: the highest
development Spearman correlation, ties broken by the lower development
mean absolute error. X6 averages that Spearman over three corpora with
equal weights and reports a development-size-weighted variant beside
it. S3 fits on one corpus and selects on one development set of 500
utterances, so the mean has a single term and the two weightings select
the same system. There is no second row to report.

For fluency and prosody the released heads, under the `spearman` rule,
use XEUS and XLS-R, which carry no exposure. Those two constructs
therefore have no exposed S1 or S2 row, and their S4 network of the S1
block set is not exposed either. Their pairing shows the clean
reference, the exposed S3 system chosen on development data, and the
descriptive rows.

Below the pre-specified pair, the system that is best by test Pearson
correlation is given for each side, marked descriptive, because that
figure does involve the test partition and carries the advantage of
having been chosen on it.

### T-all

| construct | role | blocks | rule | Pearson [95% CI] or mean ± sd | MAE [95% CI] or mean ± sd | exposed |
|---|---|---|---|---|---|---|
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7089 [0.6491, 0.7533] | 0.792 [0.725, 0.866] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7057 [0.6421, 0.7540] | 0.795 [0.732, 0.864] | yes |
| accuracy | descriptive, best exposed by test Pearson | xeus+phoneticxeus+ipa | S1 historical_grid_damae | 0.7150 [0.6552, 0.7578] | 0.789 [0.724, 0.859] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7866 [0.7155, 0.8400] | 0.620 [0.570, 0.682] | no |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7826 [0.7175, 0.8324] | 0.636 [0.583, 0.701] | no |

### T-cov

| construct | role | blocks | rule | Pearson [95% CI] or mean ± sd | MAE [95% CI] or mean ± sd | exposed |
|---|---|---|---|---|---|---|
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7100 [0.6507, 0.7546] | 0.792 [0.725, 0.865] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7071 [0.6431, 0.7556] | 0.793 [0.731, 0.862] | yes |
| accuracy | descriptive, best exposed by test Pearson | xeus+phoneticxeus+ipa | S1 historical_grid_damae | 0.7160 [0.6561, 0.7591] | 0.789 [0.724, 0.858] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7878 [0.7175, 0.8402] | 0.619 [0.570, 0.679] | no |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7843 [0.7202, 0.8333] | 0.633 [0.582, 0.697] | no |

## Published reference points

Recorded in PROTOCOL.md before this module produced a number, so they
could not inform any choice here. They are not comparisons computed by
this module: the splits, the targets and the metric conventions of those
papers were not re-derived.

- GOPT: fluency 0.753, prosodic 0.760
- HMamba: fluency 0.848, prosodic 0.843

Accuracy figures, and the numbers of Kim et al. 2022, are to be confirmed
against the primary sources at writing time.
