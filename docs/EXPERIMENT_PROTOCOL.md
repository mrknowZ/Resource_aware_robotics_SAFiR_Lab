# Active experiment protocol

Scope: [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md). Preserve all historical experiment records. The [older navigation protocol](archive/pre_dino_alignment_20260914/EXPERIMENT_PROTOCOL.md) remains evidence for frozen runs, not authorization to resume Gazebo.

## Data collection

Start with a bounded stationary validation recording. Verify real time, topic QoS, sensor rate, TF completeness, storage, timestamps and sample gaps. Record actual namespace and units. Moving datasets require human approval and supervision. An RViz launch alone is not a visual PASS; active publishers alone do not prove data validity.

For paired aerial data, record camera intrinsics/extrinsics, projection assumptions, clock offset, pose source/accuracy, image scale and heading. Assign stable run/site/platform/patch IDs. Reject invalid projections and turning/stationary segments as specified by the label experiment; do not divide by zero speed for windows. Validate frequency support before Mz. Measured energy requires synchronized valid voltage/current; missing energy is `not_collected`.

## Model comparisons

Predeclare constant, ResNet18 and DINOv2 comparisons with common labels and grouped site/run splits. Keep repeated patch views in a single split. Fit label normalization only on training data. Record seed, checkpoint/hash/license, dependency versions, feature extraction/preprocessing, label units/band/window, training policy, hyperparameters, split hashes and exclusion rules.

Report RMSE/MAE by metric and terrain/site, variability across seeds, dataset counts and exclusions, available resource measurements, inference latency and failures. Report synthetic and real evaluations separately. Do not tune on the test set. Claimed improvements must be supported by matched experiments.

## Maps and navigation

First evaluate maps and routes offline with fixed endpoints, masks and a uniform-cost baseline. Record path length, predicted cost, measured cost when valid, coverage/unknown regions and failure. Physical motion needs separate approval and prior relevant validation; local safety retains authority.

## Required record

Store `experiments/<timestamp>_<platform>_<purpose>/` with manifest, commands, configs/hashes, evidence and classification. Store derived analysis in `results/<experiment_id>/`. Include date/commit/dirty state, machine/software, robot/simulator, environment, parameters, sensor/calibration/split provenance, path/time/energy/resources where applicable, success/failure and notes. Use `not_collected` or `not_applicable` with reasons; never invent values. Keep raw data immutable and reference its hash/storage location.
