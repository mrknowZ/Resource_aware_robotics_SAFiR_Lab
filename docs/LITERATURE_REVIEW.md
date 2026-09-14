# Literature evidence for the active workstream

## Verified seed paper

Fortin et al., [UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation](https://arxiv.org/html/2409.18253v2), arXiv:2409.18253v2. Method sections III–IV inspected on 2026-09-14. The method learns proprioceptive terrain labels from aligned imagery using ResNet18; it is not a DINO paper. Preserve that baseline when evaluating the proposed feature extension.

The detailed existing method notes are in [the reimplementation plan](reimpl_uav_terrain_awareness_PLAN.md). Their hardware/numeric settings are paper references, not automatically appropriate Jackal commands or parameters.

## Pending review

Before claiming novelty, review primary sources for DINOv2, aerial terrain regression, self-supervised proprioceptive labels and site-separated evaluation. Record citation/version, dataset/platform, backbone, split design, metrics, compute and limitations. No comprehensive novelty review is claimed here. Pin the selected DINO implementation/checkpoint and its license before use.

The [earlier exploration review scaffold](archive/pre_dino_alignment_20260914/LITERATURE_REVIEW.md) remains historical context.
