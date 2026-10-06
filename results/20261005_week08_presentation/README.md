# Week-8 presentation (template: Ali_sher_Week_07.pptx)

**Versions** (each with a PDF preview; copies in `~/Desktop/ali/`):
- `Ali_sher_Week_08_v3.pptx` (2026-10-06, current) — 18 slides, one story with no repeats and 2 to 3 word bullets
  (user request): title → paper baseline → outline → simulation (setup, image to label, ResNet18, top view features,
  drone vs robot camera, which model is best) → planner check (UAV image → cost map + path → drive + measure, from
  `results/20260930_costmap_drive_test/`) → safer paths result → real world (Jackal, grass vs asphalt, robot camera)
  → planner simulation vs real (real column is a plan: Nav2 not built) → where we are (`v3/progress.png`) → what we
  will achieve → thanks. Built by `v3/fill_week08_v3.py` on an 18-slide template base (template title, agenda,
  content, real-world and thanks slides).
- `Ali_sher_Week_08_v2.pptx` (2026-10-06) — 28 slides: v1 + "Top view and features extracted from it" (slide 8)
  and "Which model maps best? Predicted vs measured" (slide 10).
- `Ali_sher_Week_08_v1.pptx` — 26 slides, the version before 2026-10-06 (git history keeps the earlier states).

v2 sources: `topview/` (`make_topview.py`: plain stitched top view, 0.05 m/px, and a 64 px per 1.5 m copy;
`features_patches.py`: DINOv3 mean-pooled features of 1.5 m patches every 0.75 m, PCA colours + 4 k-means groups,
unsupervised. A first try that fed the whole top view to DINOv3 at once gave colours that followed image position, not
ground type, and was discarded), `model_check/` (`make_pred_vs_measured.py`: strip means of the 09-30 held-out cost
maps, 3 seeds, vs the measured strip medians; map models use 5 m patches).

v1/v2 build: 26 / 28 slides built ON the Week-7 template: its own slides were duplicated
(skill `add_slide.py`), reordered, and only text, pictures and native tables were added (`fill_week08.py`); fonts,
colours, logos, bullet styles and layout are the template's. Copies: `~/Desktop/ali/`. No en/em dashes in slide text
(user request 2026-10-05).

Order: title → project idea from the paper only (paper Fig. 2 pipeline + paper facts; user request 2026-10-06) → how it works (flow chart, step 4 = obstacle-aware ResNet18 plan) →
simulation: annotated UAV + UGV views, same patch from both views, DINOv3 features → ResNet18 layer by layer (`make_resnet18_diagram.py`: shapes and weight counts measured from `ml/traversability/baseline.py::model` at the 256 px training input; settings from `scripts/paper_protocol_cv.py`) → path extraction with obstacles
(3 models) → planners (global Dijkstra, local pure pursuit) → model inputs/outputs table → real Jackal (separate):
ground crops, DINOv3 features → "Week 08 Report" agenda → drone map paths, front camera BEV, drone vs front, model
comparison table, gimbal fix, unseen field, battery, grass session, grass vs asphalt, surface vs slope → what is left
(summary + detail table) → thanks.

Sources of the new slides:
- `paper_fig/fortin2024_fig2_pipeline.png` (slide 2): Fig. 2 of the paper, image supplied by the user. `paper_fig/fortin2024_fig1.png` (not used now): Fig. 1 of Fortin et al. 2025, arXiv 2409.18253 (cropped at 300 dpi from the arXiv
  PDF; the PDF itself is not committed).
- `plans/`: `run_plans.sh` re-runs `scripts/plan_drive_paths.py` (obstacle layer from the survey depth, inflated 1.5 m;
  fence; Dijkstra, cost = length × (0.1 + predicted Mz)) on the held-out-track maps of ResNet18, DINOv2, DINOv3
  (seed 0). The DINOv2 run reproduces `results/20260930_costmap_drive_test/plan_dinov2_s0` exactly (planned 42.18 m).
  Planned: ResNet18 40.91 m, DINOv2 42.18 m, DINOv3 42.18 m; straight 33.5 m; 0 m of rock/gravel and 0 blocked cells
  crossed by any planned path. The earlier flow-chart/path images (`costmaps_heldout.png`) had no obstacle layer.
- `ugv_samples/sim/annotated_{uav,ugv}_view.png` (`make_annotated_views.py`): the dataset's own 1.5 m patches
  (non-overlapping subset) of run pgD_run02 drawn with each frame's import-manifest homography; labels = measured Mz.
- Planner facts: `scripts/plan_drive_paths.py`, `scripts/path_follow.py`, cell 0.25 m (`costmap.npz` grid),
  lookahead 3 m (`results/20260930_costmap_drive_test/final.sh`). Nav2 is not used.
- BEV: `results/20261001_bev_vs_drone/RESULTS.md` and `check_same_patch_front_vs_drone.png`.
- Model comparison: `results/20261003_gimbal_experiment/e1_{P,S}/table1/TABLE1.md` (Mz, drone, whole rows),
  `results/20260930_costmap_heldout/RESULTS.md` (map RMSE, mean of seeds 0–2), `plans/` (paths). "Same site: ResNet18
  lowest" = its RMSE-minus-constant CI does not overlap the DINO ones (not a paired test); new-site values overlap.
- Inputs/outputs table: `docs/field/PAPER_INPUTS_OUTPUTS.md`; "Real Jackal now" column from
  `results/20261004_jackal_s1_s2_labels/` (what the label CSVs contain).
- What is left: `docs/reports/WEEKLY_RECORD_2026-09-29_to_2026-10-04.md` §6.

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
