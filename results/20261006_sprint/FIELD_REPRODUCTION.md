# Jackal two-session raw-data rerun — 2026-10-06

The branch `field/jackal-s1-s2-labels-20261004` at `33dafd6` was checked out in a **detached temporary worktree**. Its `results/20261004_jackal_s1_s2_labels/run_all.sh` was run with the existing verified raw releases under the main checkout's `datasets/field/` (linked read-only as input). The active main checkout and physical robot were untouched. Python: `/home/holetown/ros2_env/bin/python3`.

The command exited 0. Session 1 produced 1,427 1.5 m patches and 187 2.5 m segments, with idle power 62.57 W. Session 2 produced 1,241 patches and 163 segments, with idle power 60.09 W. The regenerated two patch CSVs, two segment CSVs, and `grass_vs_asphalt.json` were **byte-identical** to their tracked versions on that branch (`git show HEAD:<path>` byte comparison). The grass-out minus asphalt Mz median difference remained +0.33; motor energy difference +79.435 J per 2.5 m segment in the branch's grouped comparison.

The rerun establishes deterministic processing of these local releases. It does not remove the one-site-per-surface/date confounding, add aerial imagery or establish real Jackal terrain discrimination. The next human field session is specified in [FIELD_NEXT_SESSION.md](FIELD_NEXT_SESSION.md).
