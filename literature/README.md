# Literature

This folder was empty (only a `.gitkeep`) until 2026-09-16. It now holds working notes on the papers this project actually draws on, each in its own file. `docs/reference/LITERATURE_REVIEW.md` remains the short pointer document; these files are the actual review content it called for but never contained.

- [`fortin2025_uav_terrain_awareness.md`](fortin2025_uav_terrain_awareness.md) — notes on the primary target paper (arXiv:2409.18253), full text at `UAV-assited-paper.pdf` in this folder. UAV aerial imagery + UGV proprioceptive self-supervision, predicting terrain cost for ground not yet driven. Exact method details (patch geometry, ArUco correspondence, training hyperparameters) are extracted directly from the PDF, not secondhand.
- [`jeon2024_follow_the_footprints.md`](jeon2024_follow_the_footprints.md) — notes on a second design source (arXiv:2402.15363), full text at `2402.15363v1.pdf` in this folder, adopted per the user's direction. Ground-only self-supervised traversability via a footprint (driven-path) mask and a learned random-walk label-diffusion step.
- [`dinov2_dinov3.md`](dinov2_dinov3.md) — the two frozen visual backbones in active use (arXiv:2304.07193, arXiv:2508.10104), and why both are being compared rather than picking one on assumption.
- `1.png` — the DINO(ViT)-on-aerial-tiles feature-map diagram referenced in conversation; source publication not yet identified. Same conceptual architecture as this project's own pipeline (frozen ViT → patch embeddings → per-location prediction heads → spatial feature maps), just drawn at a larger geographic-tiling scale. Add its citation here once known.

## The system direction these combine into

Per the user's explicit direction (2026-09-16 conversation), this project is not implementing Fortin et al. verbatim, and it is not switching to Jeon et al. instead. It is combining specific mechanisms from both around a shared DINO backbone:

1. **UAV captures aerial imagery ahead of the UGV** (Fortin et al.'s core idea) — the aerial view depicts terrain the ground vehicle has not yet reached, which is the property that lets a plan account for terrain "beyond the horizon" of the UGV's own onboard sensors.
2. **DINOv2/DINOv3 extract spatial features from that imagery** (already implemented but tested on synthetic fixture data only, `ml/dinov2/`, `ml/dinov3/`) — a frozen backbone instead of training a ResNet18 from scratch, because labeled aerial-terrain data is the actual bottleneck on this project (see the DINO file above for why that trade matters here specifically). DINOv3 now structurally mirrors DINOv2 but is still fixture-only until WI-5's DINOv3 leg actually runs on real data.
3. **The UGV's own traversal experience supplies labels**, using Fortin et al.'s continuous IMU-derived Mz/Momega cost where the UGV has directly driven a patch, and — the new piece — Jeon et al.'s **footprint-diffusion mechanism** to propagate labels from driven aerial patches to nearby *undriven* ones, rather than leaving every unvisited patch permanently unlabeled. This is the concrete mechanism that lets the system produce a usable cost estimate for ground the UGV hasn't crossed, which a direct patch-to-IMU pairing alone cannot do. (Note: this diffusion mechanism requires the real HERCULES dataset schema to exist before it can be designed concretely.)
4. **Resource-awareness** is the deferred downstream consumer of that cost map (`AGENTS.md`'s broader roadmap: `resource_monitor`, `energy_model`, `resource_aware_planner`) — once a terrain-cost-beyond-the-horizon map exists, a planner can weigh route options against the vehicle's remaining energy/compute budget, not just distance. No resource-aware planning code exists yet; this is the reason the aerial-prior-plus-diffusion work matters to that eventual goal, not a claim that it is built.

## What this does not change

- `docs/plans/RESEARCH_SCOPE.md`'s near-term deliverable (WP1–WP6: data readiness → labeled patches → ResNet18 baseline → DINOv2/DINOv3 comparison → cost maps → approved field evaluation) is unchanged. The footprint-diffusion idea is additive to WP2 (aligned dataset / label coverage), not a replacement for any existing work package.
- No footprint-diffusion code has been written yet. This folder documents the design source and rationale; implementing it is separate, future work.
- Fortin et al. remains the paper being reproduced. Jeon et al. is cited and its mechanism is being adapted, not reproduced as its own separate system.

## Pending review (carried over from `docs/reference/LITERATURE_REVIEW.md`)

Aerial terrain regression literature beyond Fortin et al., and site-separated evaluation methodology for off-road traversability datasets, have not been reviewed. Add files here following the same format (citation, method summary, why-it-matters-here, explicit differences, open items) rather than a single running list.

## Added 2026-09-25

Status update to point 2 above: DINOv2 and DINOv3 are no longer fixture-only. Both were run, next to
ResNet18 and a colour-only ridge baseline, in leave-one-run-out and leave-one-area-out evaluations on
simulated HERCULES/Cesium data (2026-09-21 to 2026-09-24). **All results are null**: no model beats a
constant predictor, because in that simulator the vibration does not depend on what the ground looks like
([`docs/status/PROJECT_STATUS_2026-09-24.md`](../docs/status/PROJECT_STATUS_2026-09-24.md)). Nothing is yet known
about DINO features on real terrain. The footprint-diffusion idea (point 3) is still not implemented.

A dataset request to the Fortin et al. authors is drafted in [`docs/outreach/`](../docs/outreach/README.md) (not sent).
