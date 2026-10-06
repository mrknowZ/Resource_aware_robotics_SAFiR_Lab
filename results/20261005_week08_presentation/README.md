# Week-8 presentation (template: Ali_sher_Week_07.pptx)

`Ali_sher_Week_08.pptx` (+ PDF preview) — 21 slides built ON the Week-7 template: its own slides were duplicated
(skill `add_slide.py`), reordered, and only text and pictures were changed (`fill_week08.py`); fonts, colours, logos,
bullet styles and layout are the template's. Copies: `~/Desktop/ali/`.

Order: title → project idea → **how it works (simulation flow chart: drone image → 1.5 m patches → IMU label →
traversability cost map / path)** → simulation: what UAV and UGV see, same patch from both views, DINOv3 feature
extraction → path extraction, model inputs/outputs → **real Jackal (kept separate)**: front-camera ground crops with
labels, DINOv3 feature extraction → "Week – 08 Report" agenda → the week's results → what is left → thanks.

## `ugv_samples/` — images and feature-extraction samples (made by `make_ugv_samples.py`)

| Folder | Content | Source |
|---|---|---|
| `sim/` | `sim_front_camera_{rock,smooth}.png`, `sim_drone_view.png` | capture `experiments/20261003_172851_pgD_run02_capture` (Husky1/front_rgb, Drone1/rgb, gimballed drone) |
| `sim/sim_patch_pairs_uav_vs_ugv.png` | same 1.5 m patch from drone and robot camera, 3 per surface, closest to the surface's median Mz | `datasets/20261003_gimbal_pair_{drone,front}_ACD` + `surface_labels.json` |
| `sim/dino_front_rock/`, `sim/dino_drone/`, `sim/sim_ugv_features.png` | DINOv3 PCA features (6 clusters) | `bash scripts/dinov3_demo/run_pipeline.sh <image> <out>` |
| `real/` | `real_front_camera_{asphalt,grass}.jpg` (session 1 / session 2 D435) | `datasets/field/20260926_jackal_outdoor_s1`, `datasets/field/20261004_jackal_outdoor_s2` |
| `real/real_ugv_ground_patches.png` | lower-image crops at the patch's `frame_best`, with that patch's Mz | `results/20261004_jackal_s1_s2_labels/*_patch_1p5m.csv` |
| `real/dino_front_{grass,asphalt}/`, `real/real_ugv_features.png` | DINOv3 PCA features | as above |
| `flow/` | the 4 flow-chart panels | sim images above; cost map from `results/20260930_costmap_heldout/costmaps_heldout.png` |

Caveats: the real ground crops are an approximate "ground just ahead" region — the D435 is not calibrated to the
patch grid, so the crop is not the exact 1.5 m patch. The yellow boxes on `flow/1_drone_view_patches.png` illustrate the
1.5 m grid ahead of the robot; they are not the exact dataset patch positions. Simulated smooth ground has Mz ≈ 0
(no rolling noise in the simulator). DINOv3 PCA colours are unsupervised features, not terrain predictions.
`patch_tokens.npy` / `cluster_labels.npy` are not committed (regenerate with the command above).
