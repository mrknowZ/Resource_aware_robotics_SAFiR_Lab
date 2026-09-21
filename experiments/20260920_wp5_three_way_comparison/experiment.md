# WP5 three-way comparison — ResNet18 / DINOv2 / DINOv3

Immutable experiment ID: `20260920_wp5_three_way_comparison`.
Results: `results/20260920_wp5_three_way_comparison/`.

## What was run

The first end-to-end WP4+WP5 run on genuinely real HERCULES data: three UAV/UGV
captures on `/Game/CityMapCalibrated`, converted to aerial patches with
IMU-derived traversability labels, then used to train and evaluate three
backbones on the **Mz** metric under identical patches, labels and splits.

## Outcome

**No model beats a constant predictor.** Held-out test, n = 35, seed 0.

| Model | RMSE | MAE | vs constant |
|---|---|---|---|
| constant predictor | **0.07650** | **0.02855** | — |
| DINOv2 (frozen ViT-S/14) | 0.07698 | 0.04872 | -0.63% |
| DINOv3 (frozen ViT-S/16) | 0.07766 | 0.04724 | -1.52% |
| ResNet18 (random init) | 0.10732 | 0.06198 | **-40.29%** |

The informative part is the ordering: frozen DINO features are ~28% better than
a from-scratch ResNet18, and sit essentially at the constant baseline while
ResNet18 is far below it. That is the expected low-data ordering and is the
project's stated hypothesis (D-014/D-015). DINOv2 vs DINOv3 differ by under 1%.

This is explicitly a **single-seed preliminary** result on 73 training samples,
not a refutation of Fortin et al.

## Data provenance

125 samples, three spatially disjoint splits, all `domain: real`.

| Split | n | source capture |
|---|---|---|
| train | 73 | `experiments/20260920_202904_autonomous_avoid_capture` |
| val | 17 | `experiments/20260920_205044_autonomous_avoid_capture` |
| test | 35 | `experiments/20260920_210552_autonomous_avoid_capture` |

Husky1 was driven **autonomously** (reactive LiDAR + depth-camera avoidance with
closed-loop speed control), NOT by a human at the keyboard. Capture metadata
records `human_teleop: false`. If the protocol requires human-driven data, the
drives must be redone; every bug fixed along the way remains valid regardless.

Integrity: 125/125 unique patch SHA-256, Mz non-degenerate, Momega never
all-zero, no fixture contamination. Zero-variance, fixture and quarantine guards
all stayed active and passed on their own merits.

## Deviation from the paper

`max_speed_variation_fraction` relaxed **0.15 -> 0.25**, approved by the user.

At 0.15 these captures yield ~9 samples total. Simulator pose noise over 0.2 s
intervals exceeds a +-15% instantaneous-speed tolerance regardless of how
steadily the vehicle drives (1.2 cm position accuracy would be required at
0.8 m/s with a 0.1 s pose interval). `max_speed_variation_fraction=0.15` and
`max_pose_gap_s=0.3` are mutually incompatible on this rig.

## Caveats that limit this result

1. **73 training samples** — the paper uses thousands.
2. **ResNet18 was randomly initialised**, not ImageNet-pretrained
   (`resnet18_Mz_train/config.json`: `"weights": "random initialization"`).
   The paper's baseline is pretrained, so this is not yet a faithful
   reproduction of it.
3. **Weak label signal** — these captures measured az_std 0.18-0.52. The
   roughest terrain recorded (az_std 0.933, capture `20260920_204311`) is not
   in the training set.
4. Single seed; Momega not yet trained (Mz only).

## Next steps, by expected impact

1. Pretrained ResNet18 weights, for a fair baseline.
2. More data, especially the az_std 0.933 terrain.
3. Multiple seeds.
4. Train Momega as well as Mz.
