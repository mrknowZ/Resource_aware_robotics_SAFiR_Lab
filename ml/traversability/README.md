# ResNet18 and constant baseline

Implemented/tested software preparation for M3. No research training/evaluation has been completed on real or validated simulated terrain.

The model uses torchvision ResNet18 with a three-linear-layer regression head (512→256→64→1, ReLU hidden activations, sigmoid output). Train a separate model per metric. Hidden widths, Adam/MSE, random initialization default, single-view selection, site holdout and exact per-image normalization are explicit implementation choices; the paper does not specify every such detail. Optional pretrained weights are accepted only as an explicit local ResNet18 classification state_dict, loaded before replacing the head; record its source/license. No weights download happens automatically.

Images are RGB, bilinear resized and min-max normalized per image. Labels are min-max scaled using training samples only. The constant baseline is the training-label mean. Predictions and errors are converted back to label units; out-of-training-range test targets remain unclipped and counted. Model selection uses validation only; held-out test evaluation is a separate command.

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m ml.traversability.baseline train /path/dataset.json /path/new_Mz_run --metric Mz --epochs 5 --batch-size 16 --lr 0.00005 --pixels 256 --seed 42 --device cpu
env -u PYTHONPATH .venv-terrain/bin/python -m ml.traversability.baseline evaluate /path/dataset.json /path/new_Mz_evaluation --checkpoint /path/new_Mz_run/best.pt --device cpu
```

Repeat with `--metric Momega`. The defaults are a bounded pilot, not a reproduced final training schedule. After the pilot, preregister duration, batch size and multiple seeds; do not inspect test results to choose hyperparameters. `--device cuda` is supported for authorized runs. For deterministic CUDA execution set `CUBLAS_WORKSPACE_CONFIG=:4096:8` before starting. No driver/CUDA changes are required. `--allow-fixture` enables software tests only and marks evaluation `fixture_only`.

Outputs include config/environment/Git provenance, training-only label normalization, best checkpoint, epoch history, validation SVG, per-patch predictions, aggregate and terrain/site RMSE/MAE, wall/CPU/RAM/GPU-memory measurements and inference timing including data loading. Checkpoints are ignored by Git. A single-seed result is explicitly preliminary. Temperature and unmeasured resource quantities are marked unavailable.

See `docs/status/M1_M3_EXECUTION.md` for paper verification, current blockers, environment and exact verified smoke commands.
