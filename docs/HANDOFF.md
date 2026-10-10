# Handoff — 2026-10-10 (UTC), paper-remaining work on real data

## Verified (evidence)
- **Phase 1 (preregistered Addendum C):** smoothed labels, Mp = motor energy, and a straight-only variant. All beat
  the constant; none beats the surface oracle. Evidence: `results/20261008_jackal_s3_drone_patches/v4*_blocks_*`.
- **Front camera:**
  - D435 frames downloaded and SHA-256-checked to `datasets/field/…/media/`.
  - Mount estimated (0.50 m, 3.5° up); see knowledge base 2026-10-10.
  - BEV patches cut at the drone patch spots; paired datasets `datasets/20261010_jackal_s3_pair_{drone,front,front_all}/`
    (885 patches).
- **Paper Table I** (`results/20261010_s3_front_camera/RESULTS.md`, `TABLE1.md`):
  - drone vs front show no reliable difference for Mz and Mω;
  - the front camera is better for energy;
  - so the paper's +21 % for the drone is NOT reproduced.
  - Fig. 3 (error rises with distance) and Fig. 4 (blur raises error) trends ARE reproduced.

## Commits (not pushed)
- 59e6150 and 08c52d2.
- This session's final commit: results and handoff.
- The Week 9 record still has uncommitted edits.

## Open
1. Measure the camera mount on the robot (tape and level) to remove the main front-camera uncertainty.
2. Disk: about 4 GB free. Cleanup (about 34 GB proposed) is waiting for the user.
3. Nothing pushed to GitHub.
4. Next gate: the user's choice. Options: an exact camera mount and rerun, the deployment drive test, or the report.
