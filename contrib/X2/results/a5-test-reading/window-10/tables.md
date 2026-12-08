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
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7164 [0.6540, 0.7625] | 0.7047 [0.6432, 0.7528] | 0.785 [0.723, 0.855] | 0.7164 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7879 [0.7222, 0.8396] | 0.7882 [0.7388, 0.8271] | 0.621 [0.573, 0.682] | 0.7879 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7885 [0.7319, 0.8345] | 0.7859 [0.7305, 0.8271] | 0.633 [0.582, 0.696] | 0.7885 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7164 [0.6540, 0.7625] | 0.7047 [0.6432, 0.7528] | 0.785 [0.723, 0.855] | 0.7164 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7866 [0.7184, 0.8399] | 0.7953 [0.7487, 0.8316] | 0.621 [0.567, 0.687] | 0.7866 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7864 [0.7238, 0.8360] | 0.7923 [0.7406, 0.8309] | 0.635 [0.578, 0.704] | 0.7864 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7226 [0.6597, 0.7671] | 0.7066 [0.6459, 0.7545] | 0.781 [0.722, 0.847] | 0.7226 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7918 [0.7244, 0.8435] | 0.7992 [0.7525, 0.8359] | 0.612 [0.561, 0.676] | 0.7918 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7912 [0.7315, 0.8397] | 0.7947 [0.7418, 0.8340] | 0.626 [0.572, 0.692] | 0.7912 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7226 [0.6597, 0.7671] | 0.7066 [0.6459, 0.7545] | 0.781 [0.722, 0.847] | 0.7226 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7931 [0.7268, 0.8444] | 0.7979 [0.7509, 0.8346] | 0.611 [0.561, 0.672] | 0.7931 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7929 [0.7354, 0.8399] | 0.7936 [0.7395, 0.8333] | 0.624 [0.572, 0.689] | 0.7929 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7226 [0.6597, 0.7671] | 0.7066 [0.6459, 0.7545] | 0.781 [0.722, 0.847] | 0.7226 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7931 [0.7265, 0.8449] | 0.7992 [0.7525, 0.8358] | 0.610 [0.560, 0.672] | 0.7931 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7927 [0.7344, 0.8403] | 0.7945 [0.7408, 0.8340] | 0.624 [0.571, 0.689] | 0.7927 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7174 [0.6550, 0.7635] | 0.7049 [0.6431, 0.7533] | 0.784 [0.723, 0.853] | 0.7174 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7887 [0.7229, 0.8400] | 0.7884 [0.7392, 0.8273] | 0.621 [0.574, 0.678] | 0.7887 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7897 [0.7324, 0.8355] | 0.7867 [0.7308, 0.8280] | 0.631 [0.581, 0.693] | 0.7897 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7174 [0.6550, 0.7635] | 0.7049 [0.6431, 0.7533] | 0.784 [0.723, 0.853] | 0.7174 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7877 [0.7196, 0.8402] | 0.7956 [0.7496, 0.8319] | 0.620 [0.568, 0.684] | 0.7877 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7883 [0.7265, 0.8373] | 0.7932 [0.7414, 0.8319] | 0.632 [0.577, 0.699] | 0.7883 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7235 [0.6608, 0.7685] | 0.7066 [0.6455, 0.7546] | 0.781 [0.722, 0.847] | 0.7235 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7928 [0.7261, 0.8440] | 0.7995 [0.7532, 0.8359] | 0.611 [0.560, 0.673] | 0.7928 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7928 [0.7332, 0.8405] | 0.7955 [0.7426, 0.8347] | 0.624 [0.571, 0.688] | 0.7928 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7235 [0.6608, 0.7685] | 0.7066 [0.6455, 0.7546] | 0.781 [0.722, 0.847] | 0.7235 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7940 [0.7278, 0.8449] | 0.7982 [0.7508, 0.8352] | 0.610 [0.561, 0.669] | 0.7940 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7942 [0.7366, 0.8407] | 0.7944 [0.7403, 0.8344] | 0.622 [0.571, 0.685] | 0.7942 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7235 [0.6608, 0.7685] | 0.7066 [0.6455, 0.7546] | 0.781 [0.722, 0.847] | 0.7235 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7941 [0.7277, 0.8452] | 0.7994 [0.7528, 0.8360] | 0.609 [0.560, 0.669] | 0.7941 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7942 [0.7358, 0.8414] | 0.7953 [0.7414, 0.8348] | 0.622 [0.570, 0.686] | 0.7942 | no |

## S2. The same blocks and penalties refitted on all 2,500 train rows

### T-all

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7155 [0.6511, 0.7640] | 0.7048 [0.6428, 0.7536] | 0.788 [0.727, 0.856] | 0.7155 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7914 [0.7181, 0.8459] | 0.7895 [0.7402, 0.8286] | 0.613 [0.565, 0.672] | 0.7914 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7878 [0.7241, 0.8371] | 0.7829 [0.7277, 0.8255] | 0.626 [0.577, 0.689] | 0.7878 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7155 [0.6511, 0.7640] | 0.7048 [0.6428, 0.7536] | 0.788 [0.727, 0.856] | 0.7155 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7875 [0.7147, 0.8422] | 0.7939 [0.7475, 0.8307] | 0.617 [0.567, 0.681] | 0.7875 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7856 [0.7182, 0.8377] | 0.7908 [0.7389, 0.8300] | 0.628 [0.574, 0.694] | 0.7856 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7223 [0.6587, 0.7700] | 0.7070 [0.6455, 0.7555] | 0.782 [0.724, 0.848] | 0.7223 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7924 [0.7192, 0.8466] | 0.7979 [0.7510, 0.8345] | 0.609 [0.560, 0.671] | 0.7924 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7896 [0.7235, 0.8408] | 0.7927 [0.7404, 0.8324] | 0.621 [0.569, 0.686] | 0.7896 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7223 [0.6587, 0.7700] | 0.7070 [0.6455, 0.7555] | 0.782 [0.724, 0.848] | 0.7223 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7944 [0.7209, 0.8486] | 0.7973 [0.7500, 0.8346] | 0.606 [0.558, 0.666] | 0.7944 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7910 [0.7258, 0.8407] | 0.7908 [0.7371, 0.8314] | 0.620 [0.569, 0.685] | 0.7910 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7223 [0.6587, 0.7700] | 0.7070 [0.6455, 0.7555] | 0.782 [0.724, 0.848] | 0.7223 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7941 [0.7205, 0.8485] | 0.7982 [0.7513, 0.8352] | 0.606 [0.557, 0.667] | 0.7941 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7908 [0.7254, 0.8413] | 0.7920 [0.7386, 0.8321] | 0.619 [0.568, 0.685] | 0.7908 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7170 [0.6525, 0.7657] | 0.7051 [0.6430, 0.7537] | 0.786 [0.726, 0.854] | 0.7170 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7925 [0.7206, 0.8462] | 0.7899 [0.7406, 0.8292] | 0.612 [0.566, 0.670] | 0.7926 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7893 [0.7256, 0.8379] | 0.7839 [0.7285, 0.8262] | 0.624 [0.576, 0.685] | 0.7893 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7170 [0.6525, 0.7657] | 0.7051 [0.6430, 0.7537] | 0.786 [0.726, 0.854] | 0.7170 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7888 [0.7173, 0.8423] | 0.7943 [0.7474, 0.8314] | 0.616 [0.567, 0.678] | 0.7888 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7878 [0.7216, 0.8387] | 0.7919 [0.7398, 0.8308] | 0.625 [0.572, 0.689] | 0.7878 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7239 [0.6601, 0.7713] | 0.7073 [0.6449, 0.7559] | 0.781 [0.723, 0.846] | 0.7239 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7937 [0.7217, 0.8467] | 0.7983 [0.7508, 0.8351] | 0.608 [0.560, 0.668] | 0.7937 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7916 [0.7266, 0.8413] | 0.7937 [0.7417, 0.8330] | 0.618 [0.567, 0.681] | 0.7916 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7239 [0.6601, 0.7713] | 0.7073 [0.6449, 0.7559] | 0.781 [0.723, 0.846] | 0.7239 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7957 [0.7235, 0.8487] | 0.7977 [0.7504, 0.8349] | 0.605 [0.558, 0.663] | 0.7957 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7927 [0.7283, 0.8417] | 0.7918 [0.7379, 0.8324] | 0.617 [0.568, 0.679] | 0.7927 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7239 [0.6601, 0.7713] | 0.7073 [0.6449, 0.7559] | 0.781 [0.723, 0.846] | 0.7239 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7954 [0.7233, 0.8487] | 0.7986 [0.7515, 0.8355] | 0.605 [0.558, 0.664] | 0.7954 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7926 [0.7280, 0.8421] | 0.7930 [0.7398, 0.8328] | 0.617 [0.567, 0.679] | 0.7926 | no |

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
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7164 [0.6540, 0.7625] | 0.785 [0.723, 0.855] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7155 [0.6511, 0.7640] | 0.788 [0.727, 0.856] | yes |
| accuracy | descriptive, best exposed by test Pearson | xeus+phoneticxeus+ipa | S1 historical_grid_damae | 0.7226 [0.6597, 0.7671] | 0.781 [0.722, 0.847] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7944 [0.7209, 0.8486] | 0.606 [0.558, 0.666] | no |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S1 banded_3ratio_spearman | 0.7929 [0.7354, 0.8399] | 0.624 [0.572, 0.689] | no |

### T-cov

| construct | role | blocks | rule | Pearson [95% CI] or mean ± sd | MAE [95% CI] or mean ± sd | exposed |
|---|---|---|---|---|---|---|
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7174 [0.6550, 0.7635] | 0.784 [0.723, 0.853] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7170 [0.6525, 0.7657] | 0.786 [0.726, 0.854] | yes |
| accuracy | descriptive, best exposed by test Pearson | xeus+phoneticxeus+ipa | S2 historical_grid_damae | 0.7239 [0.6601, 0.7713] | 0.781 [0.723, 0.846] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7957 [0.7235, 0.8487] | 0.605 [0.558, 0.663] | no |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S1 banded_3ratio_spearman | 0.7942 [0.7366, 0.8407] | 0.622 [0.571, 0.685] | no |

## Published reference points

Recorded in PROTOCOL.md before this module produced a number, so they
could not inform any choice here. They are not comparisons computed by
this module: the splits, the targets and the metric conventions of those
papers were not re-derived.

- GOPT: fluency 0.753, prosodic 0.760
- HMamba: fluency 0.848, prosodic 0.843

Accuracy figures, and the numbers of Kim et al. 2022, are to be confirmed
against the primary sources at writing time.
