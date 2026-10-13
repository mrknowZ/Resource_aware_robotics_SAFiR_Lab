# Paper-style figure export — 2026-10-12

What happened: user requested paper-like figures for simulation and real-world results.
Cause of potential confusion: historical simulation uses 1.5 m / 2 s windows, historical real range
curves use older calibration, and the new controlled perspective/BEV comparison exists only for real data.
Found by tracing protocol manifests, table JSON and dataset domain fields before plotting.
Fix: five separately labeled figure pages; missing simulation perspective arm explicitly marked,
source SHA-256 and example selection recorded. Native scales and inference limits remain on captions.
Evidence: `results/20261012_paper_style_figures/{figures.pdf,README.md,SOURCES.json}`;
`scripts/paper_style_figures.py`, available via `rae paper-figures`. No models retrained or motion sent.
Visual inspection: front images are visibly stretched/low-detail compared with aerial patches;
this alone does not prove the cause of model errors. No claim of optimal patch size or BEV superiority.
