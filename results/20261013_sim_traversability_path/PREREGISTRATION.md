# Drive test of the traversability path — fixed BEFORE any drive (2026-10-13T04:25Z)

SIMULATION ONLY (HERCULES RA01, Husky, field E rebuilt identically: `field_E_rebuild/`, 2067 objects, placements
byte-identical to `../20261002_paper_completion/e4_fig5/field_E/layout_objects.json`).
Drives: (baseline, traversability) x 3 alternating, same controller as E4 (pure pursuit, steer kp 3.0, look-ahead
3 m, 0.9 m/s, drone 20 m), `run_drive_test.sh`. Analysis: same 3 m windows as E4 (`scripts/analyze_drive_test.py`
settings of `../20261002_paper_completion/e4_fig5/`).

Pass rules (all three needed):
1. Every drive passes the capture gates and is not stuck.
2. Traversability path vs the baseline of the same round: measured Mz x m AND Momega x m each < 50 % in every round.
3. Traversability path (mean of 3) within 10 % of the best measured single-metric path from E4 on both metrics:
   Mz x m <= 1.10 x 0.043 = 0.0473 and Momega x m <= 1.10 x 0.465 = 0.512 (E4 Momega path; values from E4_REPORT.md).
   Rule 3 compares with drives from 2 Oct (another simulator session): a FAIL by a small margin is reported as such.

## Amendment (04:29Z, before any drive was analysed) — user: "I only need the traversable path"
Drives changed to 3 traversability drives only (run 2 already driving, then 2 more); the remaining baseline drives are
cancelled. Rule 2 now compares each traversability drive with the mean of the 4 recorded baseline drives on field E
(E4: 18.63 / 24.51 / 18.95 Mz·m and 5.58 / 6.37 / 5.59 Momega·m; plus today's run 1), not a same-round baseline.
Rules 1 and 3 unchanged.
