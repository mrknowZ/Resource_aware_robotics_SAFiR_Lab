#!/usr/bin/env python3
"""Recompute pooled E5 RMSE from saved strict-S out-of-fold predictions."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "results/20261003_gimbal_experiment/e1_S"
OUT = Path(__file__).with_name("RECOMPUTED_E5.json")


def rmse(rows, key):
    return math.sqrt(sum((row[key] - row["target"]) ** 2 for row in rows) / len(rows))


def main():
    results = {}
    for view in ("drone", "front"):
        for label in ("Mz", "Momega"):
            folder = SRC / f"{view}_{label}"
            for model in ("resnet18", "dinov2", "dinov3"):
                pooled = []
                for fold in sorted(folder.glob("fold_*_test_*")):
                    by_patch = {}
                    for seed in range(3):
                        path = fold / f"{model}_s{seed}_ev/predictions.json"
                        for row in json.loads(path.read_text()):
                            by_patch.setdefault(row["patch_id"], []).append(row)
                    for patch, seeds in by_patch.items():
                        assert len(seeds) == 3, (fold, patch, len(seeds))
                        assert len({r["target"] for r in seeds}) == 1
                        assert len({r["constant"] for r in seeds}) == 1
                        pooled.append({"target": seeds[0]["target"],
                                       "constant": seeds[0]["constant"],
                                       "prediction": sum(r[model] for r in seeds) / 3})
                target_mean = sum(r["target"] for r in pooled) / len(pooled)
                results[f"{view}_{label}", model] = {
                    "n": len(pooled), "rmse": round(rmse(pooled, "prediction"), 6),
                    "constant_rmse": round(rmse(pooled, "constant"), 6),
                    "label_sd": round(math.sqrt(sum((r["target"] - target_mean) ** 2 for r in pooled) /
                                                len(pooled)), 6),
                    "mae": round(sum(abs(r["prediction"] - r["target"]) for r in pooled) /
                                 len(pooled), 6)}
    structured = {}
    for (condition, model), metrics in results.items():
        structured.setdefault(condition, {})[model] = metrics
    report = {"domain": "synthetic", "method": "pool saved strict S out-of-fold predictions; average 3 seeds per patch; RMSE on pooled patches", "results": structured}
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
