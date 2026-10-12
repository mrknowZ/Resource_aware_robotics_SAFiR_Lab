# Battery energy (paper Mp) predicted for whole paths — REAL Jackal

Measured = battery V·I over the whole path / length. Predicted = mean patch prediction on the path / 1.5 m.
Error = predicted − measured (J/m). Only paths with ≥ 10 steady test patches.

## J1 (within session 3) — E_batt_J → J_per_m

| path | surface | steady patches | measured J/m | constant | surface_oracle | dinov2 | dinov3 | resnet18 |
|---|---|---|---|---|---|---|---|---|
| s3r1_p00 | asphalt | 342 | 184 | 176 | 168 | 177 | 174 | 167 |
| s3r1_p01 | gravel_packed | 113 | 189 | 177 | 171 | 181 | 181 | 176 |
| s3r2_p00 | grass | 116 | 214 | 176 | 216 | 210 | 209 | 207 |
| **RMSE (J/m)** | | | | **23.6** | **13.9** | **6.5** | **7.8** | **13.0** |
| **mean abs. error %** | | | | 9.5 % | 6.4 % | 3.2 % | 3.9 % | 6.5 % |

## J1 (within session 3) — E_batt_drive_J → drive_J_per_m

| path | surface | steady patches | measured J/m | constant | surface_oracle | dinov2 | dinov3 | resnet18 |
|---|---|---|---|---|---|---|---|---|
| s3r1_p00 | asphalt | 342 | 79 | 71 | 64 | 72 | 70 | 64 |
| s3r1_p01 | gravel_packed | 113 | 82 | 73 | 66 | 77 | 77 | 72 |
| s3r2_p00 | grass | 116 | 113 | 71 | 114 | 108 | 107 | 103 |
| **RMSE (J/m)** | | | | **24.7** | **12.7** | **5.6** | **6.8** | **11.5** |
| **mean abs. error %** | | | | 18.9 % | 13.3 % | 6.3 % | 7.6 % | 13.0 % |

## J2 (7 Oct drone map → 26 Sep and 4 Oct drives) — E_batt_J → J_per_m

| path | surface | steady patches | measured J/m | constant | surface_oracle | dinov2 | dinov3 | resnet18 |
|---|---|---|---|---|---|---|---|---|
| s1_p00 | asphalt | 172 | 159 | 176 | 169 | 177 | 171 | 161 |
| s1_p01 | asphalt | 45 | 205 | 176 | 169 | 175 | 170 | 163 |
| s1_p02 | asphalt | 174 | 187 | 176 | 169 | 176 | 169 | 166 |
| s1_p03 | asphalt | 170 | 190 | 176 | 169 | 178 | 174 | 163 |
| s2_p00 | grass | 116 | 216 | 176 | 216 | 214 | 220 | 222 |
| s2_p01 | grass | 128 | 239 | 176 | 216 | 217 | 226 | 228 |
| s2_p02 | grass | 77 | 205 | 176 | 216 | 217 | 225 | 225 |
| **RMSE (J/m)** | | | | **33.8** | **20.4** | **17.6** | **19.2** | **22.4** |
| **mean abs. error %** | | | | 14.1 % | 8.7 % | 7.8 % | 8.6 % | 9.3 % |

## J2 (7 Oct drone map → 26 Sep and 4 Oct drives) — E_batt_drive_J → drive_J_per_m

| path | surface | steady patches | measured J/m | constant | surface_oracle | dinov2 | dinov3 | resnet18 |
|---|---|---|---|---|---|---|---|---|
| s1_p00 | asphalt | 172 | 48 | 72 | 64 | 72 | 66 | 61 |
| s1_p01 | asphalt | 45 | 94 | 72 | 64 | 70 | 65 | 63 |
| s1_p02 | asphalt | 174 | 77 | 72 | 64 | 71 | 65 | 66 |
| s1_p03 | asphalt | 170 | 83 | 72 | 64 | 72 | 69 | 64 |
| s2_p00 | grass | 116 | 105 | 72 | 113 | 112 | 118 | 121 |
| s2_p01 | grass | 128 | 127 | 72 | 113 | 114 | 124 | 127 |
| s2_p02 | grass | 77 | 95 | 72 | 113 | 114 | 122 | 126 |
| **RMSE (J/m)** | | | | **29.0** | **18.1** | **16.3** | **18.6** | **20.3** |
| **mean abs. error %** | | | | 27.5 % | 20.3 % | 18.7 % | 20.5 % | 20.7 % |

