# Addendum K — DINO token clusters vs vibration within a surface (REAL Jackal)

A = surface type only (ridge on surface one-hot). B = surface type + share of the patch's DINO squares in each
appearance cluster. Δ = RMSE(B) − RMSE(A); negative = clusters help. PASS = whole 95 % CI < 0.

| backbone | k | test | target | n | RMSE surface only | RMSE + DINO clusters | Δ [95 % CI] | verdict | within-surface Spearman (+clusters) |
|---|---|---|---|---|---|---|---|---|---|
| dinov2 | 8 | J1 | Mz **(primary)** | 571 | 0.200 | 0.247 | 0.047 [0.025, 0.071] | FAIL | asphalt -0.24, concrete 0.29, grass -0.34, gravel_loose -0.26, gravel_packed -0.32 |
| dinov2 | 8 | J1 | Momega | 571 | 0.0240 | 0.0285 | 0.0046 [0.0023, 0.0074] | FAIL | asphalt -0.06, concrete 0.01, grass -0.19, gravel_loose -0.33, gravel_packed -0.16 |
| dinov2 | 8 | J2 | Mz **(primary)** | 897 | 0.177 | 0.183 | 0.006 [0.003, 0.008] | FAIL | asphalt -0.06, grass 0.05 |
| dinov2 | 8 | J2 | Momega | 897 | 0.0285 | 0.0282 | -0.0003 [-0.0006, 0.0002] | INCONCLUSIVE | asphalt -0.05, grass 0.22 |
| dinov2 | 16 | J1 | Mz | 571 | 0.200 | 0.233 | 0.033 [0.009, 0.059] | FAIL | asphalt -0.15, concrete -0.02, grass -0.25, gravel_loose 0.15, gravel_packed -0.24 |
| dinov2 | 16 | J1 | Momega | 571 | 0.0240 | 0.0263 | 0.0024 [0.0001, 0.0050] | FAIL | asphalt 0.04, concrete 0.01, grass -0.22, gravel_loose -0.28, gravel_packed 0.11 |
| dinov2 | 16 | J2 | Mz | 897 | 0.177 | 0.198 | 0.021 [0.010, 0.032] | FAIL | asphalt 0.08, grass -0.08 |
| dinov2 | 16 | J2 | Momega | 897 | 0.0285 | 0.0288 | 0.0003 [-0.0014, 0.0025] | INCONCLUSIVE | asphalt 0.16, grass 0.04 |
| dinov3 | 8 | J1 | Mz | 571 | 0.200 | 0.173 | -0.027 [-0.050, -0.003] | PASS | asphalt -0.24, concrete -0.07, grass -0.13, gravel_loose -0.08, gravel_packed 0.40 |
| dinov3 | 8 | J1 | Momega | 571 | 0.0240 | 0.0247 | 0.0007 [-0.0013, 0.0026] | INCONCLUSIVE | asphalt -0.09, concrete -0.13, grass -0.22, gravel_loose 0.05, gravel_packed 0.43 |
| dinov3 | 8 | J2 | Mz | 897 | 0.177 | 0.193 | 0.016 [0.005, 0.034] | FAIL | asphalt 0.05, grass -0.10 |
| dinov3 | 8 | J2 | Momega | 897 | 0.0285 | 0.0289 | 0.0004 [-0.0002, 0.0017] | INCONCLUSIVE | asphalt 0.13, grass 0.01 |
| dinov3 | 16 | J1 | Mz | 571 | 0.200 | 0.181 | -0.019 [-0.055, 0.015] | INCONCLUSIVE | asphalt -0.13, concrete -0.10, grass -0.05, gravel_loose -0.13, gravel_packed 0.48 |
| dinov3 | 16 | J1 | Momega | 571 | 0.0240 | 0.0240 | 0.0000 [-0.0025, 0.0028] | INCONCLUSIVE | asphalt -0.02, concrete -0.02, grass -0.08, gravel_loose -0.41, gravel_packed 0.56 |
| dinov3 | 16 | J2 | Mz | 897 | 0.177 | 0.191 | 0.013 [0.005, 0.022] | FAIL | asphalt 0.06, grass 0.16 |
| dinov3 | 16 | J2 | Momega | 897 | 0.0285 | 0.0277 | -0.0008 [-0.0028, 0.0015] | INCONCLUSIVE | asphalt 0.21, grass 0.18 |
| resnet18 | 8 | J1 | Mz | 571 | 0.200 | 0.210 | 0.010 [0.003, 0.017] | FAIL | asphalt -0.20, concrete -0.23, grass -0.25, gravel_loose 0.34, gravel_packed -0.43 |
| resnet18 | 8 | J1 | Momega | 571 | 0.0240 | 0.0258 | 0.0018 [0.0007, 0.0029] | FAIL | asphalt -0.18, concrete -0.17, grass -0.32, gravel_loose 0.21, gravel_packed -0.37 |
| resnet18 | 8 | J2 | Mz | 897 | 0.177 | 0.184 | 0.006 [0.002, 0.012] | FAIL | asphalt -0.01, grass 0.01 |
| resnet18 | 8 | J2 | Momega | 897 | 0.0285 | 0.0293 | 0.0009 [-0.0004, 0.0028] | INCONCLUSIVE | asphalt 0.05, grass 0.03 |
| resnet18 | 16 | J1 | Mz | 571 | 0.200 | 0.179 | -0.021 [-0.043, 0.000] | INCONCLUSIVE | asphalt 0.10, concrete -0.00, grass -0.35, gravel_loose 0.09, gravel_packed -0.22 |
| resnet18 | 16 | J1 | Momega | 571 | 0.0240 | 0.0265 | 0.0025 [-0.0007, 0.0055] | INCONCLUSIVE | asphalt 0.16, concrete 0.06, grass -0.36, gravel_loose -0.31, gravel_packed -0.15 |
| resnet18 | 16 | J2 | Mz | 897 | 0.177 | 0.224 | 0.047 [0.014, 0.084] | FAIL | asphalt 0.06, grass 0.13 |
| resnet18 | 16 | J2 | Momega | 897 | 0.0285 | 0.0293 | 0.0008 [-0.0019, 0.0044] | INCONCLUSIVE | asphalt 0.09, grass 0.21 |

**Preregistered verdict (DINOv2, k = 8, Mz): J1 FAIL, J2 FAIL → no proven within-surface skill from DINO groups; the surface-level conclusion stands.**

## The 8 appearance groups (DINOv2, fitted on session 3; for the figure)

| group | colour | patches where it is the largest share | surfaces of those patches | mean Mz |
|---|---|---|---|---|
| 0 | blue | 443 | grass 443 | 0.607 |
| 1 | orange | 75 | gravel_packed 64, asphalt 11 | 0.655 |
| 2 | green | 626 | asphalt 577, concrete 41, transition 5, gravel_packed 3 | 0.302 |
| 3 | red | 0 |  | nan |
| 4 | purple | 0 |  | nan |
| 5 | brown | 192 | asphalt 155, gravel_loose 25, gravel_packed 7, transition 3, grass 2 | 0.447 |
| 6 | pink | 132 | asphalt 111, gravel_packed 15, transition 4, grass 1, gravel_loose 1 | 0.399 |
| 7 | grey | 0 |  | nan |

Run time 15 s on NVIDIA RTX PRO 6000 Blackwell Workstation Edition. Figures: `cluster_map.png`, `cluster_examples.png`.
