# 20261012_backbone_comparison

**What:** Addendum N — ResNet18 vs DINOv2 vs DINOv3 in EVERY test (27 rows): patches (ResNet18 fine-tuned, paper),
steady labels, drone map on other days, paired drone/front patches (Table I), battery energy per path, appearance
clusters, whole drone frame and our own raw-image dataset (all three frozen + the same paper head; ResNet18 = ImageNet
layer3 features). Whole-image rows are recomputed on identical points/folds with paired bootstrap CIs between models.

**Made by:** `run_all.sh` (new DINOv3 / ResNet18 runs: `results/20261012_whole_frame_{dinov3,resnet18}/`,
`results/20261012_raw_image_dataset_{dinov3,resnet18}/`, clusters rerun) and `scripts/field/backbone_comparison.py`.

**Open first:** `COMPARISON.md`, `comparison.png`.

**Result:** no backbone wins everywhere. Lowest error: ResNet18 in 12 rows, DINOv2 11, DINOv3 4 (of 27). Proven best
with paired CIs: DINOv2 2 rows (whole frame bumpiness; front image vibration within s3), ResNet18 1 (new-field vibration
from the drone — but still worse than guessing 0.179), DINOv3 0 (of 10). Most differences between models are within
a few percent and inside the uncertainty. ResNet18 is strongest on patches; DINOv2 is strongest with whole images and
battery energy per path. The method (whole image vs patch) matters more than the backbone.
