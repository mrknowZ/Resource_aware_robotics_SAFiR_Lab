# models/ — model weights

Pretrained weights the pipeline loads, and (by project rule) trained weights worth keeping. Weights are never
committed to git: `*.pt`, `*.pth` and `*.onnx` are git-ignored (`.gitignore`), so everything here is local to
this machine.

## Contents

| File | What it is | Used by |
|---|---|---|
| `pretrained/resnet18_imagenet1k_v1.pth` | ResNet18 ImageNet-1k weights (46,837,579 bytes), sha256 `00e583c4b35a6b6713aedaa8d6760416a2e2d43620d15adce8bec3e2377c0267` (checked 2026-09-25) | `scripts/loro_cv.py --resnet-weights models/pretrained/resnet18_imagenet1k_v1.pth` → the "ResNet18, ImageNet init" rows of `results/20260924_cesium10_eval/`, `results/20260924_round2_eval_by_run/`, `results/20260924_round2_eval_by_area/` (each `protocol.json` records this path and hash) |

Where the file came from is not documented (unverified). Its sha256 does not start with `f37072fd`, the hash
prefix in the file name torchvision publishes for these weights (`resnet18-f37072fd.pth`), so it is probably a
re-saved copy of that state dict rather than the downloaded file itself (unverified). Earlier comparisons
(2026-09-20/21) used a **randomly initialised** ResNet18 because no pretrained weights were cached then.

## Weights that are not here

- **DINOv2 ViT-S/14**: repository clone and checkpoint under `~/.cache/aerial_demo/` (`dinov2/`,
  `dinov2_vits14_pretrain.pth`); `ml/dinov2/features.py` refuses weights whose sha256 differs from its pinned
  `WEIGHTS_SHA256`. Never downloaded at call time.
- **DINOv3 ViT-S/16**: `facebook/dinov3-vits16-pretrain-lvd1689m`, loaded with `transformers`
  `AutoModel.from_pretrained` from the Hugging Face cache (`ml/dinov3/features.py`: "never downloads over the
  network at call time if cached").
- **Trained checkpoints** (`best.pt`) of every evaluation stay where the trainers wrote them, inside
  `results/<run>/fold_*/<model>_s<seed>_tr/` or `results/<run>/<model>_*_train/`. They are local only and are
  not copied here.

## Related

`results/README.md` (evaluation layout), `docs/CODEBASE_MAP.md` (pipeline), `ml/traversability/baseline.py`
(ResNet18 trainer), `ml/dinov2/`, `ml/dinov3/` (frozen-feature regressors).
