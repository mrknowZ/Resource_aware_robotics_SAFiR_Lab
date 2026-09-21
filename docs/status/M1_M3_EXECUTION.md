# M1–M3 execution record

> Follow-up: the field bag is now downloaded and independently inspected in a separate checkout. See [desktop validation](../experiments/20260914_field_desktop_validation/report.md). The original preparation record below preserves what was available at its execution time.

Date: 2026-09-14. This task implements and tests offline software while the user-confirmed field recording remains on the field laptop. No milestone is declared complete without its required dataset/evaluation evidence. No robot, simulator, ROS publisher, Git push or research training run was started.

## Milestone checklist

| Milestone | Software/evidence completed | Acceptance still blocked by |
| --- | --- | --- |
| M1 | Read-only local bag inventory, hashed inputs, header/storage timing and TF/odometry inspection; acquisition and IMU-band decision procedure | Field bag not imported; paired UAV imagery/calibration absent; valid field IMU band not selected from verified measurements |
| M2 | Bounded alignment, planar calibrated crops, guarded Mz/Momega labels, manifests/rejection records, grouped site splits; deterministic end-to-end fixture | No valid paired moving research input; camera geometry and clock calibration must be supplied and reviewed |
| M3 | Constant and single-metric ResNet18 baselines, separate training/evaluation, normalization/checkpoint/config/resource outputs; CPU fixture smoke runs for both metrics | No accepted M2 dataset; no research held-out evaluation or multi-seed comparison |

Original Phase 1 remains unpassed. DINO/M4, navigation and frontier exploration are not implemented by this task.

## M1 observed evidence and provenance

[Bag inventory](../results/20260914_m1_m3_software_readiness/bag_inventory.json) contains three repository-local historical simulation SQLite recordings (545,804,288; 911,433,728; 24,862,720 bytes), per-file SHA-256 and decoded observations. None is the `/j100_0751` stationary field bag. These bags have no recorded IMU/aerial Image/CameraInfo pair suitable for this pipeline. The named field bag `20260914T185302Z_j100_0751_stationary_final` is absent locally; the user explicitly confirmed data remains on the field laptop. No arbitrary external home/disk search or download was performed.

The separate handover reports 87.02 s / ~14.6 MB / 20,680 messages; verified RViz displays; 50 Hz IMU/odometry; scan 10 Hz; invalid GNSS fix; battery values; camera absent; point cloud intentionally not recorded. These are **reported, not locally verified**. Historical simulation bags cannot validate those field claims. LiDAR bag gaps and RViz queue drops remain distinct questions requiring that bag and the TF/publisher timing evidence.

No complete candidate paired capture was found by a targeted search of the existing HERCULES checkout for IMU exports, bags and calibration manifests. Existing screenshot/asset/configuration files are not a synchronized terrain dataset. Known vehicle physics failures remain a prerequisite blocker; HERCULES was not launched.

## IMU-band decision and field acquisition

Reject 1–30 Hz Mz from a measured 50 Hz stream. Do not interpolate to manufacture bandwidth. Preferred route: have a human inspect the actual IMU model, driver package/version, published header rate, hardware sampling/output rate and anti-alias settings. Check the installed driver's documented supported rate parameters. Prepare and review a backed-up configuration change only after identifying those facts; no parameter name or supported 100 Hz mode is assumed here. A human must execute any onboard service/configuration action.

If verified hardware/driver acquisition can provide 100 Hz or higher with appropriate anti-aliasing, collect a new stationary test and assess actual header intervals and gaps. A configured number alone is not evidence of effective sample rate. Alternatively preregister an adapted 1–20 Hz metric for a verified 50 Hz stream, with evidence that the sensor filtering supports it. Label it explicitly (e.g. Mz_1_20Hz), compare only compatible label definitions, and do not call it the unchanged paper metric. **No field band is accepted yet.** The software enforces strict Nyquist support, bounded jitter/gaps and minimum window duration.

Before human-approved moving collection: confirm physical safety/operator/e-stop, usable pose accuracy in a common metric frame, UAV image availability and lawful operator-run capture, camera intrinsics/distortion/extrinsics, ground-plane validity, a measured clock mapping, and recording storage/bandwidth. GNSS status -1/NaNs cannot georeference patches. Calibrated alternatives must have measured accuracy; odometry alone is not automatically an aerial alignment solution.

Record short repeatable human-supervised straight segments at a separately reviewed safe speed; retain stationary/turning data but exclude it from travel-label generation. Capture image, pose, IMU, TF and available battery streams with original timestamps. Repeat across independent sites/runs, retaining all overlapping views in the same partition. Preserve acquisition settings, weather/terrain, calibration, achieved speed, platform identity and invalid samples. Battery topic presence is not validation of measured energy; Mp remains excluded.

## Required transfer from the laptop

Copy via an explicitly authorized transfer, retaining the laptop originals:

- Entire final bag directory including metadata and all storage files.
- Its experiment manifest, validation reports/logs and exact successful record command.
- Field RViz profile/launch and its local Git diff/commit provenance.
- IMU model/driver/configuration evidence (no credentials).
- When available: aerial images with original timestamps, camera calibration, clock alignment evidence, metric pose data and coordinate conventions.

Hash inputs before/after transfer. Do not use `git reset --hard` or overwrite laptop work to synchronize. No transfer or push occurred in this task.

## Environment and paper baseline

Reference checked: [Fortin et al., arXiv:2409.18253v2, sections III–IV](https://arxiv.org/html/2409.18253v2). The paper uses ResNet18 plus a three-layer fully connected head, a sigmoid scalar output, 256×256 inputs, training-set label normalization, batch 256 and learning rate 5e-5. DINO is not its original backbone.

Our explicit choices where the paper is underspecified or a pilot differs: head 512→256→64→1, Adam/MSE, no automatic pretrained download, per-image scalar min-max normalization, site-held-out train/val/test rather than the reported fold scheme, nearest single aerial view, distance-thinned pose samples, planar precomputed homographies and window-mean Momega. Precomputed projection requires externally validated calibration; this does not implement calibration estimation or non-planar mapping. Full 5-fold/multiple-view reproduction remains future work. Paper source details do not authorize its driving speed on Jackal.

ResNet18 uses the installed torchvision implementation; [official model documentation](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html) distinguishes uninitialized and pretrained weights. The task environment uses torch 2.10.0+cu128 and torchvision 0.25.0+cu128. No new NVIDIA/CUDA/system packages were installed. A task-local `.venv-terrain` with read-only access to existing system/user dependencies supplies a compatible torchvision override; it is isolated for writes, not a fully self-contained environment. Exact imported module paths/versions are recorded in the experiment manifest. Requirements are in `ml/requirements-terrain.txt`.

Only CPU fixture training ran. Fixtures are analytic gradients/signals, one epoch, 64×64, batch 4, seed 42, and `--allow-fixture`; no numerical fixture result is a terrain performance claim. GPU availability was checked under the task authorization; no GPU training was needed with data absent.

## Reproduce software verification

From repository root, in the existing task environment:

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m pytest -p no:anyio ml/data_readiness/tests ml/aerial_features/tests ml/traversability/tests ml/terrain_costs/test_labels.py ml/dinov2/tests -q
```

`-p no:anyio` is required as of 2026-09-15: installing `transformers` into `.venv-terrain` for the DINOv3 demo pulled in `anyio`, whose auto-registered pytest plugin is incompatible with this environment's older system `pytest` (6.2.5) and otherwise fails collection with `ModuleNotFoundError: No module named '_pytest.scope'`. `ml/dinov2/tests` and `ml/aerial_features/tests/test_hercules_import.py` (a new HERCULES-capture-to-manifest converter, `ml/aerial_features/hercules_import.py`) were added the same day; 62 tests total pass together, no regressions. Both were built by isolated background agents, then independently re-run and verified in this checkout rather than trusting their own reports.

To create this task environment on the same desktop without modifying its installed stack:

```bash
/usr/bin/python3 -m venv --system-site-packages .venv-terrain
env -u PYTHONPATH .venv-terrain/bin/python -m pip install --no-deps torchvision==0.25.0
```

This bootstrap relies on existing torch/numpy/Pillow/pytest; inspect compatibility on a different machine before using it. Do not run it on the robot by default.

For a new fixture smoke run, choose output directories that do not exist:

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m ml.aerial_features.fixture /tmp/terrain_fixture_input
env -u PYTHONPATH .venv-terrain/bin/python -m ml.aerial_features.pipeline /tmp/terrain_fixture_input/config.json /tmp/terrain_fixture_dataset
env -u PYTHONPATH .venv-terrain/bin/python -m ml.traversability.baseline train /tmp/terrain_fixture_dataset/dataset.json /tmp/terrain_fixture_Mz --metric Mz --epochs 1 --batch-size 4 --pixels 64 --allow-fixture
env -u PYTHONPATH .venv-terrain/bin/python -m ml.traversability.baseline evaluate /tmp/terrain_fixture_dataset/dataset.json /tmp/terrain_fixture_Mz_eval --checkpoint /tmp/terrain_fixture_Mz/best.pt --allow-fixture
```

Repeat training/evaluation with Momega and distinct output directories. Research inputs must not use `--allow-fixture`. Training never reads test patch images for selection; evaluation is explicitly separate. Checkpoint/data hashes prevent accidental manifest substitution. Training-only normalization is tested. See the module READMEs for research configuration.

## Verification result

42 tests passed in the recorded task environment. Both independent CPU smoke runs completed using 18 analytic patches (6 per split); training and held-out evaluation outputs are explicitly fixture-only. Raw bag hashes were recorded and no raw files were modified. No colcon build was required because no ROS package source or build configuration changed.

## Evidence locations and next action

- `experiments/20260914_m1_m3_software_readiness/`: manifest, commands and test evidence.
- `results/20260914_m1_m3_software_readiness/`: bag inventory, fixture input/dataset, training/evaluation outputs and example patches. Ignored model checkpoints remain local.

Next action: bring the named field bag and its provenance to this desktop through an authorized transfer, then run the read-only inspector. Until paired moving imagery/pose/IMU and valid calibration exist, M2 dataset acceptance and M3 research training remain blocked.
