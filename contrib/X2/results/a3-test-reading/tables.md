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
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7162 [0.6548, 0.7615] | 0.7026 [0.6406, 0.7512] | 0.788 [0.727, 0.855] | 0.7162 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7828 [0.7167, 0.8332] | 0.7777 [0.7257, 0.8184] | 0.636 [0.584, 0.701] | 0.7829 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7825 [0.7272, 0.8287] | 0.7751 [0.7171, 0.8184] | 0.647 [0.594, 0.711] | 0.7825 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7162 [0.6548, 0.7615] | 0.7026 [0.6406, 0.7512] | 0.788 [0.727, 0.855] | 0.7162 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7827 [0.7108, 0.8369] | 0.7901 [0.7429, 0.8269] | 0.657 [0.606, 0.721] | 0.7827 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7809 [0.7150, 0.8326] | 0.7850 [0.7323, 0.8245] | 0.673 [0.621, 0.738] | 0.7809 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7216 [0.6587, 0.7660] | 0.7032 [0.6410, 0.7523] | 0.782 [0.722, 0.848] | 0.7216 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7873 [0.7172, 0.8401] | 0.7921 [0.7442, 0.8294] | 0.632 [0.581, 0.695] | 0.7873 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7853 [0.7229, 0.8348] | 0.7861 [0.7329, 0.8264] | 0.650 [0.597, 0.714] | 0.7853 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7216 [0.6587, 0.7660] | 0.7032 [0.6410, 0.7523] | 0.782 [0.722, 0.848] | 0.7216 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7882 [0.7208, 0.8395] | 0.7892 [0.7402, 0.8276] | 0.623 [0.572, 0.687] | 0.7882 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7868 [0.7286, 0.8335] | 0.7838 [0.7285, 0.8253] | 0.640 [0.587, 0.703] | 0.7868 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7216 [0.6587, 0.7660] | 0.7032 [0.6410, 0.7523] | 0.782 [0.722, 0.848] | 0.7216 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7884 [0.7198, 0.8403] | 0.7911 [0.7429, 0.8289] | 0.624 [0.573, 0.688] | 0.7884 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7867 [0.7270, 0.8342] | 0.7852 [0.7310, 0.8260] | 0.642 [0.589, 0.706] | 0.7867 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7175 [0.6561, 0.7629] | 0.7029 [0.6410, 0.7519] | 0.787 [0.727, 0.855] | 0.7175 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7834 [0.7175, 0.8332] | 0.7779 [0.7257, 0.8183] | 0.636 [0.585, 0.699] | 0.7835 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7833 [0.7277, 0.8289] | 0.7758 [0.7173, 0.8188] | 0.645 [0.593, 0.709] | 0.7833 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7175 [0.6561, 0.7629] | 0.7029 [0.6410, 0.7519] | 0.787 [0.727, 0.855] | 0.7175 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7837 [0.7126, 0.8373] | 0.7904 [0.7435, 0.8273] | 0.656 [0.606, 0.718] | 0.7837 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7828 [0.7175, 0.8334] | 0.7860 [0.7329, 0.8254] | 0.670 [0.620, 0.733] | 0.7828 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7227 [0.6601, 0.7674] | 0.7034 [0.6406, 0.7526] | 0.781 [0.722, 0.848] | 0.7227 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7882 [0.7191, 0.8402] | 0.7924 [0.7452, 0.8298] | 0.631 [0.581, 0.692] | 0.7882 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7868 [0.7252, 0.8352] | 0.7870 [0.7334, 0.8271] | 0.647 [0.596, 0.710] | 0.7868 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7227 [0.6601, 0.7674] | 0.7034 [0.6406, 0.7526] | 0.781 [0.722, 0.848] | 0.7227 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7889 [0.7213, 0.8397] | 0.7894 [0.7403, 0.8275] | 0.623 [0.573, 0.685] | 0.7889 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7880 [0.7297, 0.8339] | 0.7845 [0.7288, 0.8260] | 0.638 [0.586, 0.699] | 0.7880 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7227 [0.6601, 0.7674] | 0.7034 [0.6406, 0.7526] | 0.781 [0.722, 0.848] | 0.7227 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7892 [0.7211, 0.8406] | 0.7913 [0.7433, 0.8291] | 0.624 [0.574, 0.686] | 0.7892 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7880 [0.7282, 0.8351] | 0.7860 [0.7310, 0.8270] | 0.640 [0.589, 0.701] | 0.7880 | no |

## S2. The same blocks and penalties refitted on all 2,500 train rows

### T-all

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7164 [0.6527, 0.7642] | 0.7026 [0.6406, 0.7521] | 0.786 [0.726, 0.853] | 0.7164 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7898 [0.7113, 0.8466] | 0.7896 [0.7407, 0.8292] | 0.611 [0.561, 0.675] | 0.7899 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7852 [0.7184, 0.8351] | 0.7808 [0.7264, 0.8232] | 0.631 [0.580, 0.697] | 0.7853 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7164 [0.6527, 0.7642] | 0.7026 [0.6406, 0.7521] | 0.786 [0.726, 0.853] | 0.7164 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7872 [0.7130, 0.8426] | 0.7937 [0.7475, 0.8308] | 0.619 [0.568, 0.684] | 0.7872 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7844 [0.7155, 0.8362] | 0.7896 [0.7374, 0.8290] | 0.631 [0.577, 0.699] | 0.7844 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7231 [0.6603, 0.7698] | 0.7054 [0.6429, 0.7541] | 0.781 [0.723, 0.846] | 0.7231 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7925 [0.7166, 0.8481] | 0.7987 [0.7522, 0.8357] | 0.608 [0.559, 0.672] | 0.7925 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7884 [0.7208, 0.8393] | 0.7919 [0.7401, 0.8318] | 0.623 [0.571, 0.691] | 0.7884 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7231 [0.6603, 0.7698] | 0.7054 [0.6429, 0.7541] | 0.781 [0.723, 0.846] | 0.7231 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7941 [0.7170, 0.8504] | 0.7983 [0.7506, 0.8358] | 0.605 [0.555, 0.668] | 0.7941 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7893 [0.7225, 0.8398] | 0.7901 [0.7376, 0.8302] | 0.622 [0.571, 0.688] | 0.7893 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7231 [0.6603, 0.7698] | 0.7054 [0.6429, 0.7541] | 0.781 [0.723, 0.846] | 0.7231 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7940 [0.7176, 0.8497] | 0.7991 [0.7523, 0.8364] | 0.605 [0.555, 0.668] | 0.7940 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7894 [0.7224, 0.8399] | 0.7914 [0.7390, 0.8313] | 0.622 [0.570, 0.689] | 0.7894 | no |

### T-cov

| rule | construct | blocks | penalty | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | Pearson clipped | exposed |
|---|---|---|---|---|---|---|---|---|
| spearman | accuracy | xeus+phoneticxeus+ipa | 10 | 0.7181 [0.6540, 0.7657] | 0.7031 [0.6407, 0.7525] | 0.785 [0.725, 0.851] | 0.7181 | yes |
| spearman | fluency | xeus+xlsr | 1 | 0.7908 [0.7138, 0.8468] | 0.7898 [0.7406, 0.8292] | 0.611 [0.562, 0.672] | 0.7908 | no |
| spearman | prosody | xeus+xlsr | 1 | 0.7865 [0.7197, 0.8358] | 0.7816 [0.7271, 0.8240] | 0.629 [0.579, 0.692] | 0.7865 | no |
| damae | accuracy | xeus+phoneticxeus+ipa | 10.0 | 0.7181 [0.6540, 0.7657] | 0.7031 [0.6407, 0.7525] | 0.785 [0.725, 0.851] | 0.7181 | yes |
| damae | fluency | xeus+xlsr | 10.0 | 0.7882 [0.7145, 0.8425] | 0.7940 [0.7473, 0.8310] | 0.618 [0.569, 0.681] | 0.7882 | no |
| damae | prosody | xeus+xlsr | 10.0 | 0.7863 [0.7182, 0.8374] | 0.7906 [0.7387, 0.8294] | 0.629 [0.575, 0.694] | 0.7863 | no |
| historical_grid_damae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7249 [0.6621, 0.7708] | 0.7058 [0.6436, 0.7550] | 0.780 [0.722, 0.843] | 0.7249 | yes |
| historical_grid_damae | fluency | xeus+xlsr | 5.0 | 0.7935 [0.7186, 0.8482] | 0.7989 [0.7525, 0.8357] | 0.608 [0.559, 0.670] | 0.7935 | no |
| historical_grid_damae | prosody | xeus+xlsr | 5.0 | 0.7901 [0.7231, 0.8400] | 0.7928 [0.7410, 0.8326] | 0.621 [0.569, 0.685] | 0.7901 | no |
| banded_3ratio_spearman | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7249 [0.6621, 0.7708] | 0.7058 [0.6436, 0.7550] | 0.780 [0.722, 0.843] | 0.7249 | yes |
| banded_3ratio_spearman | fluency | xeus+xlsr | 2.3713737056616555 | 0.7951 [0.7193, 0.8504] | 0.7985 [0.7515, 0.8366] | 0.604 [0.556, 0.664] | 0.7951 | no |
| banded_3ratio_spearman | prosody | xeus+xlsr | 2.3713737056616555 | 0.7908 [0.7244, 0.8406] | 0.7909 [0.7384, 0.8314] | 0.620 [0.570, 0.684] | 0.7908 | no |
| banded_3ratio_accuracy_mae | accuracy | xeus+phoneticxeus+ipa | 5.0 | 0.7249 [0.6621, 0.7708] | 0.7058 [0.6436, 0.7550] | 0.780 [0.722, 0.843] | 0.7249 | yes |
| banded_3ratio_accuracy_mae | fluency | xeus+xlsr | 3.1622776601683795 | 0.7950 [0.7195, 0.8501] | 0.7993 [0.7530, 0.8368] | 0.604 [0.555, 0.666] | 0.7950 | no |
| banded_3ratio_accuracy_mae | prosody | xeus+xlsr | 3.1622776601683795 | 0.7909 [0.7246, 0.8410] | 0.7922 [0.7399, 0.8321] | 0.620 [0.569, 0.684] | 0.7909 | no |

## S3. One ridge per block combination, penalty chosen on the 500 development rows

Descriptive by construction. The penalty is the only quantity selected,
and it is selected on the development split, never on the test partition.

### T-all

**accuracy**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+phoneticxeus+ipa | 10.0 | 0.8156 | 0.7175 [0.6558, 0.7628] | 0.7040 [0.6423, 0.7530] | 0.784 [0.722, 0.851] | yes |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8150 | 0.7297 [0.6704, 0.7723] | 0.7104 [0.6479, 0.7602] | 0.773 [0.714, 0.837] | yes |
| xeus+xlsr+ipa | 10.0 | 0.8079 | 0.7227 [0.6642, 0.7667] | 0.7051 [0.6402, 0.7563] | 0.785 [0.727, 0.847] | yes |
| xeus+ipa | 10.0 | 0.8079 | 0.7101 [0.6493, 0.7559] | 0.6987 [0.6345, 0.7496] | 0.795 [0.735, 0.862] | yes |
| xeus | 10.0 | 0.8010 | 0.6826 [0.6161, 0.7357] | 0.6831 [0.6195, 0.7323] | 0.809 [0.742, 0.884] | no |
| xeus+xlsr | 10.0 | 0.8004 | 0.7018 [0.6383, 0.7494] | 0.6951 [0.6301, 0.7450] | 0.794 [0.732, 0.863] | no |
| xeus+phoneticxeus | 10.0 | 0.7987 | 0.6807 [0.6117, 0.7345] | 0.6820 [0.6200, 0.7317] | 0.810 [0.742, 0.886] | yes |
| xlsr+phoneticxeus+ipa | 10.0 | 0.7979 | 0.7119 [0.6504, 0.7556] | 0.6889 [0.6225, 0.7423] | 0.799 [0.739, 0.865] | yes |
| phoneticxeus+ipa | 1.0 | 0.7975 | 0.6963 [0.6310, 0.7455] | 0.6741 [0.6104, 0.7262] | 0.813 [0.753, 0.883] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.7971 | 0.6977 [0.6326, 0.7467] | 0.6920 [0.6266, 0.7420] | 0.798 [0.735, 0.870] | yes |
| xlsr+ipa | 1.0 | 0.7757 | 0.7099 [0.6474, 0.7563] | 0.6730 [0.5995, 0.7311] | 0.807 [0.753, 0.864] | yes |
| phoneticxeus | 1.0 | 0.7741 | 0.6470 [0.5709, 0.7077] | 0.6392 [0.5723, 0.6951] | 0.856 [0.785, 0.938] | yes |
| xlsr+phoneticxeus | 10.0 | 0.7738 | 0.6701 [0.6002, 0.7231] | 0.6594 [0.5887, 0.7146] | 0.832 [0.767, 0.909] | yes |
| xlsr | 1.0 | 0.7640 | 0.6799 [0.6119, 0.7313] | 0.6481 [0.5707, 0.7086] | 0.828 [0.768, 0.895] | no |
| ipa | 1.0 | 0.6866 | 0.5770 [0.5025, 0.6400] | 0.5555 [0.4702, 0.6280] | 0.927 [0.854, 1.007] | yes |

**fluency**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+xlsr | 1.0 | 0.8837 | 0.7843 [0.7114, 0.8391] | 0.7874 [0.7375, 0.8260] | 0.623 [0.573, 0.687] | no |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8826 | 0.8017 [0.7416, 0.8489] | 0.8053 [0.7604, 0.8408] | 0.606 [0.556, 0.670] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.8821 | 0.7857 [0.7102, 0.8423] | 0.7975 [0.7519, 0.8330] | 0.618 [0.564, 0.688] | yes |
| xeus+xlsr+ipa | 1.0 | 0.8815 | 0.7939 [0.7311, 0.8425] | 0.7920 [0.7425, 0.8310] | 0.620 [0.573, 0.680] | yes |
| xeus+phoneticxeus | 10.0 | 0.8800 | 0.7746 [0.6894, 0.8366] | 0.7889 [0.7434, 0.8259] | 0.627 [0.569, 0.700] | yes |
| xeus+phoneticxeus+ipa | 10.0 | 0.8797 | 0.7925 [0.7233, 0.8445] | 0.7983 [0.7530, 0.8348] | 0.613 [0.559, 0.679] | yes |
| xeus | 10.0 | 0.8779 | 0.7686 [0.6815, 0.8327] | 0.7826 [0.7350, 0.8213] | 0.637 [0.580, 0.708] | no |
| xlsr+phoneticxeus+ipa | 1.0 | 0.8773 | 0.7985 [0.7398, 0.8445] | 0.7923 [0.7460, 0.8304] | 0.619 [0.572, 0.681] | yes |
| xlsr+phoneticxeus | 1.0 | 0.8769 | 0.7834 [0.7112, 0.8380] | 0.7862 [0.7382, 0.8248] | 0.627 [0.575, 0.694] | yes |
| xeus+ipa | 1.0 | 0.8731 | 0.7873 [0.7190, 0.8390] | 0.7889 [0.7406, 0.8283] | 0.621 [0.572, 0.683] | yes |
| xlsr | 1.0 | 0.8709 | 0.7782 [0.7226, 0.8221] | 0.7685 [0.7171, 0.8114] | 0.651 [0.602, 0.709] | no |
| xlsr+ipa | 1.0 | 0.8675 | 0.7904 [0.7417, 0.8317] | 0.7804 [0.7296, 0.8219] | 0.636 [0.591, 0.691] | yes |
| phoneticxeus+ipa | 1.0 | 0.8668 | 0.7753 [0.6999, 0.8316] | 0.7747 [0.7265, 0.8148] | 0.637 [0.584, 0.704] | yes |
| phoneticxeus | 1.0 | 0.8651 | 0.7516 [0.6554, 0.8210] | 0.7619 [0.7118, 0.8043] | 0.651 [0.592, 0.726] | yes |
| ipa | 0.01 | 0.7100 | 0.6134 [0.5291, 0.6815] | 0.5856 [0.5010, 0.6595] | 0.843 [0.783, 0.910] | yes |

**prosody**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+xlsr | 1.0 | 0.8860 | 0.7846 [0.7252, 0.8324] | 0.7828 [0.7269, 0.8241] | 0.635 [0.585, 0.699] | no |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8840 | 0.7954 [0.7364, 0.8439] | 0.8003 [0.7496, 0.8378] | 0.619 [0.564, 0.688] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.8837 | 0.7840 [0.7158, 0.8373] | 0.7943 [0.7438, 0.8324] | 0.628 [0.570, 0.701] | yes |
| xeus+xlsr+ipa | 1.0 | 0.8834 | 0.7867 [0.7302, 0.8331] | 0.7842 [0.7287, 0.8246] | 0.632 [0.582, 0.692] | yes |
| xeus | 1.0 | 0.8812 | 0.7730 [0.7029, 0.8260] | 0.7763 [0.7206, 0.8177] | 0.646 [0.592, 0.714] | no |
| xeus+phoneticxeus+ipa | 10.0 | 0.8812 | 0.7827 [0.7126, 0.8371] | 0.7921 [0.7402, 0.8309] | 0.631 [0.573, 0.703] | yes |
| xeus+phoneticxeus | 10.0 | 0.8808 | 0.7694 [0.6889, 0.8297] | 0.7840 [0.7322, 0.8233] | 0.641 [0.580, 0.720] | yes |
| xeus+ipa | 1.0 | 0.8804 | 0.7775 [0.7123, 0.8290] | 0.7800 [0.7243, 0.8217] | 0.638 [0.586, 0.703] | yes |
| xlsr+phoneticxeus+ipa | 1.0 | 0.8689 | 0.7932 [0.7415, 0.8385] | 0.7883 [0.7343, 0.8278] | 0.627 [0.577, 0.691] | yes |
| xlsr+phoneticxeus | 1.0 | 0.8667 | 0.7827 [0.7225, 0.8327] | 0.7835 [0.7292, 0.8230] | 0.635 [0.582, 0.703] | yes |
| phoneticxeus+ipa | 1.0 | 0.8601 | 0.7652 [0.6876, 0.8243] | 0.7723 [0.7189, 0.8137] | 0.648 [0.590, 0.722] | yes |
| phoneticxeus | 1.0 | 0.8581 | 0.7477 [0.6553, 0.8159] | 0.7622 [0.7091, 0.8047] | 0.660 [0.597, 0.742] | yes |
| xlsr | 1.0 | 0.8574 | 0.7741 [0.7229, 0.8167] | 0.7601 [0.7014, 0.8038] | 0.667 [0.617, 0.729] | no |
| xlsr+ipa | 1.0 | 0.8559 | 0.7818 [0.7326, 0.8252] | 0.7737 [0.7155, 0.8158] | 0.645 [0.596, 0.703] | yes |
| ipa | 1.0 | 0.7035 | 0.6105 [0.5205, 0.6823] | 0.6066 [0.5217, 0.6738] | 0.833 [0.762, 0.906] | yes |

### T-cov

**accuracy**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+phoneticxeus+ipa | 10.0 | 0.8156 | 0.7186 [0.6569, 0.7638] | 0.7042 [0.6428, 0.7534] | 0.783 [0.722, 0.851] | yes |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8150 | 0.7306 [0.6718, 0.7737] | 0.7106 [0.6471, 0.7605] | 0.772 [0.714, 0.837] | yes |
| xeus+xlsr+ipa | 10.0 | 0.8079 | 0.7237 [0.6650, 0.7677] | 0.7052 [0.6399, 0.7564] | 0.784 [0.726, 0.846] | yes |
| xeus+ipa | 10.0 | 0.8079 | 0.7113 [0.6508, 0.7570] | 0.6990 [0.6341, 0.7498] | 0.794 [0.734, 0.860] | yes |
| xeus | 10.0 | 0.8010 | 0.6832 [0.6158, 0.7361] | 0.6826 [0.6191, 0.7322] | 0.810 [0.743, 0.884] | no |
| xeus+xlsr | 10.0 | 0.8004 | 0.7022 [0.6385, 0.7500] | 0.6946 [0.6292, 0.7449] | 0.795 [0.734, 0.865] | no |
| xeus+phoneticxeus | 10.0 | 0.7987 | 0.6813 [0.6119, 0.7350] | 0.6816 [0.6194, 0.7318] | 0.811 [0.743, 0.887] | yes |
| xlsr+phoneticxeus+ipa | 10.0 | 0.7979 | 0.7131 [0.6514, 0.7574] | 0.6893 [0.6230, 0.7427] | 0.798 [0.739, 0.864] | yes |
| phoneticxeus+ipa | 1.0 | 0.7975 | 0.6986 [0.6336, 0.7471] | 0.6750 [0.6097, 0.7277] | 0.812 [0.752, 0.881] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.7971 | 0.6982 [0.6326, 0.7467] | 0.6915 [0.6257, 0.7418] | 0.799 [0.736, 0.871] | yes |
| xlsr+ipa | 1.0 | 0.7757 | 0.7105 [0.6483, 0.7570] | 0.6728 [0.5989, 0.7311] | 0.807 [0.753, 0.865] | yes |
| phoneticxeus | 1.0 | 0.7741 | 0.6482 [0.5718, 0.7084] | 0.6394 [0.5723, 0.6953] | 0.857 [0.786, 0.939] | yes |
| xlsr+phoneticxeus | 10.0 | 0.7738 | 0.6709 [0.6009, 0.7234] | 0.6594 [0.5880, 0.7145] | 0.832 [0.768, 0.909] | yes |
| xlsr | 1.0 | 0.7640 | 0.6799 [0.6117, 0.7312] | 0.6476 [0.5695, 0.7076] | 0.829 [0.769, 0.896] | no |
| ipa | 1.0 | 0.6866 | 0.5790 [0.5041, 0.6419] | 0.5562 [0.4715, 0.6292] | 0.926 [0.852, 1.007] | yes |

**fluency**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+xlsr | 1.0 | 0.8837 | 0.7851 [0.7122, 0.8391] | 0.7875 [0.7373, 0.8263] | 0.622 [0.574, 0.684] | no |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8826 | 0.8031 [0.7438, 0.8495] | 0.8061 [0.7612, 0.8417] | 0.605 [0.556, 0.666] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.8821 | 0.7867 [0.7115, 0.8425] | 0.7977 [0.7522, 0.8332] | 0.617 [0.564, 0.686] | yes |
| xeus+xlsr+ipa | 1.0 | 0.8815 | 0.7951 [0.7328, 0.8431] | 0.7926 [0.7436, 0.8318] | 0.619 [0.573, 0.677] | yes |
| xeus+phoneticxeus | 10.0 | 0.8800 | 0.7756 [0.6909, 0.8367] | 0.7890 [0.7436, 0.8262] | 0.626 [0.570, 0.698] | yes |
| xeus+phoneticxeus+ipa | 10.0 | 0.8797 | 0.7940 [0.7267, 0.8448] | 0.7990 [0.7535, 0.8353] | 0.612 [0.559, 0.675] | yes |
| xeus | 10.0 | 0.8779 | 0.7696 [0.6825, 0.8328] | 0.7826 [0.7345, 0.8210] | 0.637 [0.580, 0.705] | no |
| xlsr+phoneticxeus+ipa | 1.0 | 0.8773 | 0.8005 [0.7440, 0.8453] | 0.7936 [0.7469, 0.8315] | 0.618 [0.571, 0.677] | yes |
| xlsr+phoneticxeus | 1.0 | 0.8769 | 0.7847 [0.7135, 0.8384] | 0.7867 [0.7390, 0.8255] | 0.626 [0.575, 0.690] | yes |
| xeus+ipa | 1.0 | 0.8731 | 0.7886 [0.7216, 0.8393] | 0.7894 [0.7416, 0.8292] | 0.621 [0.573, 0.681] | yes |
| xlsr | 1.0 | 0.8709 | 0.7789 [0.7228, 0.8227] | 0.7691 [0.7175, 0.8123] | 0.650 [0.603, 0.707] | no |
| xlsr+ipa | 1.0 | 0.8675 | 0.7916 [0.7434, 0.8323] | 0.7814 [0.7309, 0.8219] | 0.635 [0.591, 0.689] | yes |
| phoneticxeus+ipa | 1.0 | 0.8668 | 0.7784 [0.7069, 0.8324] | 0.7768 [0.7290, 0.8164] | 0.635 [0.584, 0.698] | yes |
| phoneticxeus | 1.0 | 0.8651 | 0.7536 [0.6594, 0.8212] | 0.7627 [0.7128, 0.8048] | 0.650 [0.593, 0.722] | yes |
| ipa | 0.01 | 0.7100 | 0.6157 [0.5302, 0.6842] | 0.5871 [0.5013, 0.6605] | 0.842 [0.782, 0.908] | yes |

**prosody**

| blocks | penalty | development Spearman | Pearson [95% CI] | Spearman [95% CI] | MAE [95% CI] | exposed |
|---|---|---|---|---|---|---|
| xeus+xlsr | 1.0 | 0.8860 | 0.7855 [0.7259, 0.8325] | 0.7832 [0.7269, 0.8245] | 0.634 [0.584, 0.696] | no |
| xeus+xlsr+phoneticxeus+ipa | 10.0 | 0.8840 | 0.7974 [0.7388, 0.8448] | 0.8017 [0.7508, 0.8389] | 0.617 [0.563, 0.683] | yes |
| xeus+xlsr+phoneticxeus | 10.0 | 0.8837 | 0.7855 [0.7184, 0.8380] | 0.7951 [0.7442, 0.8328] | 0.627 [0.569, 0.697] | yes |
| xeus+xlsr+ipa | 1.0 | 0.8834 | 0.7879 [0.7311, 0.8336] | 0.7851 [0.7293, 0.8258] | 0.630 [0.582, 0.689] | yes |
| xeus | 1.0 | 0.8812 | 0.7740 [0.7037, 0.8263] | 0.7765 [0.7207, 0.8183] | 0.644 [0.592, 0.710] | no |
| xeus+phoneticxeus+ipa | 10.0 | 0.8812 | 0.7848 [0.7158, 0.8378] | 0.7933 [0.7410, 0.8317] | 0.629 [0.572, 0.700] | yes |
| xeus+phoneticxeus | 10.0 | 0.8808 | 0.7710 [0.6908, 0.8305] | 0.7845 [0.7328, 0.8240] | 0.640 [0.579, 0.715] | yes |
| xeus+ipa | 1.0 | 0.8804 | 0.7789 [0.7139, 0.8299] | 0.7809 [0.7250, 0.8224] | 0.637 [0.585, 0.698] | yes |
| xlsr+phoneticxeus+ipa | 1.0 | 0.8689 | 0.7954 [0.7452, 0.8389] | 0.7898 [0.7356, 0.8290] | 0.625 [0.576, 0.686] | yes |
| xlsr+phoneticxeus | 1.0 | 0.8667 | 0.7839 [0.7238, 0.8329] | 0.7841 [0.7300, 0.8240] | 0.634 [0.581, 0.698] | yes |
| phoneticxeus+ipa | 1.0 | 0.8601 | 0.7691 [0.6941, 0.8261] | 0.7751 [0.7213, 0.8162] | 0.645 [0.589, 0.715] | yes |
| phoneticxeus | 1.0 | 0.8581 | 0.7501 [0.6595, 0.8162] | 0.7633 [0.7095, 0.8060] | 0.658 [0.597, 0.736] | yes |
| xlsr | 1.0 | 0.8574 | 0.7751 [0.7237, 0.8170] | 0.7610 [0.7026, 0.8045] | 0.666 [0.616, 0.725] | no |
| xlsr+ipa | 1.0 | 0.8559 | 0.7833 [0.7337, 0.8265] | 0.7746 [0.7157, 0.8164] | 0.643 [0.595, 0.699] | yes |
| ipa | 1.0 | 0.7035 | 0.6136 [0.5228, 0.6856] | 0.6091 [0.5252, 0.6760] | 0.831 [0.760, 0.903] | yes |

## S4. The repository fusion network on the S1 block sets, five seeds

Two networks cover the five selection rules. The `scaler_mean`,
`scaler_scale` and `block_gain` of the released heads are bitwise
identical across the five rules for a given block set, so the
standardized design matrix the network reads depends on the block set
alone, and the five rules differ only in the ridge penalty, which a
network never uses. **The five rule rows of one block set therefore share
a single network and are not five independent results.** Each row below is
one block set, not one rule. `evaluate.py` asserts the identity and
raises if a future release breaks it.

Mean and standard deviation across the five seeds, as the protocol
fixes. The epoch of every network is chosen by the accuracy mean
absolute error on the development split, which is what the protocol and
speech/scripts/train_unified.py fix, including for the network whose
released constructs are fluency and prosody. The column "in S1
pairing" marks the one construct per block set whose released head
uses that block set. The other two rows of a network are reported but
are not part of the exposure pairing.

### T-all

| blocks | construct | Pearson mean ± sd | Spearman mean ± sd | MAE mean ± sd | best epochs | exposed | in S1 pairing |
|---|---|---|---|---|---|---|---|
| xeus+phoneticxeus+ipa | accuracy | 0.6979 ± 0.0071 | 0.6672 ± 0.0056 | 0.816 ± 0.012 | 19, 13, 7, 18, 17 | yes | yes |
| xeus+phoneticxeus+ipa | fluency | 0.7663 ± 0.0170 | 0.7568 ± 0.0131 | 0.658 ± 0.013 | 19, 13, 7, 18, 17 | yes | no |
| xeus+phoneticxeus+ipa | prosody | 0.7683 ± 0.0099 | 0.7592 ± 0.0099 | 0.667 ± 0.014 | 19, 13, 7, 18, 17 | yes | no |
| xeus+xlsr | accuracy | 0.6872 ± 0.0031 | 0.6667 ± 0.0047 | 0.822 ± 0.010 | 13, 19, 13, 16, 12 | no | no |
| xeus+xlsr | fluency | 0.7674 ± 0.0026 | 0.7730 ± 0.0040 | 0.650 ± 0.006 | 13, 19, 13, 16, 12 | no | yes |
| xeus+xlsr | prosody | 0.7683 ± 0.0077 | 0.7696 ± 0.0097 | 0.658 ± 0.011 | 13, 19, 13, 16, 12 | no | yes |

### T-cov

| blocks | construct | Pearson mean ± sd | Spearman mean ± sd | MAE mean ± sd | best epochs | exposed | in S1 pairing |
|---|---|---|---|---|---|---|---|
| xeus+phoneticxeus+ipa | accuracy | 0.6994 ± 0.0074 | 0.6676 ± 0.0059 | 0.814 ± 0.012 | 19, 13, 7, 18, 17 | yes | yes |
| xeus+phoneticxeus+ipa | fluency | 0.7675 ± 0.0170 | 0.7572 ± 0.0132 | 0.657 ± 0.014 | 19, 13, 7, 18, 17 | yes | no |
| xeus+phoneticxeus+ipa | prosody | 0.7700 ± 0.0100 | 0.7603 ± 0.0101 | 0.666 ± 0.014 | 19, 13, 7, 18, 17 | yes | no |
| xeus+xlsr | accuracy | 0.6879 ± 0.0031 | 0.6660 ± 0.0047 | 0.823 ± 0.009 | 13, 19, 13, 16, 12 | no | no |
| xeus+xlsr | fluency | 0.7684 ± 0.0027 | 0.7732 ± 0.0042 | 0.650 ± 0.006 | 13, 19, 13, 16, 12 | no | yes |
| xeus+xlsr | prosody | 0.7698 ± 0.0079 | 0.7701 ± 0.0098 | 0.656 ± 0.011 | 13, 19, 13, 16, 12 | no | yes |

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
| accuracy | clean reference, X6 rule on dev | xeus | development-selected | 0.6826 [0.6161, 0.7357] | 0.809 [0.742, 0.884] | no |
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7162 [0.6548, 0.7615] | 0.788 [0.727, 0.855] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7164 [0.6527, 0.7642] | 0.786 [0.726, 0.853] | yes |
| accuracy | S3, exposed, same dev rule | xeus+phoneticxeus+ipa | development-selected | 0.7175 [0.6558, 0.7628] | 0.784 [0.722, 0.851] | yes |
| accuracy | S4, exposed, S1 block set, 5 seeds | xeus+phoneticxeus+ipa | mean over seeds | 0.6979 ± 0.0071 | 0.816 ± 0.012 | yes |
| accuracy | descriptive, best clean by test Pearson | xeus+xlsr | S3 development-selected | 0.7018 [0.6383, 0.7494] | 0.794 [0.732, 0.863] | no |
| accuracy | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.7297 [0.6704, 0.7723] | 0.773 [0.714, 0.837] | yes |
| fluency | clean reference, X6 rule on dev | xeus+xlsr | development-selected | 0.7843 [0.7114, 0.8391] | 0.623 [0.573, 0.687] | no |
| fluency | S3, exposed, same dev rule | xeus+xlsr+phoneticxeus+ipa | development-selected | 0.8017 [0.7416, 0.8489] | 0.606 [0.556, 0.670] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7941 [0.7170, 0.8504] | 0.605 [0.555, 0.668] | no |
| fluency | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.8017 [0.7416, 0.8489] | 0.606 [0.556, 0.670] | yes |
| prosody | clean reference, X6 rule on dev | xeus+xlsr | development-selected | 0.7846 [0.7252, 0.8324] | 0.635 [0.585, 0.699] | no |
| prosody | S3, exposed, same dev rule | xeus+xlsr+phoneticxeus+ipa | development-selected | 0.7954 [0.7364, 0.8439] | 0.619 [0.564, 0.688] | yes |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_accuracy_mae | 0.7894 [0.7224, 0.8399] | 0.622 [0.570, 0.689] | no |
| prosody | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.7954 [0.7364, 0.8439] | 0.619 [0.564, 0.688] | yes |

### T-cov

| construct | role | blocks | rule | Pearson [95% CI] or mean ± sd | MAE [95% CI] or mean ± sd | exposed |
|---|---|---|---|---|---|---|
| accuracy | clean reference, X6 rule on dev | xeus | development-selected | 0.6832 [0.6158, 0.7361] | 0.810 [0.743, 0.884] | no |
| accuracy | S1, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7175 [0.6561, 0.7629] | 0.787 [0.727, 0.855] | yes |
| accuracy | S2, exposed, spearman rule as released | xeus+phoneticxeus+ipa | spearman | 0.7181 [0.6540, 0.7657] | 0.785 [0.725, 0.851] | yes |
| accuracy | S3, exposed, same dev rule | xeus+phoneticxeus+ipa | development-selected | 0.7186 [0.6569, 0.7638] | 0.783 [0.722, 0.851] | yes |
| accuracy | S4, exposed, S1 block set, 5 seeds | xeus+phoneticxeus+ipa | mean over seeds | 0.6994 ± 0.0074 | 0.814 ± 0.012 | yes |
| accuracy | descriptive, best clean by test Pearson | xeus+xlsr | S3 development-selected | 0.7022 [0.6385, 0.7500] | 0.795 [0.734, 0.865] | no |
| accuracy | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.7306 [0.6718, 0.7737] | 0.772 [0.714, 0.837] | yes |
| fluency | clean reference, X6 rule on dev | xeus+xlsr | development-selected | 0.7851 [0.7122, 0.8391] | 0.622 [0.574, 0.684] | no |
| fluency | S3, exposed, same dev rule | xeus+xlsr+phoneticxeus+ipa | development-selected | 0.8031 [0.7438, 0.8495] | 0.605 [0.556, 0.666] | yes |
| fluency | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_spearman | 0.7951 [0.7193, 0.8504] | 0.604 [0.556, 0.664] | no |
| fluency | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.8031 [0.7438, 0.8495] | 0.605 [0.556, 0.666] | yes |
| prosody | clean reference, X6 rule on dev | xeus+xlsr | development-selected | 0.7855 [0.7259, 0.8325] | 0.634 [0.584, 0.696] | no |
| prosody | S3, exposed, same dev rule | xeus+xlsr+phoneticxeus+ipa | development-selected | 0.7974 [0.7388, 0.8448] | 0.617 [0.563, 0.683] | yes |
| prosody | descriptive, best clean by test Pearson | xeus+xlsr | S2 banded_3ratio_accuracy_mae | 0.7909 [0.7246, 0.8410] | 0.620 [0.569, 0.684] | no |
| prosody | descriptive, best exposed by test Pearson | xeus+xlsr+phoneticxeus+ipa | S3 development-selected | 0.7974 [0.7388, 0.8448] | 0.617 [0.563, 0.683] | yes |

## Published reference points

Recorded in PROTOCOL.md before this module produced a number, so they
could not inform any choice here. They are not comparisons computed by
this module: the splits, the targets and the metric conventions of those
papers were not re-derived.

- GOPT: fluency 0.753, prosodic 0.760
- HMamba: fluency 0.848, prosodic 0.843

Accuracy figures, and the numbers of Kim et al. 2022, are to be confirmed
against the primary sources at writing time.
