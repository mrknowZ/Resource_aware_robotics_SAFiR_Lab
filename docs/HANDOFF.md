# HANDOFF — 2026-10-12

**Plan:** `docs/plans/CLOSING_WORKPLAN_2026-10-11.md` (living checklist, items 2.5–2.8 added today). Deadline 23 Oct.
Robot facts: `docs/field/JACKAL_REFERENCE.md`. Paper check: `docs/paper/PAPER_LINE_BY_LINE_CHECK_2026-10-11.md`.

## Verified today (evidence)
- Battery energy per driven path (paper Mp): battery vs motor r = 0.998; asphalt 48–94, grass 95–139 J/m.
  `results/20261012_battery_energy/`. Mp training: per patch no skill (1 Hz battery), per path 3–9 % error.
  `results/20261012_battery_mp_training/`.
- DINO appearance clusters within a surface (Addendum K): FAIL. `results/20261012_dino_token_clusters/`.
- Whole-frame DINOv2 (Addendum L): preregistered ridge not better; post-hoc paper head beats crops (s3 0.157 vs
  0.207) and surface within s3; gain = surroundings (leak controls). `results/20261012_dino_whole_frame/`.
- Own dataset from raw drone + front images (Addendum M): within s3 front image wins Mz (partly place
  recognition, sky control); new field R1 → R2: nothing predicts Mz; drone best for Mω (0.035 vs front 0.061,
  surface 0.071, PASS). `results/20261012_raw_image_dataset/`, data in `datasets/20261012_raw_image_dataset/`.
- Safety-hardening work of another session committed (363 tests pass with the documented commands).

## Deliverables for Tuesday 13 Oct
- Slides (19): https://claude.ai/artifact/DTqkuxd44AZyVQwoaqxZ2C (private until shared).
- Short report (Claude Docs): https://claude.ai/code/artifact/1d6fc7c2-738c-4c4a-95b1-3ccb653084eb

## Open
- Field day (go/no-go by 15 Oct): new site, survey flight, route with a road/grass choice, chessboard, battery %.
- JAFAR comparison on the whole-frame pipeline (user's next request).
- Relabel the energy panel of `results/20261010_s3_deployment/fig_routes_r1.png` (motor energy, not Mp).
- `nvidia-smi` driver/library mismatch (PyTorch CUDA works); a reboot fixes it. Not touched.
- Final report, paper draft, handover by 23 Oct.
