# ml/aerial_features/tests/ — tests of the patch pipeline and the HERCULES importer

Fixture-only tests. The data come from `ml/aerial_features/fixture.py` and `hercules_fixture.py`:
analytic signals and geometry, never captured terrain and never research evidence.

| File | What it tests | Tests |
|---|---|---|
| `test_pipeline.py` | `pipeline.py`: pose interpolation (short arc, bounds); bad timelines rejected; patch projection and orientation; label scale and the Nyquist check (a band above half the IMU rate is refused); missing, irregular and short IMU windows rejected; split leakage rejected; a fixture build is reproducible end to end; unverified calibration rejected; stationary data cannot make a dataset; clock offsets and stale images rejected; a gap inside the travel window rejected; view ranking uses x/y in the right order | 12 |
| `test_hercules_import.py` | `hercules_import.py`: NED → ENU pose and yaw conversion; IMU FRD → FLU and the gravity sign; the nadir homography matches a manual projection; non-nadir cameras and non-square sensors rejected; an import feeds `pipeline.build`; missing Husky IMU or drone images raise; the fixture domain is refused for a real config; gravity-sign warning; the camera mount offset changes the projection; the Scene camera intrinsics are used, not the first capture setting | 12 |
| `test_front_bev.py` | `front_bev.py`: rotation matrix orthonormal; the optical axis meets the ground at h/tan(pitch) on the image centre; right/far/behind; an east-facing yaw; a synthetic ray-cast front image cut through `aligned_patch` gives the right patch | 4 |

## How to run

Interpreter: system python3 (numpy and Pillow are enough). From the repository root:

```bash
cd /home/holetown/resource_aware_exploration
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest -q ml/aerial_features/tests
```

24 passed on 2026-09-25 (run together with `ml/terrain_costs` and `ml/data_readiness/tests`: 50 passed).
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` avoids a crash from ROS pytest plugins (`docs/knowledge_base/tooling.md`).

## Related

[`../README.md`](../README.md) (the pipeline and manifest schema) · [`../../README.md`](../../README.md) (all `ml/` packages)
