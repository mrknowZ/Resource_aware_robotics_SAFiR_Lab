# Handoff — 2026-10-10 (UTC), overnight verify → optimise → train → deployment prep

**User decision (2026-10-09):** no new data session. Verify everything, optimise this data, train, prepare deployment.
Cleanup and push are on hold.

## Verified (evidence)
- **Every frame** (50 877 downward frames with the robot detected): robot position vs odometry median 1.7–2.1 cm,
  heading 1.6–2.0°.
- **Every reading** (3 286 windows): no sensor gaps; 137 driving artefacts excluded.
- **Every patch:** all 982 reviewed by eye; 23 boundary mislabels set to transition; blur rule applied.
- Report: `results/20261009_s3_verification/VERIFICATION.md`.
- **v3 dataset:** `datasets/20261010_jackal_s3_drone_v3/`, 952 patches, 28 blocks of 20 m, preregistered (Addendum B
  and Amendment B1 in `results/20261008_jackal_s3_drone_patches/PROTOCOL.md`).
- **v3 results** (RESULTS.md Addendum B):
  - Mz: ResNet18 beats the constant; DINO models do not quite.
  - Mω: all three beat the constant.
  - **None beats the surface oracle.** On the new field Mz fails, and Mω is not robust (flips between runs).
- **Deployment** prepared, nothing executed: `results/20261010_s3_deployment/DEPLOYMENT_PACKAGE.md`.
  - ResNet18 final models: `models/20261010_s3_v3_final/`.
  - Drone maps in odometry coordinates, cost maps, and shortest vs least-cost routes. R1 shows −14 % predicted
    vibration for +1.7 % length.
  - Odometry, robot GNSS and drone GNSS disagree by 6–26 m, so there are no usable global waypoints.

## Commits (not pushed)
- 0f4b5f7: verification and v3.
- This session's final commit: v3 results, deployment package, handoff.
- The Week 9 record still has uncommitted edits.

## Open
1. The model only knows surface type. The variation within a surface is not visible from above (asphalt 0.16–0.61 on
   identical-looking patches).
2. Global localisation (RTK, or matching against the drone map) is needed before any autonomous route following.
3. **Next gate (human):** a supervised joystick test of shortest vs least-cost route on R1, recorded, then compare the
   measured Mz. Steps are in DEPLOYMENT_PACKAGE.md.
4. User decisions pending: disk cleanup (about 34 GB proposed), git push.
