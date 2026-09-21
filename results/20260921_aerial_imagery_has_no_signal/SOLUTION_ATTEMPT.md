# Solution attempt — can the imagery be fixed in place?

Date: 2026-09-21. Live test against the running simulator
(`/Game/CityMapCalibrated`, UAV over its stationary position, Husky untouched).

Tests the three cheap remedies proposed in `RESULTS.md`. **All three fail.**
The ground texture is a hard limit of the Cesium tileset, not a setting.

## Test 1 — altitude sweep: REFUTED

Cesium selects level of detail by screen-space error, which scales as
1/distance, so flying lower should pull in finer tiles. The UAV held XY fixed
and stepped through five altitudes, settling 6 s at each for tiles to stream.
Each crop covers the **same 2 m of ground** (2217/AGL pixels), so any change in
detail is a change in the tiles rather than in sampling.

| requested AGL | actual | 2 m crop | Laplacian var @ native | @ 64×64 | vs 10 m |
|---|---|---|---|---|---|
| 10.0 | 9.75 | 227 px | 1.39e-05 | 5.57e-05 | 1.00× |
| 7.0 | 7.27 | 305 px | 1.26e-05 | 5.81e-05 | 1.04× |
| 5.0 | 5.25 | 423 px | 8.56e-06 | 5.97e-05 | 1.07× |
| 3.5 | 3.75 | 592 px | 8.38e-06 | 6.43e-05 | 1.16× |
| 2.5 | 2.50 | 888 px | 6.39e-06 | 7.05e-05 | **1.27×** |

A **4× reduction in altitude buys 1.27× more detail** — and detail at native
resolution *falls* as the UAV descends (1.39e-05 → 6.39e-06). That is the
signature of magnifying a texture that has no finer data, not of resolving new
detail. Visual comparison of the five crops shows the same blur at five scales.

## Test 2 — lower `maximumScreenSpaceError`: REFUTED BY TEST 1

MSSE is currently 32.0 (raised from the stock 16.0 by
`simulation/hercules/cesium/tune_tileset_streaming.py` to make collision stream
in fast enough). Lowering it to 8 would request finer tiles.

But Cesium refines a tile when its screen-space error exceeds MSSE, and that
error scales as 1/distance. **Flying from 10 m to 2.5 m is arithmetically
equivalent to lowering MSSE from 32 to 8** — the same refinement criterion,
driven from the other side. Test 1 already ran that experiment and gained
1.27×. Changing MSSE cannot do better, and it would reintroduce the streaming
stalls the 32.0 value was chosen to prevent.

(The setting also cannot be changed against the running instance: the tuning
script needs `unreal.EditorLevelLibrary`, and the simulator is running in
`-game` mode.)

## Test 3 — the tileset's native resolution: THIS IS THE LIMIT

Radially-averaged power spectrum of a ground-only 512×512 window from the
2.5 m pass, where sampling is **2.25 mm/pixel**:

| fraction of image power | at wavelengths longer than |
|---|---|
| 50 % | 1.15 m |
| 90 % | 1.15 m |
| 95 % | 0.58 m |
| 99 % | **0.38 m** |

The imagery is sampled at 2.25 mm/px but carries essentially no structure below
**~0.4 m**, a factor of ~170 between what is sampled and what exists. **A 2 m
patch spans roughly two texture features.** There is nothing inside a patch to
learn from.

## Control — the camera and render path are fine

Same frame, same camera, same 9 mm/px, at 10 m AGL:

| region | Laplacian var |
|---|---|
| Husky body (a UE mesh with real materials) | **1.03e-02** |
| pavement A (Cesium tile) | 2.10e-06 |
| pavement B (Cesium tile) | 4.25e-06 |
| pavement C (Cesium tile) | 7.66e-06 |

**The Husky resolves 2196× sharper than the ground it is standing on.** The
capture pipeline, camera resolution, FOV and nadir geometry are all sound. The
Cesium ground tiles are the sole cause.

## Conclusion

The ground surface must stop coming from these Cesium tiles. In rough order of
cost:

1. **Use an environment with authored ground materials.** The control above
   shows UE meshes render with ample detail through this exact pipeline. A
   landscape or terrain with real material textures would give patches with
   something in them. This is the smallest change that can work.
2. **Source a higher-resolution tileset** for the area, if one exists. Needs
   checking against the Cesium ion asset actually in use; the observed ~0.4 m
   effective resolution is the bar to beat, and by a wide margin.
3. **Do not** enlarge the patch to fit the texture. At the ~4–8 m needed, the
   patch no longer corresponds to the UGV footprint and the label no longer
   describes what the wheels crossed — it changes the method rather than
   reproducing it.

Until one of these lands, further data collection and further model work on
this map cannot produce a positive result.
