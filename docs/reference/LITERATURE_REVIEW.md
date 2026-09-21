# Literature evidence for the active workstream

Updated 2026-09-16: the `literature/` folder (previously empty except a `.gitkeep`) now holds the actual review content this document used to just point at externally. Start at [`literature/README.md`](../literature/README.md) — it indexes each paper and records the specific system-design synthesis the user directed (UAV aerial imagery + a footprint-style label-diffusion mechanism + a shared DINO backbone, feeding the deferred resource-aware planning goal).

## Verified seed paper

Fortin et al., [UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation](https://arxiv.org/abs/2409.18253), arXiv:2409.18253, ICRA 2025 (submitted). Full notes: [`literature/fortin2025_uav_terrain_awareness.md`](../literature/fortin2025_uav_terrain_awareness.md). The method learns proprioceptive terrain labels from aligned imagery using ResNet18; it is not a DINO paper. Preserve that baseline when evaluating the proposed feature extension.

The detailed existing method notes are in [the reimplementation plan](../plans/reimpl_uav_terrain_awareness_PLAN.md). Their hardware/numeric settings are paper references, not automatically appropriate Jackal commands or parameters.

## Second design source

Jeon et al., [Follow the Footprints: Self-Supervised Traversability Estimation for Off-Road Vehicle Navigation based on Geometric and Visual Cues](https://arxiv.org/abs/2402.15363), arXiv:2402.15363, 2024. Full notes: [`literature/jeon2024_follow_the_footprints.md`](../literature/jeon2024_follow_the_footprints.md). Ground-only self-supervision via a driven-path footprint mask plus a random-walk label-diffusion step; adopted as a mechanism to propagate labels to undriven aerial patches, not as a replacement paper.

## DINOv2 / DINOv3

Both cited and pinned in [`literature/dinov2_dinov3.md`](../literature/dinov2_dinov3.md): Oquab et al., arXiv:2304.07193 (DINOv2); Siméoni et al., arXiv:2508.10104 (DINOv3, LVD-1689M, DINOv3 License — not Apache 2.0, verify terms before any use beyond this research).

## Pending review

Aerial terrain regression beyond Fortin et al., and site-separated evaluation methodology for off-road traversability datasets, remain unreviewed. Record citation/version, dataset/platform, backbone, split design, metrics, compute and limitations for anything added. No comprehensive novelty review is claimed here.

The [earlier exploration review scaffold](LITERATURE_REVIEW.md) remains historical context.
