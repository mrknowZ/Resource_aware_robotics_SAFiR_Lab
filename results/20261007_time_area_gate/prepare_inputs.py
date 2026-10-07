#!/usr/bin/env python3
"""Copy existing trajectory labels and references into a frozen training input."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCES = [ROOT / "results/20261006_trajectory_test/labels_new/segments.csv",
           ROOT / "results/20261006_trajectory_captures_prep/labels_existing/segments.csv"]


def main():
    all_rows = []
    header = None
    for path in SOURCES:
        with path.open(newline="") as file:
            reader = csv.DictReader(file)
            if header is None:
                header = reader.fieldnames
            assert reader.fieldnames == header, path
            all_rows.extend(reader)
    with (OUT / "train_segments.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=header)
        writer.writeheader(); writer.writerows(all_rows)
    old = json.loads((ROOT / "results/20261006_trajectory_test/refs/refs.json").read_text())
    new = json.loads((OUT / "refs_seed4.json").read_text())
    assert not set(old) & set(new)
    old.update(new)
    (OUT / "refs_all.json").write_text(json.dumps(old, indent=2) + "\n")
    print(f"{len(all_rows)} existing training windows; {len(old)} reference drives including seed 4")


if __name__ == "__main__":
    main()
