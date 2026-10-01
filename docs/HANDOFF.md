# Handoff — 2026-10-01 (morning UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Drone vs front-camera BEV, identical samples (simulation).** Both views learn (36–49 % below the constant). Training
  track: front better for ResNet18/DINOv3 (−0.052 / −0.047); held-out (rearranged) track: drone +6–12 %, not significant;
  with drone frames registered ≤ 1 m (post-hoc sensitivity), drone significantly better for ResNet18 (+11.6 %) and DINOv2
  (+18.1 %). Front advantage sits at strip boundaries and does not transfer. Evidence: `results/20261001_bev_vs_drone/RESULTS.md`,
  every step in its `WORKLOG.md`.
- **Cost-map drive test (simulation):** planned path 95 % less measured vibration than the straight path
  (`results/20260930_costmap_drive_test/RESULTS.md`); cost maps `results/20260930_costmap_heldout/`.
- **Drone tools fixed:** `rae drone up` lifts the landed drone on RA01; `Rig.place` closes the last metres with velocity
  commands (27/27 placements since). Knowledge base `simulator.md`, `capture.md`.
- Earlier results unchanged (positive control, Mω, outdoor session 1 committed files only).

## Changed (commits today, not pushed)
- 4d50733 drone tools · 85fddb9 front-camera logging + BEV module · 8fca673 captures + paired datasets (`--patch-m`,
  `--spacing-m`, importer `--imu-from-motion`, `build_front_dataset.py`, `pair_view_datasets.py`) · a82504d session-2
  protocol + `compare_views.py` · this page's commit: BEV results, knowledge base, indexes.
- Simulator settings: Husky `front_center` camera pitched −20° (backup `~/Documents/AirSim/settings.json.bak_20261001_before_bev`).

## Running or left open
- Nothing running: simulator stopped, training finished 07:44:57 UTC, no scheduled jobs.
- Long jobs must be started detached (`setsid nohup … &`): session background tasks are killed after ~30 min
  (`docs/knowledge_base/tooling.md`).
- Uncommitted by choice: the two presentations, `results/20260928_outdoor_s1_overview/`, `results/20260929_rural_australia_figures/`.

## Open blockers / decisions for the user
1. **Session 2 (real Jackal)** — protocol ready: `docs/plans/JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md`. Before it:
   check whether the **GQ7** is physically fitted (≥ 100 Hz IMU, RTK); free the **field laptop** (139 GB of screencasts;
   recommended: record to an external SSD ≥ 500 GB, ext4/exFAT); apply the TF fix and the camera entry; the field config
   `label_band_hz` is still [1, 30] (change to [1, 20] needs the user's OK).
2. **Desktop disk** 87 GB free (96 %): PlantCLEF 743 GB and Forillon 188 GB are other projects; Trash 60 GB, pip cache 18 GB
   (user decides; nothing deleted).
3. `gh` not installed (outdoor session 1 release not reproduced locally).

## Next gate
- Real data: session 2 on the Jackal (the simulation cannot settle the drone-vs-ground question; the real ground camera's
  calibration error must be measured too).
- Optional in simulation: repeat the view comparison with an equal registration error for both views, or a lower drone
  error (hover instead of glide), and with Mω.
