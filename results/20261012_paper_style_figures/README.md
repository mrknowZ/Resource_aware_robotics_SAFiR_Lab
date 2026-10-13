# Paper-style simulation and real Jackal figure pack

Open **figures.pdf**: five pages, also exported individually as PNG and vector PDF.

1. `01_model_comparison`: vibration/angular-motion model errors and constant baselines. Simulation held-location results versus two real Jackal holdouts, separate panels and scales.
2. `02_distance_curves`: Figure 3-style historical ResNet18 front-camera range curves with UAV references. Real labels include per-bin view counts; simulation includes the source confidence interval.
3. `03_simulation_images`: matched historical simulated Husky UAV/front-BEV patches. No simulated perspective arm exists in this comparison.
4. `04_real_images`: recorded Jackal UAV/BEV/perspective patches, first held-out example per terrain. Perspective grey border masks areas outside the shared ground polygon.
5. `05_real_scale_sensitivity`: corrected real Jackal 0.5/1/1.5 m study, baseline-relative vibration error by backbone/view.

These are our project results, not copied paper measurements. Simulation is not real-world validation.
Historical range experiments differ from the corrected October 12 experiment. Native errors cannot be
compared directly across robots/domains/label bands. Small spatial test groups and uncertain ground
registration prevent strong superiority claims. No new Figure 5 physical route trial is implied.

Sources and selected patch IDs: SOURCES.json (SHA-256 hashes). Image selection does not depend on
model errors. Source metrics were read directly; no invented values, curves or image enhancements.
Rendering uses Matplotlib/Pillow on CPU: small static plots and existing thumbnails, no heavy image
processing, feature extraction, training or inference. No GPU computation was needed for this export.

Reproduce with `rae paper-figures` (refuses to replace a completed pack). Script:
`scripts/paper_style_figures.py`. All five PNGs were visually inspected for layout and labeling.
