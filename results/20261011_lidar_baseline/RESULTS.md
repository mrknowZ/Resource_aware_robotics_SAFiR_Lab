# C3 — LiDAR geometry → Mz, REAL Jackal (Addendum H)

Training: 952 session-3 v4 patches with ≥ 30 LiDAR points. Test: s1 (asphalt, 26 Sep) 857 and s2 (grass slope, 4 Oct) 668 patches. Ridge on 7 geometry features (look-ahead scans, pre-drive).

## Primary — train s3 → test s1 ∪ s2: Mz

| predictor | RMSE | vs constant [95 % CI] | verdict |
|---|---|---|---|
| constant (s3 mean) | 0.248 | – | – |
| lidar | 0.307 | 0.059 [0.033, 0.086] | FAIL |
| surface_oracle | 0.197 | -0.051 [-0.069, -0.034] | PASS |

LiDAR vs surface oracle: 0.110 [0.076, 0.145] (FAIL). Spearman LiDAR prediction vs measured: pooled -0.11, within s1 -0.08, within s2 -0.08.

## Primary — train s3 → test s1 ∪ s2: Momega

| predictor | RMSE | vs constant [95 % CI] | verdict |
|---|---|---|---|
| constant (s3 mean) | 0.0798 | – | – |
| lidar | 0.0875 | 0.0077 [-0.0025, 0.0211] | INCONCLUSIVE |
| surface_oracle | 0.0393 | -0.0405 [-0.0451, -0.0358] | PASS |

LiDAR vs surface oracle: 0.0482 [0.0371, 0.0612] (FAIL). Spearman LiDAR prediction vs measured: pooled 0.16, within s1 0.11, within s2 -0.34.

## Secondary — within s3, 5 block folds: Mz

RMSE constant 0.241, LiDAR 0.235, surface oracle 0.183. LiDAR − constant -0.006 [-0.021, 0.010] **INCONCLUSIVE**; LiDAR − oracle 0.052 [0.018, 0.087] (FAIL); Spearman -0.00.

## Secondary — within s3, 5 block folds: Momega

RMSE constant 0.0587, LiDAR 0.0528, surface oracle 0.0337. LiDAR − constant -0.0058 [-0.0126, 0.0019] **INCONCLUSIVE**; LiDAR − oracle 0.0192 [0.0106, 0.0284] (FAIL); Spearman 0.48.

