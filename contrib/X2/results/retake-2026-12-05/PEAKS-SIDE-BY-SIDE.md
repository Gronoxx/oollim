# Every peak of the retake beside its counterpart

Generated from the records, so no figure here was typed. The pairing is by
option **and** replicate, never by option alone: an aggregate grouped by
option and duration pools the no-E1 arm with the with-E1 arms, and that
mistake was made once in this work, on a 1.4 GiB difference that turned
out to be two different arms.

Peak in GiB, rate in seconds of wall clock per minute of audio. A delta is
the retake minus configuration 2, so a negative peak delta is a lower
reading on this host. Prediction 5 allows 0.1 GiB of higher peak and
prediction 6 allows 10 per cent of rate either way.

## A0, primary

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.148 | 5.146 | +0.002 | 159.00 | 140.58 | +13.1 **over** |
| 30 | 5.188 | 5.176 | +0.012 | 99.77 | 104.13 | -4.2 |
| 45 | 5.239 | 5.229 | +0.010 | 83.81 | 97.17 | -13.8 **over** |
| 60 | 5.285 | 5.272 | +0.013 | 83.55 | 95.27 | -12.3 **over** |
| 90 | 6.111 | 6.081 | +0.030 | 84.21 | 99.31 | -15.2 **over** |
| 120 | 8.228 | 8.257 | -0.029 | 89.80 | 102.19 | -12.1 **over** |

## A0, b

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.159 | 5.156 | +0.004 | 131.51 | 138.54 | -5.1 |
| 30 | 5.175 | 5.170 | +0.004 | 91.29 | 103.58 | -11.9 **over** |
| 45 | 5.253 | 5.240 | +0.013 | 80.46 | 94.84 | -15.2 **over** |
| 60 | 5.300 | 5.303 | -0.004 | 80.01 | 92.25 | -13.3 **over** |
| 90 | 6.098 | 6.117 | -0.019 | 83.02 | 95.31 | -12.9 **over** |
| 120 | 8.240 | 8.225 | +0.015 | 84.43 | 100.36 | -15.9 **over** |

## A0, without E1

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.147 | 5.145 | +0.002 | 131.54 | 135.43 | -2.9 |
| 30 | 5.167 | 5.170 | -0.003 | 91.38 | 98.59 | -7.3 |
| 45 | 6.647 | 6.648 | -0.001 | 90.84 | 89.79 | +1.2 |
| 60 | 9.351 | 9.354 | -0.003 | 90.76 | 88.05 | +3.1 |

## A0, no ceiling

Retake cgroup `max`, swap `max`. Counterpart cgroup `max`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.144 | 5.151 | -0.007 | 129.48 | 139.29 | -7.0 |
| 30 | 5.163 | 5.160 | +0.003 | 90.60 | 103.06 | -12.1 **over** |
| 45 | 5.240 | 5.235 | +0.005 | 79.87 | 93.74 | -14.8 **over** |
| 60 | 5.315 | 5.292 | +0.022 | 76.37 | 92.22 | -17.2 **over** |
| 90 | 6.086 | 6.086 | +0.000 | 77.01 | 95.49 | -19.4 **over** |
| 120 | 7.708 | 8.241 | -0.533 | 103.83 | 99.76 | +4.1 |

## A1, primary

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.151 | 5.147 | +0.004 | 128.65 | 137.84 | -6.7 |
| 30 | 5.175 | 5.164 | +0.011 | 87.63 | 97.36 | -10.0 |
| 45 | 5.280 | 5.250 | +0.030 | 74.77 | 86.33 | -13.4 **over** |
| 60 | 5.304 | 5.287 | +0.017 | 69.89 | 81.73 | -14.5 **over** |
| 90 | 5.345 | 5.367 | -0.021 | 68.81 | 79.10 | -13.0 **over** |
| 120 | 5.805 | 5.850 | -0.045 | 69.66 | 78.77 | -11.6 **over** |

## A1, b

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 5.146 | 5.146 | +0.000 | 130.09 | 134.76 | -3.5 |
| 30 | 5.204 | 5.169 | +0.035 | 87.54 | 95.71 | -8.5 |
| 45 | 5.252 | 5.285 | -0.033 | 75.21 | 84.29 | -10.8 **over** |
| 60 | 5.287 | 5.308 | -0.021 | 69.90 | 80.01 | -12.6 **over** |
| 90 | 5.303 | 5.412 | -0.109 | 68.03 | 77.23 | -11.9 **over** |
| 120 | 6.001 | 6.042 | -0.041 | 67.71 | 75.44 | -10.2 **over** |

## A3, primary

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 6.172 | 6.073 | +0.099 | 158.78 | 168.11 | -5.5 |
| 30 | 6.200 | 6.174 | +0.027 | 100.41 | 109.79 | -8.5 |
| 45 | 6.279 | 6.270 | +0.009 | 84.91 | 94.17 | -9.8 |
| 60 | 6.293 | 6.310 | -0.017 | 81.08 | 89.52 | -9.4 |
| 90 | 7.247 | 6.964 | +0.284 **over** | 78.89 | 89.26 | -11.6 **over** |
| 120 | 8.996 | 9.010 | -0.013 | 85.28 | 91.58 | -6.9 |

## A3, b

Retake cgroup `11811160064`, swap `0`. Counterpart cgroup `11811160064`, swap `not recorded`.

| s | peak new | peak old | delta | rate new | rate old | delta % |
|---|---|---|---|---|---|---|
| 15 | 6.149 | 6.110 | +0.039 | 161.92 | 161.25 | +0.4 |
| 30 | 6.180 | 6.163 | +0.017 | 99.89 | 106.80 | -6.5 |
| 45 | 6.200 | 6.277 | -0.077 | 84.15 | 90.57 | -7.1 |
| 60 | 6.213 | 6.411 | -0.198 | 77.81 | 85.01 | -8.5 |
| 90 | 7.117 | 7.061 | +0.055 | 79.31 | 83.44 | -5.0 |
| 120 | 9.160 | 9.014 | +0.146 **over** | 82.40 | 88.78 | -7.2 |

## The two arms that are not in the protocol

Neither has a configuration 2 counterpart, and the verdict program reports
both as unpaired rather than comparing them to something they do not match.

`cost-A0-no-ceiling-swap-denied.json`, cgroup `max`, swap `0`.

| s | peak | rate |
|---|---|---|
| 15 | 5.149 | 131.27 |
| 30 | 5.169 | 91.09 |
| 45 | 5.231 | 80.00 |
| 60 | 5.285 | 76.19 |
| 90 | 6.064 | 79.34 |
| 120 | 8.209 | 87.20 |

`cost-A0-no-ceiling-swap-denied-30s-redo.json`, cgroup `max`, swap `0`.

| s | peak | rate |
|---|---|---|
| 30 | 5.364 | 90.29 |

