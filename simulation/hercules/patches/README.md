# HERCULES simulator patches

`0001-hercules-local-simulator-fixes.patch` carries the local C++ modifications
to the HERCULES / Cosys-AirSim fork. It exists because those changes live in a
separate repository from this one, and for a long time they existed only on one
working disk. Several are load-bearing: without them captured data is silently
invalid, with no visible symptom at capture time.

## What is in it

18 files against upstream commit `129a0b68`. The most important:

**`PawnSimApi.cpp` / `.h` — the kinematics guard.** Kinematics were computed
twice per frame, which destroyed both the gyro and the accelerometer and made
every capture label-invalid. The fix runs the update once per frame:

```cpp
extern CORE_API uint64 GFrameCounter;
if (last_kinematics_frame_ == GFrameCounter)
    return;
last_kinematics_frame_ = GFrameCounter;
```

**Any rebuild that loses this produces data that looks healthy and is worthless.**
Verify it before trusting a capture:

```bash
grep -c "last_kinematics_frame_ == GFrameCounter" \
  <hercules>/Unreal/Plugins/AirSim/Source/PawnSimApi.cpp \
  <hercules>/Unreal/Environments/Blocks/Plugins/AirSim/Source/PawnSimApi.cpp
```

Both must print `1`.

**`SkidVehiclePawnApi.cpp` / `.h`** — HEAD control restored for the skid-steer
vehicle. **`SkidWheel.cpp`** — suspension tuning (`SuspensionMaxRaise/Drop = 1.0f`,
`SpringRate = 100.0f`); wheel behaviour feeds straight into the IMU, so this
affects the roughness label.

**`CesiumAirSimSubsystem.cpp` / `.h`** — new, Cesium tileset streaming alongside
AirSim. Plus supporting changes to `CameraDirector`, `SimModeWorldHero`,
`AirSimSettings.hpp` and `Blocks.Build.cs` for the multi-vehicle setup.

**`UnrealLidarSensor.cpp`** — included as-is, and it currently **segfaults** on
foliage-dense scenes: SIGSEGV at `UnrealLidarSensor.cpp:309`, a null dereference
inside the parallel ray loop. It killed a forest-map session on 2026-09-22.
Autonomous capture drives on LiDAR avoidance and will hit it; passive manual
capture does not touch LiDAR and is unaffected. Kept unfixed so the crash stays
reproducible and a fix has a baseline to diff against.

## Applying it

```bash
git clone https://github.com/lunarlab-gatech/HERCULES.git
cd HERCULES
git checkout 129a0b68
git am < 0001-hercules-local-simulator-fixes.patch
```

Engine: **Unreal Engine 5.2.1**. The plugin has not been built against any other
engine version.

## Why both a patch and a fork

The full fork is at `github.com/mrknowZ/HERCULES`, tagged
`sim-fixes-verified-20260922`. This patch is the cheap, durable copy: 46 KB
against 1.1 GB, readable in a diff, and re-appliable to any fresh upstream clone
if the fork is ever lost or the engine is migrated.

## Added 2026-09-25

- **UE 5.4.** The sentence "The plugin has not been built against any other engine version" is out of
  date. The fixes are carried by branch `ue54` (worktree `~/hercules_ws/HERCULES54`), which was built with
  UE 5.4 and checked against 5.2 on 2026-09-24 (`results/20260924_ue54_verification/RESULTS.md`;
  `docs/plans/UE54_UPGRADE_PLAN.md`). The former 5.2 checkout (branch `main`, commit
  `802f3348`, on the fork as `mine/main`) contains the patch as a commit; the checkout itself was removed 2026-10-13.
- **Guard present in both checkouts** (read-only `grep -c` on 2026-09-25): `1` in each of the four
  `PawnSimApi.cpp` copies (`Unreal/Plugins/AirSim/Source/` and
  `Unreal/Environments/Blocks/Plugins/AirSim/Source/`, in `HERCULES` and in `HERCULES54`).
- Re-run the check after **any** build, including `setup/build_hercules.sh` (audit hazard A5).
- Related: [`../README.md`](../README.md), [`../../README.md`](../../README.md) (the two checkouts),
  [`docs/knowledge_base/simulator.md`](../../../docs/knowledge_base/simulator.md).
