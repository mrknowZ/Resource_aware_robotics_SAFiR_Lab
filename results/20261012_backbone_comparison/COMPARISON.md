# ResNet18 vs DINOv2 vs DINOv3 — every test (REAL Jackal data)

Lower is better. ★ = lowest of the three in that row. **Proven** = beats BOTH other models with 95 % CI excluding 0
(paired tests only: whole frame and raw-image rows). Patch rows: ResNet18 fine-tuned (paper); DINO frozen + head.
Whole-image rows: all three FROZEN + the same paper head (ResNet18 = ImageNet layer3 features).

| test | guess | surface type | ResNet18 | DINOv2 | DINOv3 | proven best |
|---|---|---|---|---|---|---|
| Patches, within s3 — vibration | 0.247 | 0.191 | **0.195 ★** | 0.207 | 0.206 | – |
| Patches, within s3 — bumpiness | 0.0607 | 0.0342 | **0.0324 ★** | 0.0333 | 0.0333 | – |
| Patches, new field — vibration | 0.172 | 0.181 | **0.187 ★** | 0.193 | 0.194 | – |
| Patches, new field — bumpiness | 0.0958 | 0.0696 | 0.0651 | **0.0514 ★** | 0.0519 | – |
| Steady labels, within s3 — vibration | 0.240 | 0.196 | 0.210 | 0.217 | **0.205 ★** | – |
| Steady labels, other days — vibration | 0.249 | 0.177 | **0.217 ★** | 0.225 | 0.218 | – |
| Steady labels, within s3 — bumpiness | 0.0533 | 0.0235 | **0.0227 ★** | 0.0293 | 0.0290 | – |
| Steady labels, other days — bumpiness | 0.0696 | 0.0285 | **0.0314 ★** | 0.0322 | 0.0318 | – |
| Drone map on other days — vibration | 0.255 | 0.186 | 0.231 | **0.222 ★** | 0.227 | – |
| Drone map on other days — bumpiness | 0.0655 | 0.0280 | **0.0322 ★** | 0.0331 | 0.0324 | – |
| Drone map on other days — motor energy | 50.3 | 42.0 | **46.9 ★** | 48.6 | 49.3 | – |
| Paired patches, DRONE — vibration | – | – | **0.170 ★** | 0.187 | 0.186 | – |
| Paired patches, FRONT camera — vibration | – | – | **0.173 ★** | 0.179 | 0.176 | – |
| Battery energy per path, within s3 | 9.5 | 6.4 | 6.5 | **3.240 ★** | 3.940 | – |
| Battery energy per path, other days | 14.1 | 8.7 | 9.3 | **7.8 ★** | 8.6 | – |
| Appearance clusters (k = 8) + surface, within s3 — vibration | – | 0.200 | 0.210 | 0.247 | **0.173 ★** | – |
| Appearance clusters (k = 8) + surface, other days — vibration | – | 0.177 | 0.184 | **0.183 ★** | 0.193 | – |
| WHOLE drone frame, within s3 — vibration | – | – | 0.173 | **0.157 ★** | 0.166 | none |
| WHOLE drone frame, other days — vibration | – | – | 0.201 | 0.193 | **0.191 ★** | none |
| WHOLE drone frame, within s3 — bumpiness | – | – | 0.0285 | **0.0251 ★** | 0.0287 | DINOv2 |
| WHOLE drone frame, other days — bumpiness | – | – | 0.0337 | **0.0290 ★** | 0.0297 | none |
| Own raw-image dataset, DRONE, within s3 — vibration | – | – | 0.192 | **0.183 ★** | 0.186 | none |
| Own raw-image dataset, DRONE, within s3 — bumpiness | – | – | 0.0276 | **0.0270 ★** | 0.0287 | none |
| Own raw-image dataset, DRONE, NEW FIELD — vibration | – | – | **0.207 ★** | 0.274 | 0.270 | ResNet18 |
| Own raw-image dataset, DRONE, NEW FIELD — bumpiness | – | – | 0.0433 | 0.0349 | **0.0342 ★** | none |
| Own raw-image dataset, FRONT 2–5 m, within s3 — vibration | – | – | 0.182 | **0.162 ★** | 0.172 | DINOv2 |
| Own raw-image dataset, FRONT 2–5 m, NEW FIELD — bumpiness | – | – | **0.0435 ★** | 0.0611 | 0.0577 | none |

Lowest error per row: ResNet18 12, DINOv2 11, DINOv3 4 (of 27 rows). Proven best (paired CIs): ResNet18 1, DINOv2 2, DINOv3 0 (of 10 paired rows).

## Paired differences (whole-image tests)

| test | pair | Δ RMSE [95 % CI] | verdict |
|---|---|---|---|
| whole frame J1|Mz | resnet18 - dinov2 | +0.0162 [+0.0073, +0.0267] | FAIL |
| whole frame J1|Mz | resnet18 - dinov3 | +0.0071 [-0.0146, +0.0274] | INCONCLUSIVE |
| whole frame J1|Mz | dinov2 - dinov3 | -0.0091 [-0.0293, +0.0066] | INCONCLUSIVE |
| whole frame J1|Momega | resnet18 - dinov2 | +0.0033 [+0.0001, +0.0063] | FAIL |
| whole frame J1|Momega | resnet18 - dinov3 | -0.0003 [-0.0038, +0.0035] | INCONCLUSIVE |
| whole frame J1|Momega | dinov2 - dinov3 | -0.0036 [-0.0071, -0.0005] | PASS |
| whole frame J2|Mz | resnet18 - dinov2 | +0.0082 [-0.0022, +0.0199] | INCONCLUSIVE |
| whole frame J2|Mz | resnet18 - dinov3 | +0.0103 [+0.0006, +0.0212] | FAIL |
| whole frame J2|Mz | dinov2 - dinov3 | +0.0021 [-0.0031, +0.0075] | INCONCLUSIVE |
| whole frame J2|Momega | resnet18 - dinov2 | +0.0047 [+0.0026, +0.0070] | FAIL |
| whole frame J2|Momega | resnet18 - dinov3 | +0.0040 [+0.0020, +0.0063] | FAIL |
| whole frame J2|Momega | dinov2 - dinov3 | -0.0007 [-0.0020, +0.0007] | INCONCLUSIVE |
| raw-image drone|J1|Mz | resnet18 - dinov2 | +0.0084 [-0.0122, +0.0265] | INCONCLUSIVE |
| raw-image drone|J1|Mz | resnet18 - dinov3 | +0.0056 [-0.0140, +0.0226] | INCONCLUSIVE |
| raw-image drone|J1|Mz | dinov2 - dinov3 | -0.0028 [-0.0142, +0.0072] | INCONCLUSIVE |
| raw-image drone|J1|Momega | resnet18 - dinov2 | +0.0006 [-0.0021, +0.0029] | INCONCLUSIVE |
| raw-image drone|J1|Momega | resnet18 - dinov3 | -0.0011 [-0.0043, +0.0018] | INCONCLUSIVE |
| raw-image drone|J1|Momega | dinov2 - dinov3 | -0.0017 [-0.0034, +0.0002] | INCONCLUSIVE |
| raw-image drone|J3|Mz | resnet18 - dinov2 | -0.0662 [-0.1093, -0.0211] | PASS |
| raw-image drone|J3|Mz | resnet18 - dinov3 | -0.0631 [-0.1066, -0.0172] | PASS |
| raw-image drone|J3|Mz | dinov2 - dinov3 | +0.0031 [-0.0093, +0.0142] | INCONCLUSIVE |
| raw-image drone|J3|Momega | resnet18 - dinov2 | +0.0084 [+0.0010, +0.0142] | FAIL |
| raw-image drone|J3|Momega | resnet18 - dinov3 | +0.0091 [+0.0016, +0.0150] | FAIL |
| raw-image drone|J3|Momega | dinov2 - dinov3 | +0.0006 [-0.0011, +0.0031] | INCONCLUSIVE |
| raw-image near|J1|Mz | resnet18 - dinov2 | +0.0204 [+0.0078, +0.0341] | FAIL |
| raw-image near|J1|Mz | resnet18 - dinov3 | +0.0101 [-0.0011, +0.0216] | INCONCLUSIVE |
| raw-image near|J1|Mz | dinov2 - dinov3 | -0.0103 [-0.0162, -0.0045] | PASS |
| raw-image near|J1|Momega | resnet18 - dinov2 | +0.0020 [+0.0002, +0.0041] | FAIL |
| raw-image near|J1|Momega | resnet18 - dinov3 | +0.0010 [-0.0014, +0.0034] | INCONCLUSIVE |
| raw-image near|J1|Momega | dinov2 - dinov3 | -0.0010 [-0.0025, +0.0006] | INCONCLUSIVE |
| raw-image near|J3|Mz | resnet18 - dinov2 | +0.0098 [-0.0012, +0.0179] | INCONCLUSIVE |
| raw-image near|J3|Mz | resnet18 - dinov3 | -0.0231 [-0.0345, -0.0122] | PASS |
| raw-image near|J3|Mz | dinov2 - dinov3 | -0.0329 [-0.0485, -0.0177] | PASS |
| raw-image near|J3|Momega | resnet18 - dinov2 | -0.0176 [-0.0335, +0.0006] | INCONCLUSIVE |
| raw-image near|J3|Momega | resnet18 - dinov3 | -0.0141 [-0.0289, +0.0028] | INCONCLUSIVE |
| raw-image near|J3|Momega | dinov2 - dinov3 | +0.0035 [+0.0003, +0.0062] | FAIL |
