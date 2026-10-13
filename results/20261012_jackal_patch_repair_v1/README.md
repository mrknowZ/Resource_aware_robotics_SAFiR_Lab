# Real Jackal paired patch/window study

Start with ASSESSMENT.md for interpretation and RESULTS.md for all scores.
PROTOCOL.json freezes data selection and the initial training budget; extension_head600.json
records the validation-guided head-budget amendment before test-score inspection.
DATA_CHECK.json and INPUT_HASHES.json record sample checks and sensor provenance.
VALIDATION.md records implementation checks; window_sensitivity/ isolates the timing correction.

Data: datasets/20261012_jackal_patch_repair_v1/ (real, exploratory registration).
Weights: models/20261012_jackal_patch_repair_v1/; original fits and 600-epoch heads retained separately.
Training source snapshot: study_at_head_extension.py. The final runner additionally validates
report sample identities and refuses replacing reports. No scientific training change was made
while the extension ran.

This is an offline perception experiment on recorded Jackal data, not a navigation trial.
Planner, path coverage, mission success, mission time and trial energy are not applicable.
Per-fit computation times are in fit JSON files; hardware/software are in training manifests.
Peak CPU/RAM/GPU utilization, power and temperature were not continuously recorded.
No simulator or physical robot was controlled by this study.
