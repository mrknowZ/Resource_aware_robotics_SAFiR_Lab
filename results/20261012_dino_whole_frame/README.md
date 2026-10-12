# 20261012_dino_whole_frame

**What:** Addendum L (preregistered) — DINOv2 on the WHOLE drone frame (each spot seen with its surroundings)
instead of on a cut-out 1.5 m patch; the robot's measured vibration is attached to the squares it drove over and a
head learns "look → vibration" for every square. REAL Jackal + DJI video, session 3; tested within s3 (40 m blocks)
and on other days (s1, s2). JAFAR not used (planned as the next comparison).

**Made by:** `scripts/field/dino_whole_frame.py` (features ~4 min on GPU; `--reuse` re-evaluates; `--mask-robot 1.0
--features-only` = robot-masked control), `scripts/field/dino_whole_frame_controls.py` (leak controls).
Run with `HF_HUB_OFFLINE=1 .venv-terrain/bin/python`.

**Open first:** `RESULTS.md`, `CONTROLS.md`, `deploy_*.png`.

**Result:**
- **Preregistered test (ridge head): not better.** Whole frame vs crop INCONCLUSIVE (J1, J2); vs surface type FAIL.
  The ridge head is weak here: both DINO versions score near the constant.
- **Post-hoc, paper-protocol head (not preregistered; label as such):**
  - within session 3: whole frame **0.157** vs crop 0.207 vs surface type 0.199 (both PASS);
  - other days: whole frame 0.191 beats the crop (0.228, PASS) but not the surface type (0.175, FAIL).
- **Leak controls (`CONTROLS.md`):** robot blanked → 0.165 (still PASS); block cores > 10 m from training → 0.152
  (PASS); **surroundings only, without the patch itself → 0.165, as good as the patch.** The gain comes from the
  context around a spot (which part of the site it is in), not from the ground directly under the wheels.
- **Deployment view:** cost for every 35 cm square of a held-out frame, unknown where features are far from training
  (e.g. a grass strip unlike the training grass), routes inside the frame. Frames cover only ≈ 12 × 15 m.

**Caveats:** post-hoc head; one site; context may encode place-specific facts (slope sections, edges) that would not
transfer to a new site — the cross-day result (beats crop, not surface) is the honest generalisation number.
