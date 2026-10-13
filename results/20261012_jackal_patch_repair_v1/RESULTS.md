# Jackal patch/window repair: real-data exploratory evaluation

All fits use measured real data, GPU, fixed paired samples and splits. Results do not certify 10 cm registration, independent-site generalization, or field readiness.
Three seeds averaged. Negative paired RMSE differences favour the first predictor. CIs with fewer than five spatial groups are descriptive only.
Training: ResNet18 60 epochs; frozen heads 600 epochs. Checkpoints chosen by validation only. Extension decision preserved before test-score inspection.
Scale changes also change the target interval: compare baseline-relative skill, not absolute error across scales.

| model | patch m | view | target | test | n | RMSE | constant | surface | gain vs constant |
|---|---:|---|---|---|---:|---:|---:|---:|---:|
| resnet18 | 0.5 | drone | Momega | spatial_test | 14 | 0.0408 | 0.0476 | 0.0459 | 14.2% |
| resnet18 | 0.5 | drone | Momega | external_test | 39 | 0.0967 | 0.1183 | 0.1183 | 18.3% |
| resnet18 | 0.5 | drone | Mz | spatial_test | 14 | 0.4359 | 0.5117 | 0.4442 | 14.8% |
| resnet18 | 0.5 | drone | Mz | external_test | 39 | 0.1872 | 0.1966 | 0.1966 | 4.8% |
| resnet18 | 0.5 | front_bev | Momega | spatial_test | 14 | 0.0367 | 0.0476 | 0.0459 | 22.8% |
| resnet18 | 0.5 | front_bev | Momega | external_test | 39 | 0.1139 | 0.1183 | 0.1183 | 3.7% |
| resnet18 | 0.5 | front_bev | Mz | spatial_test | 14 | 0.4427 | 0.5117 | 0.4442 | 13.5% |
| resnet18 | 0.5 | front_bev | Mz | external_test | 39 | 0.1879 | 0.1966 | 0.1966 | 4.4% |
| resnet18 | 0.5 | front_perspective | Momega | spatial_test | 14 | 0.0387 | 0.0476 | 0.0459 | 18.7% |
| resnet18 | 0.5 | front_perspective | Momega | external_test | 39 | 0.1171 | 0.1183 | 0.1183 | 1.0% |
| resnet18 | 0.5 | front_perspective | Mz | spatial_test | 14 | 0.4425 | 0.5117 | 0.4442 | 13.5% |
| resnet18 | 0.5 | front_perspective | Mz | external_test | 39 | 0.1906 | 0.1966 | 0.1966 | 3.0% |
| resnet18 | 1.0 | drone | Momega | spatial_test | 14 | 0.0306 | 0.0392 | 0.0367 | 21.9% |
| resnet18 | 1.0 | drone | Momega | external_test | 39 | 0.0937 | 0.1069 | 0.1069 | 12.4% |
| resnet18 | 1.0 | drone | Mz | spatial_test | 14 | 0.3929 | 0.4778 | 0.4101 | 17.8% |
| resnet18 | 1.0 | drone | Mz | external_test | 39 | 0.1662 | 0.1876 | 0.1876 | 11.4% |
| resnet18 | 1.0 | front_bev | Momega | spatial_test | 14 | 0.0279 | 0.0392 | 0.0367 | 28.7% |
| resnet18 | 1.0 | front_bev | Momega | external_test | 39 | 0.0994 | 0.1069 | 0.1069 | 7.0% |
| resnet18 | 1.0 | front_bev | Mz | spatial_test | 14 | 0.3904 | 0.4778 | 0.4101 | 18.3% |
| resnet18 | 1.0 | front_bev | Mz | external_test | 39 | 0.1753 | 0.1876 | 0.1876 | 6.6% |
| resnet18 | 1.0 | front_perspective | Momega | spatial_test | 14 | 0.0271 | 0.0392 | 0.0367 | 30.9% |
| resnet18 | 1.0 | front_perspective | Momega | external_test | 39 | 0.1017 | 0.1069 | 0.1069 | 4.8% |
| resnet18 | 1.0 | front_perspective | Mz | spatial_test | 14 | 0.3771 | 0.4778 | 0.4101 | 21.1% |
| resnet18 | 1.0 | front_perspective | Mz | external_test | 39 | 0.1790 | 0.1876 | 0.1876 | 4.6% |
| resnet18 | 1.5 | drone | Momega | spatial_test | 14 | 0.0285 | 0.0360 | 0.0326 | 21.0% |
| resnet18 | 1.5 | drone | Momega | external_test | 39 | 0.0882 | 0.1041 | 0.1041 | 15.3% |
| resnet18 | 1.5 | drone | Mz | spatial_test | 14 | 0.3647 | 0.4587 | 0.3826 | 20.5% |
| resnet18 | 1.5 | drone | Mz | external_test | 39 | 0.1631 | 0.1674 | 0.1674 | 2.6% |
| resnet18 | 1.5 | front_bev | Momega | spatial_test | 14 | 0.0250 | 0.0360 | 0.0326 | 30.6% |
| resnet18 | 1.5 | front_bev | Momega | external_test | 39 | 0.0933 | 0.1041 | 0.1041 | 10.3% |
| resnet18 | 1.5 | front_bev | Mz | spatial_test | 14 | 0.3497 | 0.4587 | 0.3826 | 23.8% |
| resnet18 | 1.5 | front_bev | Mz | external_test | 39 | 0.1719 | 0.1674 | 0.1674 | -2.7% |
| resnet18 | 1.5 | front_perspective | Momega | spatial_test | 14 | 0.0233 | 0.0360 | 0.0326 | 35.2% |
| resnet18 | 1.5 | front_perspective | Momega | external_test | 39 | 0.0960 | 0.1041 | 0.1041 | 7.8% |
| resnet18 | 1.5 | front_perspective | Mz | spatial_test | 14 | 0.3521 | 0.4587 | 0.3826 | 23.2% |
| resnet18 | 1.5 | front_perspective | Mz | external_test | 39 | 0.1716 | 0.1674 | 0.1674 | -2.5% |
| dinov2 | 0.5 | drone | Momega | spatial_test | 14 | 0.0345 | 0.0476 | 0.0459 | 27.5% |
| dinov2 | 0.5 | drone | Momega | external_test | 39 | 0.0907 | 0.1183 | 0.1183 | 23.3% |
| dinov2 | 0.5 | drone | Mz | spatial_test | 14 | 0.4561 | 0.5117 | 0.4442 | 10.9% |
| dinov2 | 0.5 | drone | Mz | external_test | 39 | 0.2011 | 0.1966 | 0.1966 | -2.3% |
| dinov2 | 0.5 | front_bev | Momega | spatial_test | 14 | 0.0371 | 0.0476 | 0.0459 | 22.0% |
| dinov2 | 0.5 | front_bev | Momega | external_test | 39 | 0.1056 | 0.1183 | 0.1183 | 10.7% |
| dinov2 | 0.5 | front_bev | Mz | spatial_test | 14 | 0.3717 | 0.5117 | 0.4442 | 27.4% |
| dinov2 | 0.5 | front_bev | Mz | external_test | 39 | 0.3597 | 0.1966 | 0.1966 | -83.0% |
| dinov2 | 0.5 | front_perspective | Momega | spatial_test | 14 | 0.0429 | 0.0476 | 0.0459 | 9.7% |
| dinov2 | 0.5 | front_perspective | Momega | external_test | 39 | 0.1175 | 0.1183 | 0.1183 | 0.7% |
| dinov2 | 0.5 | front_perspective | Mz | spatial_test | 14 | 0.3960 | 0.5117 | 0.4442 | 22.6% |
| dinov2 | 0.5 | front_perspective | Mz | external_test | 39 | 0.2073 | 0.1966 | 0.1966 | -5.5% |
| dinov2 | 1.0 | drone | Momega | spatial_test | 14 | 0.0289 | 0.0392 | 0.0367 | 26.2% |
| dinov2 | 1.0 | drone | Momega | external_test | 39 | 0.0829 | 0.1069 | 0.1069 | 22.4% |
| dinov2 | 1.0 | drone | Mz | spatial_test | 14 | 0.3526 | 0.4778 | 0.4101 | 26.2% |
| dinov2 | 1.0 | drone | Mz | external_test | 39 | 0.1878 | 0.1876 | 0.1876 | -0.1% |
| dinov2 | 1.0 | front_bev | Momega | spatial_test | 14 | 0.0241 | 0.0392 | 0.0367 | 38.4% |
| dinov2 | 1.0 | front_bev | Momega | external_test | 39 | 0.0885 | 0.1069 | 0.1069 | 17.2% |
| dinov2 | 1.0 | front_bev | Mz | spatial_test | 14 | 0.3929 | 0.4778 | 0.4101 | 17.8% |
| dinov2 | 1.0 | front_bev | Mz | external_test | 39 | 0.2526 | 0.1876 | 0.1876 | -34.6% |
| dinov2 | 1.0 | front_perspective | Momega | spatial_test | 14 | 0.0286 | 0.0392 | 0.0367 | 27.1% |
| dinov2 | 1.0 | front_perspective | Momega | external_test | 39 | 0.0842 | 0.1069 | 0.1069 | 21.2% |
| dinov2 | 1.0 | front_perspective | Mz | spatial_test | 14 | 0.3890 | 0.4778 | 0.4101 | 18.6% |
| dinov2 | 1.0 | front_perspective | Mz | external_test | 39 | 0.2642 | 0.1876 | 0.1876 | -40.8% |
| dinov2 | 1.5 | drone | Momega | spatial_test | 14 | 0.0296 | 0.0360 | 0.0326 | 17.9% |
| dinov2 | 1.5 | drone | Momega | external_test | 39 | 0.0752 | 0.1041 | 0.1041 | 27.8% |
| dinov2 | 1.5 | drone | Mz | spatial_test | 14 | 0.3401 | 0.4587 | 0.3826 | 25.9% |
| dinov2 | 1.5 | drone | Mz | external_test | 39 | 0.2100 | 0.1674 | 0.1674 | -25.4% |
| dinov2 | 1.5 | front_bev | Momega | spatial_test | 14 | 0.0266 | 0.0360 | 0.0326 | 26.0% |
| dinov2 | 1.5 | front_bev | Momega | external_test | 39 | 0.0951 | 0.1041 | 0.1041 | 8.6% |
| dinov2 | 1.5 | front_bev | Mz | spatial_test | 14 | 0.3380 | 0.4587 | 0.3826 | 26.3% |
| dinov2 | 1.5 | front_bev | Mz | external_test | 39 | 0.1687 | 0.1674 | 0.1674 | -0.8% |
| dinov2 | 1.5 | front_perspective | Momega | spatial_test | 14 | 0.0308 | 0.0360 | 0.0326 | 14.5% |
| dinov2 | 1.5 | front_perspective | Momega | external_test | 39 | 0.0900 | 0.1041 | 0.1041 | 13.5% |
| dinov2 | 1.5 | front_perspective | Mz | spatial_test | 14 | 0.3695 | 0.4587 | 0.3826 | 19.5% |
| dinov2 | 1.5 | front_perspective | Mz | external_test | 39 | 0.1998 | 0.1674 | 0.1674 | -19.3% |
| dinov3 | 0.5 | drone | Momega | spatial_test | 14 | 0.0313 | 0.0476 | 0.0459 | 34.1% |
| dinov3 | 0.5 | drone | Momega | external_test | 39 | 0.0840 | 0.1183 | 0.1183 | 29.0% |
| dinov3 | 0.5 | drone | Mz | spatial_test | 14 | 0.4215 | 0.5117 | 0.4442 | 17.6% |
| dinov3 | 0.5 | drone | Mz | external_test | 39 | 0.2184 | 0.1966 | 0.1966 | -11.1% |
| dinov3 | 0.5 | front_bev | Momega | spatial_test | 14 | 0.0323 | 0.0476 | 0.0459 | 32.1% |
| dinov3 | 0.5 | front_bev | Momega | external_test | 39 | 0.1005 | 0.1183 | 0.1183 | 15.0% |
| dinov3 | 0.5 | front_bev | Mz | spatial_test | 14 | 0.3889 | 0.5117 | 0.4442 | 24.0% |
| dinov3 | 0.5 | front_bev | Mz | external_test | 39 | 0.2620 | 0.1966 | 0.1966 | -33.3% |
| dinov3 | 0.5 | front_perspective | Momega | spatial_test | 14 | 0.0384 | 0.0476 | 0.0459 | 19.3% |
| dinov3 | 0.5 | front_perspective | Momega | external_test | 39 | 0.1086 | 0.1183 | 0.1183 | 8.2% |
| dinov3 | 0.5 | front_perspective | Mz | spatial_test | 14 | 0.3778 | 0.5117 | 0.4442 | 26.2% |
| dinov3 | 0.5 | front_perspective | Mz | external_test | 39 | 0.2417 | 0.1966 | 0.1966 | -23.0% |
| dinov3 | 1.0 | drone | Momega | spatial_test | 14 | 0.0231 | 0.0392 | 0.0367 | 40.9% |
| dinov3 | 1.0 | drone | Momega | external_test | 39 | 0.0880 | 0.1069 | 0.1069 | 17.6% |
| dinov3 | 1.0 | drone | Mz | spatial_test | 14 | 0.3313 | 0.4778 | 0.4101 | 30.7% |
| dinov3 | 1.0 | drone | Mz | external_test | 39 | 0.1816 | 0.1876 | 0.1876 | 3.2% |
| dinov3 | 1.0 | front_bev | Momega | spatial_test | 14 | 0.0281 | 0.0392 | 0.0367 | 28.2% |
| dinov3 | 1.0 | front_bev | Momega | external_test | 39 | 0.0974 | 0.1069 | 0.1069 | 8.8% |
| dinov3 | 1.0 | front_bev | Mz | spatial_test | 14 | 0.3478 | 0.4778 | 0.4101 | 27.2% |
| dinov3 | 1.0 | front_bev | Mz | external_test | 39 | 0.1799 | 0.1876 | 0.1876 | 4.1% |
| dinov3 | 1.0 | front_perspective | Momega | spatial_test | 14 | 0.0285 | 0.0392 | 0.0367 | 27.3% |
| dinov3 | 1.0 | front_perspective | Momega | external_test | 39 | 0.0889 | 0.1069 | 0.1069 | 16.8% |
| dinov3 | 1.0 | front_perspective | Mz | spatial_test | 14 | 0.3665 | 0.4778 | 0.4101 | 23.3% |
| dinov3 | 1.0 | front_perspective | Mz | external_test | 39 | 0.2316 | 0.1876 | 0.1876 | -23.4% |
| dinov3 | 1.5 | drone | Momega | spatial_test | 14 | 0.0253 | 0.0360 | 0.0326 | 29.7% |
| dinov3 | 1.5 | drone | Momega | external_test | 39 | 0.0924 | 0.1041 | 0.1041 | 11.2% |
| dinov3 | 1.5 | drone | Mz | spatial_test | 14 | 0.3015 | 0.4587 | 0.3826 | 34.3% |
| dinov3 | 1.5 | drone | Mz | external_test | 39 | 0.1648 | 0.1674 | 0.1674 | 1.6% |
| dinov3 | 1.5 | front_bev | Momega | spatial_test | 14 | 0.0328 | 0.0360 | 0.0326 | 8.9% |
| dinov3 | 1.5 | front_bev | Momega | external_test | 39 | 0.0967 | 0.1041 | 0.1041 | 7.1% |
| dinov3 | 1.5 | front_bev | Mz | spatial_test | 14 | 0.3854 | 0.4587 | 0.3826 | 16.0% |
| dinov3 | 1.5 | front_bev | Mz | external_test | 39 | 0.1750 | 0.1674 | 0.1674 | -4.5% |
| dinov3 | 1.5 | front_perspective | Momega | spatial_test | 14 | 0.0269 | 0.0360 | 0.0326 | 25.4% |
| dinov3 | 1.5 | front_perspective | Momega | external_test | 39 | 0.0908 | 0.1041 | 0.1041 | 12.8% |
| dinov3 | 1.5 | front_perspective | Mz | spatial_test | 14 | 0.3328 | 0.4587 | 0.3826 | 27.4% |
| dinov3 | 1.5 | front_perspective | Mz | external_test | 39 | 0.1880 | 0.1674 | 0.1674 | -12.3% |

## Paired view differences

| model | patch m | target | test | comparison | difference | 95% CI | groups |
|---|---:|---|---|---|---:|---|---:|
| resnet18 | 0.5 | Momega | spatial_test | front_bev minus front_perspective | -0.0019 | [-0.0025, 0.0035] | 3 |
| resnet18 | 0.5 | Momega | spatial_test | front_bev minus drone | -0.0041 | [-0.0068, 0.0139] | 3 |
| resnet18 | 0.5 | Momega | external_test | front_bev minus front_perspective | -0.0033 | [-0.0040, -0.0019] | 6 |
| resnet18 | 0.5 | Momega | external_test | front_bev minus drone | 0.0172 | [0.0153, 0.0231] | 6 |
| resnet18 | 0.5 | Mz | spatial_test | front_bev minus front_perspective | 0.0002 | [-0.0046, 0.0497] | 3 |
| resnet18 | 0.5 | Mz | spatial_test | front_bev minus drone | 0.0068 | [-0.0292, 0.0192] | 3 |
| resnet18 | 0.5 | Mz | external_test | front_bev minus front_perspective | -0.0027 | [-0.0199, 0.0052] | 6 |
| resnet18 | 0.5 | Mz | external_test | front_bev minus drone | 0.0008 | [-0.0725, 0.0585] | 6 |
| resnet18 | 1.0 | Momega | spatial_test | front_bev minus front_perspective | 0.0009 | [-0.0002, 0.0014] | 3 |
| resnet18 | 1.0 | Momega | spatial_test | front_bev minus drone | -0.0027 | [-0.0057, 0.0132] | 3 |
| resnet18 | 1.0 | Momega | external_test | front_bev minus front_perspective | -0.0024 | [-0.0034, 0.0005] | 6 |
| resnet18 | 1.0 | Momega | external_test | front_bev minus drone | 0.0057 | [0.0034, 0.0093] | 6 |
| resnet18 | 1.0 | Mz | spatial_test | front_bev minus front_perspective | 0.0133 | [-0.0610, 0.0269] | 3 |
| resnet18 | 1.0 | Mz | spatial_test | front_bev minus drone | -0.0025 | [-0.1675, 0.0137] | 3 |
| resnet18 | 1.0 | Mz | external_test | front_bev minus front_perspective | -0.0037 | [-0.0103, 0.0151] | 6 |
| resnet18 | 1.0 | Mz | external_test | front_bev minus drone | 0.0091 | [-0.0033, 0.0157] | 6 |
| resnet18 | 1.5 | Momega | spatial_test | front_bev minus front_perspective | 0.0016 | [-0.0002, 0.0035] | 3 |
| resnet18 | 1.5 | Momega | spatial_test | front_bev minus drone | -0.0035 | [-0.0060, 0.0042] | 3 |
| resnet18 | 1.5 | Momega | external_test | front_bev minus front_perspective | -0.0027 | [-0.0031, -0.0022] | 6 |
| resnet18 | 1.5 | Momega | external_test | front_bev minus drone | 0.0051 | [0.0041, 0.0062] | 6 |
| resnet18 | 1.5 | Mz | spatial_test | front_bev minus front_perspective | -0.0024 | [-0.1308, 0.0049] | 3 |
| resnet18 | 1.5 | Mz | spatial_test | front_bev minus drone | -0.0150 | [-0.2176, -0.0018] | 3 |
| resnet18 | 1.5 | Mz | external_test | front_bev minus front_perspective | 0.0003 | [-0.0010, 0.0006] | 6 |
| resnet18 | 1.5 | Mz | external_test | front_bev minus drone | 0.0088 | [-0.0010, 0.0132] | 6 |
| dinov2 | 0.5 | Momega | spatial_test | front_bev minus front_perspective | -0.0058 | [-0.0094, 0.0088] | 3 |
| dinov2 | 0.5 | Momega | spatial_test | front_bev minus drone | 0.0026 | [0.0010, 0.0151] | 3 |
| dinov2 | 0.5 | Momega | external_test | front_bev minus front_perspective | -0.0119 | [-0.0134, -0.0105] | 6 |
| dinov2 | 0.5 | Momega | external_test | front_bev minus drone | 0.0148 | [0.0127, 0.0206] | 6 |
| dinov2 | 0.5 | Mz | spatial_test | front_bev minus front_perspective | -0.0242 | [-0.0763, 0.0075] | 3 |
| dinov2 | 0.5 | Mz | spatial_test | front_bev minus drone | -0.0844 | [-0.1728, -0.0553] | 3 |
| dinov2 | 0.5 | Mz | external_test | front_bev minus front_perspective | 0.1524 | [0.1094, 0.2355] | 6 |
| dinov2 | 0.5 | Mz | external_test | front_bev minus drone | 0.1586 | [0.0548, 0.2617] | 6 |
| dinov2 | 1.0 | Momega | spatial_test | front_bev minus front_perspective | -0.0044 | [-0.0056, -0.0028] | 3 |
| dinov2 | 1.0 | Momega | spatial_test | front_bev minus drone | -0.0048 | [-0.0081, 0.0031] | 3 |
| dinov2 | 1.0 | Momega | external_test | front_bev minus front_perspective | 0.0043 | [0.0013, 0.0090] | 6 |
| dinov2 | 1.0 | Momega | external_test | front_bev minus drone | 0.0056 | [0.0013, 0.0141] | 6 |
| dinov2 | 1.0 | Mz | spatial_test | front_bev minus front_perspective | 0.0040 | [-0.0488, 0.0616] | 3 |
| dinov2 | 1.0 | Mz | spatial_test | front_bev minus drone | 0.0403 | [-0.1265, 0.0650] | 3 |
| dinov2 | 1.0 | Mz | external_test | front_bev minus front_perspective | -0.0116 | [-0.0175, 0.0104] | 6 |
| dinov2 | 1.0 | Mz | external_test | front_bev minus drone | 0.0648 | [-0.0401, 0.1023] | 6 |
| dinov2 | 1.5 | Momega | spatial_test | front_bev minus front_perspective | -0.0042 | [-0.0065, 0.0085] | 3 |
| dinov2 | 1.5 | Momega | spatial_test | front_bev minus drone | -0.0029 | [-0.0068, -0.0021] | 3 |
| dinov2 | 1.5 | Momega | external_test | front_bev minus front_perspective | 0.0051 | [0.0023, 0.0094] | 6 |
| dinov2 | 1.5 | Momega | external_test | front_bev minus drone | 0.0199 | [0.0139, 0.0326] | 6 |
| dinov2 | 1.5 | Mz | spatial_test | front_bev minus front_perspective | -0.0315 | [-0.0677, 0.1153] | 3 |
| dinov2 | 1.5 | Mz | spatial_test | front_bev minus drone | -0.0021 | [-0.0177, 0.0560] | 3 |
| dinov2 | 1.5 | Mz | external_test | front_bev minus front_perspective | -0.0311 | [-0.1368, 0.0457] | 6 |
| dinov2 | 1.5 | Mz | external_test | front_bev minus drone | -0.0413 | [-0.1033, 0.0006] | 6 |
| dinov3 | 0.5 | Momega | spatial_test | front_bev minus front_perspective | -0.0061 | [-0.0107, 0.0021] | 3 |
| dinov3 | 0.5 | Momega | spatial_test | front_bev minus drone | 0.0009 | [-0.0026, 0.0113] | 3 |
| dinov3 | 0.5 | Momega | external_test | front_bev minus front_perspective | -0.0081 | [-0.0140, -0.0062] | 6 |
| dinov3 | 0.5 | Momega | external_test | front_bev minus drone | 0.0166 | [0.0143, 0.0304] | 6 |
| dinov3 | 0.5 | Mz | spatial_test | front_bev minus front_perspective | 0.0111 | [-0.0197, 0.0161] | 3 |
| dinov3 | 0.5 | Mz | spatial_test | front_bev minus drone | -0.0327 | [-0.1252, -0.0273] | 3 |
| dinov3 | 0.5 | Mz | external_test | front_bev minus front_perspective | 0.0203 | [0.0103, 0.0611] | 6 |
| dinov3 | 0.5 | Mz | external_test | front_bev minus drone | 0.0436 | [-0.0421, 0.0707] | 6 |
| dinov3 | 1.0 | Momega | spatial_test | front_bev minus front_perspective | -0.0003 | [-0.0031, 0.0008] | 3 |
| dinov3 | 1.0 | Momega | spatial_test | front_bev minus drone | 0.0050 | [0.0018, 0.0068] | 3 |
| dinov3 | 1.0 | Momega | external_test | front_bev minus front_perspective | 0.0085 | [0.0035, 0.0112] | 6 |
| dinov3 | 1.0 | Momega | external_test | front_bev minus drone | 0.0094 | [0.0066, 0.0181] | 6 |
| dinov3 | 1.0 | Mz | spatial_test | front_bev minus front_perspective | -0.0188 | [-0.0465, 0.0365] | 3 |
| dinov3 | 1.0 | Mz | spatial_test | front_bev minus drone | 0.0165 | [-0.1650, 0.0341] | 3 |
| dinov3 | 1.0 | Mz | external_test | front_bev minus front_perspective | -0.0518 | [-0.1041, 0.0726] | 6 |
| dinov3 | 1.0 | Mz | external_test | front_bev minus drone | -0.0017 | [-0.0361, 0.0113] | 6 |
| dinov3 | 1.5 | Momega | spatial_test | front_bev minus front_perspective | 0.0059 | [-0.0011, 0.0085] | 3 |
| dinov3 | 1.5 | Momega | spatial_test | front_bev minus drone | 0.0075 | [-0.0051, 0.0122] | 3 |
| dinov3 | 1.5 | Momega | external_test | front_bev minus front_perspective | 0.0060 | [0.0043, 0.0089] | 6 |
| dinov3 | 1.5 | Momega | external_test | front_bev minus drone | 0.0043 | [0.0014, 0.0087] | 6 |
| dinov3 | 1.5 | Mz | spatial_test | front_bev minus front_perspective | 0.0525 | [0.0197, 0.0687] | 3 |
| dinov3 | 1.5 | Mz | spatial_test | front_bev minus drone | 0.0839 | [0.0055, 0.1183] | 3 |
| dinov3 | 1.5 | Mz | external_test | front_bev minus front_perspective | -0.0130 | [-0.0866, 0.1009] | 6 |
| dinov3 | 1.5 | Mz | external_test | front_bev minus drone | 0.0102 | [-0.0147, 0.0351] | 6 |

## Limits and remaining gates

- Front extrinsics remain estimated; small-patch ground accuracy is not independently verified.
- UAV subcrops inherit 128px parent images; one view per modality. Perspective crops mask outside the same ground polygon.
- R2 is a nearby field from the same day; only a few spatial groups may be available.
- This retained training set contains no grass; the grass-only R2 holdout tests an unseen terrain class. Validation has no gravel, limiting checkpoint selection.
- Exact short windows have different effective spectral bins; these are not identical physical targets across scales.
- No electrical-energy model or physical driving performed. New field calibration, independent sites and route trials remain open.
- See PROTOCOL.json, DATA_CHECK.json, INPUT_HASHES.json, training_manifest.json and fits/ for provenance.
