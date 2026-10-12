# 20261012_paper_fig5_planning

**What:** our DINOv2 terrain model (trained on the Jackal's session-3 raw-image dataset) planning routes on the
PAPER's own Fig. 5 drone image (Fortin et al. 2025; extracted from the PDF, `experiments/20261012_paper_fig5_image/`).
One route per metric (vibration Mz, bumpiness Mω, motor energy — not the paper's battery Mp) plus the shortest.

**Made by:** `scripts/field/plan_from_drone_image.py` (also the planner for the field day's single survey photo).
Start = left end of the road on grass (as in the paper's figure), goal = upper-right end of the road (pixels
222,1974 → 2393,99). Scale not given by the paper: ≈ 1.5 cm/px estimated from a person on the road (±30 %); runs at
1.2, 1.5 and 2.0 cm/px.

**Open first:** `known_1.50cm.png` (what the model recognises), `routes_forced_0.015.png` (Fig. 5 style).

**Result:**
- **The model recognises only 22 % of the paper's image** (13–14 % at the other scales): mostly some grass. The
  forest gravel road and tall vegetation look unlike anything the Jackal drove on campus → "unknown". With unknown
  ground forbidden, no route exists from start to goal.
- **Forced** (unknown ground allowed, untrustworthy there): the bumpiness and energy routes follow the gravel road, as
  the paper's routes do, and the grass/bush side is predicted costlier — the paper's pattern. The vibration route runs
  along the bush edge (wrong: the Jackal never drove tall vegetation).
- Route lengths at 1.5 cm/px: shortest 45.6 m, Mz 51.2 m, Mω 50.5 m, energy 48.1 m (they scale with the assumed scale).

**Meaning:** the planner works end to end on a single drone image; the model needs training data from the kind of
ground it will be used on. On the field day, include the surfaces of the test site in the training drives.

## Proof the routes are computed, not copied (`proof/`, 2026-10-12)
- The input (`experiments/20261012_paper_fig5_image/fortin2025_fig5_drone_mosaic.jpg`) has no paths drawn in it; the
  paper's paths exist only on the PDF page (`proof/PROOF_routes_are_computed.png`, panel 2).
- Labels shuffled (model knows nothing; seeds 1, 2): the routes move to the grass, 3.4–8.7 m on average from our routes
  (`proof/PROOF.md`). Different start/goal points give different routes (`proof/routes_other_endpoints_*.png`).
- Reproduce: `plan_from_drone_image.py ... --ignore-unknown [--shuffle-labels 1]`.
