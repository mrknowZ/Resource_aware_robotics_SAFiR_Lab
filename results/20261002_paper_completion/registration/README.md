# W5 — tilt-aware drone registration (paper completion, simulation)

Step record: `../WORKLOG.md`, section "W5". Knowledge base: `docs/knowledge_base/data_pipeline.md`
("Drone camera is body-fixed ...").

- `validation_table.md` / `validation_summary.json` — level vs tilt-aware projection, same frames, Husky bumper as an
  independent fiducial (never used to build a projection); gimbal test; time-alignment scan (diagnostic only).
- `tiltcheck_<dataset>.json` — per-frame records (`scripts/drone_tilt_registration_check.py <dataset> --out .`).
- `cdf_level_vs_tilt.png`, `error_vs_tilt_and_time.png` — plots (`aggregate_tiltcheck.py`, .venv-terrain).
- `build_w5.sh` — dataset recipe (`regA_tilt | loc_tilt A|C|D_r7 | locD_r7_level | merge`); logs in `logs/`,
  pipeline step logs in `builds/`, robot-in-patch checks of the new drone builds in `robot_check/`.
- `control_clock_D_r7.json`, `bev_height_check_locD_r7.json`, `mpsim_profile_locD_r7.json` — W2's checks re-run for
  Location D with the 3 replacement runs (7 runs).

Datasets (all `datasets/`, simulation, `domain: synthetic`):
- tilt-aware (`--drone-projection tilt --drone-ground husky_track`): `20261002_paper_regA_{seed0,heldout}_drone_p15w2_tiltreg`
  (+`_clean`), `20261002_paper_regA_pair_{drone,front}_{seed0,heldout,all}_tiltreg` (front unchanged, re-paired).
- Location D, 7 runs (01 02 04 05 + replacements 09 10 11), level projection: `20261002_paper_locD_r7_*`
  (drone_p15w2, _clean, front_p15w2_raw, pair_{drone,front}, front_dist1to10, _byview, strict INVALID record).
- NOT built (paused 2026-10-02): `loc{A,C,D_r7}_*_tiltreg`, merged `20261002_paper_pair_*_ACD_r7*`. See WORKLOG.
