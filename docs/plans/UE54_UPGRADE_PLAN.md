# Plan: upgrade the simulator from UE 5.2 to 5.4 (to use the Fab plugin)

**Created:** 2026-09-24 · **Baseline:** git tag `stable-2026-09-24` (research repo),
HERCULES fork `mrknowZ/HERCULES` at `802f3348` · **Status:** Phases 1–2 done; Phase 3 checks passed except the full route repeat (`results/20260924_ue54_verification/RESULTS.md`); Fab plugin waiting for the user's download

## Why

Fab environments in Unreal format come only through the Epic launcher or the
in-editor Fab plugin. The plugin exists for **UE 5.3 and 5.4** (built into 5.5+);
on Linux it is downloaded uncompiled and must be built as a plugin. Our simulator
runs on **UE 5.2.1**.

Sources: Epic forums "How to install and access Fab for UE 5.3+", "[Solved] Fab
on Linux?"; Cosys-AirSim releases (v3.2 targets UE 5.4 with Linux binaries).

## Facts that shape the plan

| Fact | Consequence |
|---|---|
| HERCULES is a **fork** of Cosys-AirSim for UE 5.2 with its own changes, plus our local fixes (kinematics guard, skid-steer, suspension, Cesium) | moving to 5.4 means **porting** those changes onto Cosys-AirSim 3.2, not just installing |
| Unreal assets saved in a newer engine **cannot be opened in an older one** | we cannot download in 5.4 and use in 5.2 |
| Many Fab listings still ship a 5.2 version | if the wanted environment supports 5.2, a borrowed **Windows laptop** + launcher is enough — no upgrade |
| A Fab environment's grass/gravel is usually only texture on a smooth landscape | it may repeat the Cesium problem; check for physical rock/rubble geometry with collision |
| Disk: 238 GB free; UE 5.2 = 57 GB | 5.4 side-by-side fits (~60–70 GB + caches) |

## Progress log

| Date | Step | Result |
|---|---|---|
| 2026-09-24 | Phase 0 | **User decision:** upgrade to 5.4 regardless of HERCULES being untested there; fix issues as they arise. |
| 2026-09-24 | Phase 2 source port | Worktree `~/hercules_ws/HERCULES54`, branch `ue54` (pushed to `mine`), merge commit `76aa31e1` = HERCULES `main` + Cosys-AirSim `5.4-v3.2`, merge base = fork point `5.2-v3.2`. `ue54` differs from HERCULES `main` in exactly the 14 files upstream changed for 5.4; our 18-file local-fixes patch (incl. GFrameCounter guard) is contained in `main` and carried over. **Not yet compiled.** |
| 2026-09-24 | JackalJ100 | Content-only plugin (`"Modules": []`) — no code port; assets upgrade on open. |
| 2026-09-24 | Cesium for 5.4 | `CesiumForUnreal-54-v2.21.1.zip` (EngineVersion 5.4.0, Linux binaries, zip integrity OK) unpacked into `HERCULES54/Unreal/Environments/Blocks/Plugins/CesiumForUnreal` (6.9 GB). 5.2 project keeps its own Cesium 2.11. |
| 2026-09-24 | UE 5.4 engine | **Blocked on user:** needs Epic login (binary from unrealengine.com/linux); GitHub account is not linked to EpicGames, so source build is not possible either. |
| 2026-09-24 | Phase 1 | UE 5.4.4 Linux binary unpacked to `~/hercules_ws/UE_5.4` (69 GB). |
| 2026-09-24 | Build | `build.sh` failed until upstream's patched deps were restored (`61a7a481`: rpclib 2.3.1, Eigen 3.4.1r); then `Build.sh BlocksEditor` → 0 errors, 3 deprecation warnings, 126 s. |
| 2026-09-24 | Phase 2 gate | standalone launch OK: RPC after 352 s (first-launch shader compile), Husky rests at z 4.814 (5.2: 4.813), clock 1.000. |
| 2026-09-24 | Phase 3 | clock, kinematics guard, pose-vs-kinematics, IMU rate, speed, glide/tilt, in-frame, homography all pass vs 5.2 — `results/20260924_ue54_verification/RESULTS.md`. Remaining: full round-2 route repeat. |
| 2026-09-24 | Fab plugin | `Linux_Fab_5.4.0_0.0.1.zip` (prebuilt, BuildId matches UE 5.4.4) installed to `UE_5.4/Engine/Plugins/Fab`; loads in the 5.4 editor; user logged in; Fab downloaded `PN_interactiveSpruceForest` (tree pack, texture-only ground — not a terrain environment). Fab-on-Linux works end to end. |
| 2026-09-24 | Incident | First port attempt was done in the live 5.2 checkout and overwrote the ignored `Blocks.uproject`; restored (see `docs/knowledge_base/simulator.md`). |

## Phase 0 — Decide whether the upgrade is needed (1 hour, no installs)

1. Pick the Fab environment(s). For each, record: supported engine versions,
   whether roughness is **physical geometry with collision** (rocks, roots,
   rubble) or only textures, size, and licence.
2. If a suitable environment supports **5.2** → skip the upgrade; use the Windows
   laptop route (launcher → add to a 5.2 project → copy its `Content/` folder into
   `Blocks/Content/`).
3. Otherwise → continue to Phase 1.

**Gate:** a written choice in this file.

## Phase 1 — Install UE 5.4 side by side (keep 5.2 untouched)

- Linux UE 5.4 binary from unrealengine.com (or source build) into
  `~/hercules_ws/UE_5.4/`. Never modify `UE_5.2`.
- Build the Fab plugin for 5.4 (`RunUAT.sh BuildPlugin`) and place it under
  `UE_5.4/Engine/Plugins/Marketplace/`. Verify **Window → Fab** opens and logs in.

**Gate:** empty 5.4 project opens; Fab plugin lists your library.

## Phase 2 — Port the simulator plugin

- New branch `ue54` in the HERCULES fork.
- Start from **Cosys-AirSim 3.2** (UE 5.4). Diff HERCULES's plugin against the
  upstream Cosys-AirSim version it forked from; re-apply HERCULES changes, then our
  fixes from `simulation/hercules/patches/0001-hercules-local-simulator-fixes.patch`
  (18 files) — especially the **GFrameCounter kinematics guard**.
- Port the `JackalJ100` project plugin.
- Install Cesium for Unreal built for 5.4.
- Copy `Blocks` to `Blocks54`; convert the copy only.

**Gate:** `Blocks54` builds and launches `-game`; RPC ports 41451/41452 open.

## Phase 3 — Re-verify the simulator (reuse our checks; do not trust a clean build)

Run each and compare with the 5.2 numbers in `docs/knowledge_base/`:

| Check | Tool | Pass |
|---|---|---|
| Real-time clock | clock/wall probe | 1.00 ± 0.02 |
| Physics frame rate under capture | pose-change count | ≥ 50 fps |
| Genuine IMU updates | count changed samples | ≥ 33/s |
| Kinematics guard (gyro non-zero) | IMU angular rates while turning | non-zero |
| Pose vs kinematics agreement | both APIs | < 0.05 m |
| Registration | `scripts/check_homography_alignment.py` | matches 5.2 (0.42–0.44 m corrected-convention offset is the fiducial's origin-to-centroid distance, not error) |
| Drone glide | 30 s gate run (`drive_straight_capture.py`) | tilt p95 ≤ 10°, in-frame ≥ 90% |
| Same route as 5.2 | re-run one round-2 route | label distribution comparable |

**Gate:** all pass. Any failure → log in the knowledge base, fix or roll back.

## Phase 4 — Import the Fab environment and test it before capturing

1. Import through the Fab plugin into `Blocks54`.
2. Survey and plan routes with the existing tools (`survey_topview.py`,
   `plan_routes_from_topview.py --ground local`, `search_routes.py`).
3. **Positive-control check first:** 3–4 short runs over visibly different
   surfaces, then the surface-type oracle test. If surface type does not predict
   vibration, the environment has the Cesium problem — stop and report.

## Phase 5 — Full test round

Same protocol as round 2 (`docs/plans/TESTING_PLAN_ROUND2.md`): ≥ 10 routes,
dataset in `datasets/`, leave-one-run-out + area holdout + bootstrap in `results/`.

## Rollback

UE 5.2 and `Blocks` stay untouched; research repo at `stable-2026-09-24`;
HERCULES `main` untouched (work on branch `ue54`). Switching back = launch the
5.2 project as before.

## Risks

| Risk | Mitigation |
|---|---|
| HERCULES fork diverges from Cosys-AirSim 3.2 | diff first, port file by file; budget days, not hours |
| Kinematics guard lost in the port → healthy-looking, worthless captures | Phase 3 gyro check is mandatory |
| Chaos vehicle / CPHusky physics behaves differently in 5.4 | same-route comparison in Phase 3 |
| Fab plugin fails to build on Linux | fall back to the Windows-laptop route |
| Environment roughness is texture-only | Phase 4 oracle check before any full round |
| Disk fills (~150 GB left) | clear old DDC/caches; keep captures off the system disk if needed |
