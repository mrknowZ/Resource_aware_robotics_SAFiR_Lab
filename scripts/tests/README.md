# scripts/tests/ — research-integrity tests

Fixture-only tests of the guards that stop the evaluation and import code from producing a
plausible but wrong result. No research data is used and nothing is trained. These guards exist
because of the 2026-09-17 fabrication incident (see `AGENTS.md`, "Research Integrity").

| File | What it tests | Status |
|---|---|---|
| `test_research_integrity.py` | `scripts/loro_cv.py`: a failed child command keeps its log and stops the run; incomplete, duplicated, NaN or mismatched predictions are rejected; an existing fold folder is never overwritten; site leakage is rejected. `scripts/import_scripted_capture.py`: staging uses the explicit historical settings file; pose dropouts are reported without modifying the fixture; an unknown clock is not certified. Fixtures come from `ml.aerial_features.hercules_fixture`. | test (12 tests; pass) |
| `test_path_follow.py` | `scripts/path_follow.py` (pure pursuit) on a simulated unicycle: converges from an offset, follows an L-shape and a U-turn without skipping ahead, rejects bad input. Not an integrity guard; kept here with the other script tests. | test (4 tests; pass) |

## How to run

From the repository root (the test imports `scripts.loro_cv` as a package path):

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q scripts/tests
```

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` avoids a crash from ROS pytest plugins
(`docs/knowledge_base/tooling.md`). The audit ran it with system python3 (passes); it was re-run on
2026-09-25 together with `scripts/field/tests` and `scripts/aerial_demo/tests`: 36 passed.

## Inputs and outputs

Inputs: synthetic fixtures built in pytest's temporary folder. Outputs: none kept.

## Related

- [`../README.md`](../README.md) — index of all scripts.
- [`../../docs/audit/REPO_AUDIT_2026-09-25.md`](../../docs/audit/REPO_AUDIT_2026-09-25.md) — test results per folder.
- `AGENTS.md` — research-integrity rules.
