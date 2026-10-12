# Code health audit — 2026-10-11

Open [REPORT.md](REPORT.md), then [FINDINGS.md](FINDINGS.md) and [REGRESSION_MATRIX.md](REGRESSION_MATRIX.md).

Baseline HEAD: 146e71fc95bbb950a184d45264e01b7d46e78ea5. Overall PARTIAL; 406 final tests pass, 2 skip. No commit/push.

All tmp_* folders are explicitly synthetic pytest fixture evidence, not research datasets; retain failed attempts. check_golden.py and check_planner.py read existing real artifacts and write only this audit folder. golden_before/after contain 88 reference hashes and numeric comparisons.

Graphify final freshness: CURRENT, 299 source hashes. git diff --check passed. No audit processes left running.
