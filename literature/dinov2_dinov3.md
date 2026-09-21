# DINOv2 and DINOv3: Self-Supervised Visual Feature Backbones

**Status: implemented.** Both are in active use as frozen feature extractors — `ml/dinov2/features.py` and `scripts/dinov3_demo/extract_features.py`. This project fine-tunes neither; both are used strictly as frozen encoders per D-015 (`docs/status/DECISIONS.md`).

## DINOv2

**Citation:** Maxime Oquab, Timothée Darcet, Théo Moutakanni, Huy Vo, Marc Szafraniec, Vasil Khalidov, Pierre Fernandez, Daniel Haziza, Francisco Massa, Alaaeldin El-Nouby, Mahmoud Assran, Nicolas Ballas, Wojciech Galuba, Russell Howes, Po-Yao Huang, Shang-Wen Li, Ishan Misra, Michael Rabbat, Vasu Sharma, Gabriel Synnaeve, Hu Xu, Hervé Jégou, Julien Mairal, Patrick Labatut, Armand Joulin, Piotr Bojanowski. **"DINOv2: Learning Robust Visual Features without Supervision."** arXiv:2304.07193, 2023. Meta AI Research.

**Summary:** Shows that self-supervised pretraining, at sufficient data scale and with a carefully curated (deduplicated, diverse) dataset, produces "all-purpose visual features" that transfer across image and pixel-level tasks without fine-tuning — matching or beating weakly-supervised alternatives like OpenCLIP. Trained a 1B-parameter ViT and distilled it into the smaller ViT-S/B/L variants this project actually uses.

**In this project:** `ml/dinov2/features.py` loads `dinov2_vits14` (ViT-S/14, patch size 14) via `torch.hub` from a locally cloned `facebookresearch/dinov2` repo (commit `7764ea0f912e53c92e82eb78a2a1631e92725fc8`) and a cached checkpoint (SHA-256 `b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9`), frozen, extracting `x_norm_patchtokens` for spatial features. License: Apache 2.0.

## DINOv3

**Citation:** Oriane Siméoni, Huy V. Vo, Maximilian Seitzer, Federico Baldassarre, Maxime Oquab, Cijo Jose, Vasil Khalidov, Marc Szafraniec, Seungeun Yi, Michaël Ramamonjisoa, Francisco Massa, Daniel Haziza, Luca Wehrstedt, Jianyuan Wang, Timothée Darcet, Théo Moutakanni, Leonel Sentana, Claire Roberts, Andrea Vedaldi, Jamie Tolan, John Brandt, Camille Couprie, Julien Mairal, Hervé Jégou, Patrick Labatut, Piotr Bojanowski. **"DINOv3."** arXiv:2508.10104, 2025. Meta AI Research.

**Training dataset:** LVD-1689M — 1,689 million web images. License: DINOv3 License (custom, not Apache — verify terms before any deployment/redistribution beyond this research use).

**In this project:** `scripts/dinov3_demo/extract_features.py` loads `facebook/dinov3-vits16-pretrain-lvd1689m` (ViT-S/16, patch size 16) via the HuggingFace `transformers` library (`AutoModel.from_pretrained`), frozen. Config-confirmed: hidden size 384, 12 layers, 6 attention heads, 4 register tokens (excluded from spatial-token slicing via `model.config.num_register_tokens`, not a hardcoded assumption).

## Why compare both against ResNet18 (D-015)

Neither backbone was trained on aerial or off-road imagery specifically — both are general-purpose web-image encoders. Whether either transfers well to this project's out-of-distribution domain (nadir aerial photographs of off-road/campus terrain) is an open, testable question, not an assumption. Running DINOv2, DINOv3, and Fortin et al.'s ResNet18 baseline on the *same* patches, labels, and splits (per `docs/plans/PROJECT_PLAN.md` WP4) is how that question gets answered with evidence. A secondary open question is whether the newer, larger-scale DINOv3 actually outperforms DINOv2 on this specific domain, or whether the extra scale doesn't transfer — that comparison has not been run yet; only the frozen-extraction pipeline for each has been validated so far (see `docs/status/CURRENT_STATUS.md`'s "DINOv3 aerial demo" entry).

## Open items for a deeper review

- DINOv3's exact license terms (a bespoke "DINOv3 License," not Apache 2.0 like DINOv2) — read in full before any result leaves this research context.
- Whether DINOv3's larger patch size (16px vs. DINOv2's 14px) at the same input resolution materially changes the achievable spatial resolution of a terrain-cost map, given the aerial patch pipeline's own homography/pixel-footprint math (`ml/aerial_features/pipeline.py`).
- Fine-tuned vs. frozen comparison is explicitly out of scope for the first pass (`docs/plans/RESEARCH_SCOPE.md`) but is a natural follow-up once frozen results exist.
