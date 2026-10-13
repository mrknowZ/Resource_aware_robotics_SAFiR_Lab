# Implementation validation — 2026-10-12

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest scripts/tests/test_jackal_patch_study.py ml/terrain_costs/test_labels.py scripts/tests/test_paper_protocol_cv.py -q`: 49 passed.
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest scripts/tests/test_jackal_patch_study.py scripts/field/tests -q`: 62 passed (overlaps the first command; do not sum counts).
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest scripts/tests/test_safety_data_boundaries.py -q`: 17 passed.
- Synthetic tests are explicitly fixtures, never research evidence. They check exact sensor endpoints under changing speed, gap/missing-data rejection, Nyquist refusal, GPU/reference label agreement, spatial/source-frame separation, and the same-polygon perspective mask.
- `python3 -m py_compile` passed for changed label builders, image readers and the study runner; `bash -n tools/rae` passed.
- Real raw-image sensitivity reproduced the historical labels within 0.000005 rounding error, then measured corrected endpoint differences on 523 recorded points; see `window_sensitivity/RESULTS.md`.
- Real study data: 214 common locations, 122 train / 39 val / 14 spatial test / 39 R2 test. Smallest within-R1 cross-split centre separation 5.70 m. Source frames do not cross splits. No label synthesis.
- Crop montage inspected before training. No independent ground-checkpoint proof of 10 cm front registration; results remain exploratory.
- GPU: RTX PRO 6000 Blackwell; PyTorch CUDA 2.10.0+cu128. Logs show xFormers unavailable for DINOv2, but no CPU fallback; feature tensors and training use CUDA.
- Initial 162 fits preserved. Before test-score inspection, all 108 DINO fits had their best validation epoch at the 60-epoch boundary. The separate 600-epoch frozen-head extension is selected by validation only, with its own manifest, fit histories and checkpoints. This is a validation-guided protocol amendment, not an original preregistered budget.
- Preparation/training outputs refuse replacement. Checkpoints are under `models/20261012_jackal_patch_repair_v1/`; dataset and images under `datasets/20261012_jackal_patch_repair_v1/`.
- Final completion: 162/162 initial and 108/108 extended fits. No errors or CPU-fallback warnings found in training logs. All 162 selected fits passed report seed, finite-prediction and test-index identity checks.
- Final runner compile and shell syntax passed; study fixture suite rerun: 10 passed. Graph refreshed and checked current: 329 sources. Actual prediction variance/correlation inspected; see ASSESSMENT.md.
