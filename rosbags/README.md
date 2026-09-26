# rosbags/ — ROS 2 bag recordings

ROS 2 bag files (`rosbag2`, SQLite `.db3` storage) recorded by the project's ROS 2 / Nav2 work. Three are
Clearpath J100 (Jackal) **Gazebo warehouse simulation** runs from phase P1-B (2026-08-31 and 2026-09-02); one is
a **real Jackal** outdoor recording from 2026-09-21 that captured almost nothing. None of them is used by the
terrain-awareness pipeline (which records its own captures in `experiments/`). Gazebo recordings are frozen
evidence: HERCULES is the only simulator going forward (`AGENTS.md`, D-012).

## Contents

| Folder | Date | Source | Messages / duration | Status |
|---|---|---|---|---|
| [`20260831T182123Z_j100_warehouse_p1b_r01/`](20260831T182123Z_j100_warehouse_p1b_r01/README.md) | 2026-08-31 | Gazebo Fortress, J100 warehouse | 654,372 msgs; `metadata.yaml` duration 1060.5 s | run classified `aborted_for_safety` |
| [`20260902T185229Z_j100_warehouse_p1b_r02/`](20260902T185229Z_j100_warehouse_p1b_r02/README.md) | 2026-09-02 | Gazebo Fortress, J100 warehouse | 995,602 msgs (counted from the DB3); **no `metadata.yaml`** | run record says `awaiting_exact_user_approval`, `classification: pending` |
| [`20260902T185229Z_j100_warehouse_p1b_r02_recorder_option_preflight/`](20260902T185229Z_j100_warehouse_p1b_r02_recorder_option_preflight/README.md) | 2026-09-02 | Gazebo Fortress, J100 warehouse | 26,866 msgs; 43.5 s | first recorder of r02, stopped because of a missing option; stationary only |
| [`20260921T063839Z_j100_outdoor_field_trial/`](20260921T063839Z_j100_outdoor_field_trial/README.md) | 2026-09-21 | real Jackal (`j100_0751` expected) | **2 msgs** (`/tf_static` only) | failed recording: no sensor data |

The real Jackal stationary bag checked on 2026-09-14 (`20260914T185302Z_j100_0751_stationary_final`) is **not**
in this folder; it lives in a separate checkout (see `results/20260914_field_desktop_validation/README.md`).

## Storage

- Every `.db3` is stored with **Git LFS** (`.gitattributes`: `*.db3`, `*.mcap`). `git lfs ls-files` shows all
  four objects present on this machine (checked 2026-09-25).
- `metadata.yaml` files are plain git.
- Inventory of these bags (topics, counts, timing): `results/20260914_m1_m3_software_readiness/bag_inventory.json`
  (made before the 2026-09-21 bag existed).

## How to inspect a bag (read-only)

```bash
source /opt/ros/humble/setup.bash
ros2 bag info rosbags/<folder>                     # needs metadata.yaml
python3 -m ml.data_readiness.audit rosbags --output /tmp/bag_inventory.json   # the project's read-only audit (see its --help)
```

Replaying a bag (`ros2 bag play`) publishes the recorded topics, including command topics: never replay onto a
live robot. For the r02 bag without `metadata.yaml`, `ros2 bag reindex` can rebuild one (not run here; it would
write into this folder).

## Related

`experiments/<same name>/` holds each run's experiment record (commands, manifest, evidence);
`results/20260831T182123Z_j100_warehouse_p1b_r01/` has the analysis of r01;
`docs/status/EXPERIMENT_LOG.md` is the human-readable log of the ROS phases;
`docs/guides/DATA_MANAGEMENT.md` covers data storage rules.
