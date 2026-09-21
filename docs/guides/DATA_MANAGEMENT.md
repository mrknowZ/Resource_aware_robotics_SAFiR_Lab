# Data Management

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


## Purpose

Define the approved two-tier storage architecture for code, robot data, learned features, models, and experiment artifacts while protecting the existing secondary filesystem and unrelated data.

## Storage Tiers

### Primary NVMe

Project root: `~/resource_aware_exploration/`

Use the primary NVMe for:

- Git repository
- ROS 2 workspace
- build, install, and log outputs
- source code
- Python environments
- configuration
- documentation
- HERCULES and Unreal software
- active experiment code
- small temporary datasets

### Secondary Existing Storage

| Property | Final recorded value |
|---|---|
| Physical device | `/dev/sda` |
| Model | Seagate `ST24000NM002H-3KS133` |
| Physical capacity | Approximately 24 TB / 21.8 TiB |
| Existing filesystem | FAT32 / vfat; must remain unchanged |
| Current filesystem capacity | Approximately 2 TB |
| Mount point | `/media/holetown/F0FD-3C17` |
| Approximate usage | 994 GB used; 1.1 TB free |
| Intended project root | `/media/holetown/F0FD-3C17/Research-SAFiR/` |

Final decision: use only the currently available space in the existing FAT32 filesystem for approved bulk research data. Do not reformat, repartition, convert, repair, wipe, or otherwise modify the device at the filesystem or partition level. In particular, do not run `mkfs`, `fdisk`, `parted`, `wipefs`, filesystem conversion tools, or filesystem repair tools against `/dev/sda`.

Existing unrelated data on the disk must not be deleted, moved, renamed, overwritten, or modified.

The intended `Research-SAFiR/` path did not exist during the read-only check on 2026-08-26, and no exact-path conflict was found. It was not created. Do not create it, create child directories, create storage symlinks, or move any existing repository or dataset content to the disk without explicit user approval.

## Intended Secondary-Storage Layout

When directory creation is separately approved, use this hierarchy:

```text
/media/holetown/F0FD-3C17/Research-SAFiR/
├── datasets/
│   ├── public/
│   ├── jackal/
│   ├── husky/
│   └── processed/
├── rosbags/
│   ├── jackal/
│   ├── husky/
│   └── simulation/
├── aerial/
│   ├── satellite/
│   ├── uav/
│   └── dem/
├── camera/
├── pointclouds/
├── hercules/
├── features/
│   ├── dinov2/
│   ├── dinov2_jafar/
│   └── dinov3/
├── models/
├── experiments/
└── results/
```

## FAT32 File-Size Policy

The filesystem must remain FAT32. Keep every individual file below approximately 4 GB.

Therefore, future data writers must satisfy these requirements:

- ROS bags must use file splitting.
- Long camera recordings must be segmented.
- Large point-cloud exports must be chunked.
- HERCULES-generated datasets should use many smaller files.
- Large ML outputs must be checked before saving and split or redesigned when necessary.

ROS bag splitting is a documented future requirement only. It is not implemented or configured yet.

## Logical Repository Layout

| Path | Intended contents |
|---|---|
| `datasets/` | Small active datasets, manifests, and dataset documentation |
| `rosbags/` | ROS bag metadata and, while small, active recordings |
| `features/` | Derived feature caches and their manifests |
| `experiments/` | Per-run configurations, metadata, commands, and intermediate summaries |
| `results/` | Final metrics, plots, tables, and comparison summaries |
| `ml/aerial_features/` | Aerial feature extraction implementations and model-specific configuration |
| `ml/traversability/` | Traversability learning and evaluation code |
| `ml/energy/` | Terrain-dependent energy modeling code |

Large binaries should not be committed to Git. Keep a small manifest or metadata file in the repository that identifies each external artifact, its provenance, checksum, schema/version, and approved storage location.

## Data Classes

### Raw Data

- Treat sensor recordings, source aerial imagery, and simulator exports as immutable after capture.
- Record collection time, platform, simulator/world, sensor configuration, coordinate frame, units, and licensing or access constraints.
- Preserve the original file checksum when data is copied or archived.

### Derived Data

- Record the source dataset identifier and exact transformation command or script.
- Record Git commit, parameters, dependency/environment identifier, output schema, and checksum.
- Regenerate derived features when practical instead of treating undocumented caches as authoritative.

### Models and Checkpoints

- Record training data version, feature method, split, configuration, seed, software environment, metrics, and Git commit.
- Keep checkpoints outside Git and reference them through a manifest.
- Do not download, run, or convert GPU-oriented models without explicit GPU approval.

### Experiment Results

- Follow `../status/EXPERIMENT_PROTOCOL.md` and append the human-readable summary to `../status/EXPERIMENT_LOG.md`.
- Keep machine-readable configuration, manifests, and small active metrics with the repository run under `experiments/`.
- Keep accepted small plots, tables, and aggregate summaries under repository `results/`.
- Place approved bulk experiment and result artifacts under the corresponding secondary-storage directories only after those directories are explicitly approved and created.

## Naming and Traceability

Experiment identifiers must follow `../status/EXPERIMENT_PROTOCOL.md`. For datasets and other durable artifacts, use stable UTC, filesystem-safe identifiers such as:

```text
YYYYMMDDTHHMMSSZ_<data-kind>_<short-tag>
```

Every dataset or experiment identifier should map to:

- creation date and time zone
- Git commit and dirty-worktree state
- robot or simulator
- environment/world
- configuration and random seed where applicable
- source-data identifiers
- units and coordinate frames
- responsible operator
- success, failure, or invalid status
- notes and known limitations

## Integrity, Retention, and Backup

- Never delete or overwrite raw data as part of routine processing.
- Write derived artifacts to a new run directory.
- Use checksums when transferring large data between storage tiers.
- Keep a manifest in the repository for bulk artifacts stored outside Git.
- Define backup, retention, and archival policies before treating the existing FAT32 disk as the only copy of important data.
- Treat external data licenses, privacy, export, and redistribution constraints as required metadata.

## Remaining Limitations and Deferred Actions

- The approximately 24 TB physical device exposes only the approximately 2 TB capacity of its existing FAT32 filesystem for this project; the remaining physical capacity will not be reclaimed under the final no-repartition/no-reformat decision.
- FAT32's approximately 4 GB per-file limit applies to every future artifact.
- ROS bag splitting, camera segmentation, point-cloud chunking, and large-output checks are not implemented yet.
- `Research-SAFiR/` and its hierarchy do not yet exist and require explicit approval before creation.
- No symlink or automatic storage mapping exists. Do not create one without explicit approval.
- Backup destination, schedule, retention, and archival policy remain to be decided.
- Available space is shared with unrelated existing data, which must remain untouched.

No deferred item authorizes a filesystem, partition, mount, directory, symlink, or data-movement change.

## Active paper/DINO data policy

Follow datasets/README.md for real/synthetic separation and ../status/EXPERIMENT_PROTOCOL.md for calibration, label and split provenance (paths relative to repository root). Historical ROS bags were uploaded through Git LFS under the 2026-09-11 user instruction; earlier metadata-only statements above are superseded for those recordings. New bulk uploads remain explicit tasks. Preserve source bags and derive versioned patches/features without overwriting them. Do not assume that an active battery publisher provides valid measured current.
