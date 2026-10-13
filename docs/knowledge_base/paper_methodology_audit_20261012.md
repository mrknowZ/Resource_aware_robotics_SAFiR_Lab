# Paper/BEV/window audit — 2026-10-12

Follow-up solutions: `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md`. Centre spacing is not
camera distance; chassis dimensions are not the full footprint. A smaller Jackal crop shortens
the vibration interval, so scaling images alone is not a complete fix. Solutions remain proposed.

## What happened
The paper's ≤5 m view selection was being conflated with patch/window size; existing summaries
also overclaimed exact reproduction, the absence of battery-target training, and why near views
show little drone advantage. The raw-image extension was described too simply as unprocessed images.

## Cause and discovery
Read the local Fortin v2 PDF and visually inspected equations and Figure 3, then checked source and
saved result values. BEV exists in both domains. Raw front-frame DINO tokens retain full-image context
and geometry-based selection; the UAV branch still rectifies images. There is no established matched
BEV-on/off ablation in the inspected evidence. Sim p15w2 windows extend beyond the image patch.

New source finding: `scripts/field/raw_image_dataset.py:track_points` uses the distance-midpoint
timestamp to centre a time window whose duration comes from endpoint timestamps. Under variable speed
its IMU interval differs from the interval used for steadiness. Read-only raw-odometry calculation on
steady labelled points found maximum shifts of 50.458 ms (R1, n=386) and 11.813 ms (R2, n=137).
Impact on predicted metrics is unmeasured; this is not evidence of the main cause of failed Mz transfer.
The main patch builder instead uses the endpoint time midpoint; its spatial centre deviation under
variable speed remains unquantified.

## Resolution and open fix
Corrected interpretation is recorded in the audit; historical reports/data were preserved. No code,
labels, datasets or models were changed. Future raw-image fix: separate spatial centre time from
IMU interval midpoint, preserve previous artifacts, test sensitivity on identical samples. Do not
claim that changing windows will produce the paper's aerial advantage. Compare BEV and perspective
on identical data, model, views and splits; keep whole-image context separate.

## Evidence
`results/20261012_paper_methodology_audit/RESULTS.md` contains the paper-to-code trace, simulation and
real metrics, Figure 3 interpretation, caveats and next gate. Graphify was current at audit start
(324 source hashes). This was an offline audit, not a fresh ML experiment.

## Subsequent authorized implementation
The same-day follow-up implemented the endpoint/image-centre repair and ran the paired scale/BEV
study. The no-code-change description above refers to the audit phase. See
`jackal_patch_repair_20261012.md` and `results/20261012_jackal_patch_repair_v1/ASSESSMENT.md`.
