# 20261011_session_registration

**What:** s1 and s2 drives registered into the s3 odometry frames with the LiDAR (GPU search + ICP), and ground-level checks.

**Made by:** `scripts/field/register_sessions_lidar.py`, `check_registration_bev.py`, `refine_registration_paint.py`

**Open first:** `registration.json`, `registered_patches_s{1,2}.csv`

**Conclusion / status:** About ±1 m; paint refinement did not work (`registered_patches_s1_refined.csv` = LiDAR-only).

REAL Jackal data (session 3 = 7 Oct 2026; s1 = 26 Sep; s2 = 4 Oct). Context: `docs/plans/CLOSING_WORKPLAN_2026-10-11.md`.
