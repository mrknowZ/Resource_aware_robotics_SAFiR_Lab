# Follow the Footprints: Self-Supervised Traversability Estimation for Off-Road Vehicle Navigation based on Geometric and Visual Cues

**Status: adopted as a design source, not the target paper.** Per the user's explicit direction (2026-09-16 conversation), this paper's footprint-supervision mechanism is being combined with Fortin et al.'s UAV aerial-prior idea and a DINO backbone into this project's actual system design. It does not replace `fortin2025_uav_terrain_awareness.md` as the reproduction target.

## Citation

Yurim Jeon, E In Son, Seung-Woo Seo (Seoul National University). **"Follow the Footprints: Self-Supervised Traversability Estimation for Off-Road Vehicle Navigation based on Geometric and Visual Cues."** arXiv:2402.15363, 23 Feb 2024. Code: https://github.com/yurimjeon1892/FtFoot

## Method summary

Ground-only — no aerial/UAV component. An RGB-D image from the vehicle's own forward-facing camera feeds two stages:

1. **Guide Filter Network (GFN).** An extraction network first regresses a per-pixel surface-normal image from the RGB-D input (a geometric cue). A fusion network then combines that surface-normal (geometric) map with the original RGB (visual) map through a novel **guide filter layer**: a dynamic, per-pixel filter whose weights are conditioned on both a "guidance" image (geometric) and a "convolve" image (visual), decomposed into a spatially-variant filter and a content-dependent filter (Eq. 1–2 in the paper) to keep the parameter count tractable. This is the paper's core architectural contribution — a standard convolution applies the same filter everywhere; a guide filter layer varies its filter per location and per content, which the authors argue is needed because traversability depends on *interactions* between slope and semantics (e.g. a steep slope is non-traversable, but a steep slope of soft reeds may not be).

2. **Footprint Supervision Module (FSM).** Self-supervision label source: the vehicle's own **driven path** ("footprint"), projected onto the image plane as a binary traversed/not-traversed mask — a *partial* annotation of the true traversable space (only the exact pixels the wheels crossed are labeled positive). A random-walk operation (`F' = αAF + F`, with affinity `A = softmax(FᵀF)`) diffuses that sparse footprint label to visually/geometrically similar neighboring pixels, producing a dense traversability map from a partial one. Training combines a self-supervised consistency loss (predictions must agree under horizontal flip/translation) with a cross-entropy loss against the footprint mask (positive-label weight 1.0, negative-label weight 0.1, since unvisited pixels are not necessarily non-traversable).

**Evaluated on:** RELLIS-3D (Clearpath Warthog UGV, real off-road terrain) and ORFD (a car, woodland/farmland/grassland, multiple weather/lighting conditions). Outperforms WayFAST, BEVNet, GANav, and Agishev et al. on path-planning success rate and safety (Table I), and is competitive with the fully-supervised OFF-Net on freespace detection (Table II) while being self-supervised.

## Why it matters here

Two properties make it a good complement to Fortin et al. rather than a competing replacement:

- **A genuinely different self-supervision signal.** Fortin et al. label aerial patches with a *continuous* physical cost (Mz/Momega from the IMU). Jeon et al. label ground-view pixels with a *binary* traversed/not-traversed mask from odometry alone, then rely on a learned diffusion step to fill in the rest. The diffusion mechanism is directly relevant to a real gap in this project's own aerial pipeline: an aerial patch is only labeled where the ground vehicle *actually drove* under it (see `ml/aerial_features/pipeline.py`'s strict per-patch labeling) — a footprint-style random-walk propagation is one credible way to extend coverage to nearby unvisited aerial patches instead of leaving them permanently unlabeled.
- **Fusion of geometric and visual cues at the pixel level.** This project currently uses DINO's visual features alone. The guide-filter idea — conditioning a feature extractor's filters on both geometry (surface normal / depth) and appearance — is a candidate way to fuse the UGV's own depth camera with DINO's visual features, rather than treating them as entirely separate modalities.

## Explicit differences from Fortin et al. (do not conflate)

| | Fortin et al. | Jeon et al. |
|---|---|---|
| Imagery source | UAV nadir aerial | UGV's own onboard RGB-D |
| Sees "beyond the horizon"? | Yes — terrain not yet reached | No — current onboard view only |
| Label signal | Continuous IMU vibration/bumpiness | Binary driven-path mask |
| Label coverage mechanism | Direct temporal/spatial alignment | Learned random-walk diffusion from sparse mask |
| Core architecture | ResNet18 regression | Guide filter layer (geometric+visual fusion) + FSM |
| Output | Terrain-cost map for un-driven ground | Dense traversability map for the current view |

## Open items for a deeper review

- The guide filter layer's exact parameter count and compute cost, to judge whether it's practical alongside a frozen DINO backbone on this project's hardware.
- Whether the random-walk diffusion (Eq. 3) generalizes cleanly from dense ground-view pixels to the much sparser, larger-baseline aerial patch grid this project uses (14×14 patches per image, versus per-pixel in the original paper).
- RELLIS-3D and ORFD are both real-world field datasets; no simulation (HERCULES/Cesium-equivalent) counterpart is used or discussed in this paper.
