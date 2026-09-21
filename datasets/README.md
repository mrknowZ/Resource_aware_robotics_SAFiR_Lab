# Dataset organization

Store future datasets under `real/<site>/<run_id>/` and `synthetic/hercules/<environment>/<run_id>/`, with derived patches/features referenced by manifests. These are conventions, not claims that datasets exist. Keep raw recordings under existing rosbags paths or approved external storage and record hashes.

Every derived sample requires patch/run/site/platform identity, timestamp, image/pose/calibration provenance, label validity and split assignment. No repeated view or neighboring overlapping patch should leak across train/test partitions. Do not merge synthetic and real labels without an explicit experiment.

Bulk data remains excluded by default; authorize uploads and select LFS patterns deliberately. Historical ROS recordings are already in Git LFS. See ../docs/guides/DATA_MANAGEMENT.md and ../docs/status/EXPERIMENT_PROTOCOL.md.
