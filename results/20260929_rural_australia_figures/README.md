# results/20260929_rural_australia_figures/ — what the Husky felt on the Rural Australia road (simulation)

Figures of one HERCULES road run on RuralAustralia_Example_01 (capture
`experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture`, 2026-09-24), made on 2026-09-29 to explain why this
area was not used for training.

| File | What it shows |
|---|---|
| `ra_imu_along_road.png` | Vertical acceleration and pitch rate along the road (genuine IMU updates), south-east vs north-west section |
| `ra_mz_per_2m.png` | Vibration label Mz per 2 m window (start and stop windows grey, excluded) |
| `ra_vs_rock_track_mz.png` | The same Mz scale against the rock test track: the whole road is smoother than the track's "smooth" strip |
| `ra_camera_views.png` | What the drone saw: both sections look like the same asphalt at capture height |
| `make_figures.py` | Makes all four figures from the capture and its `check_20260926_013725.json` (label-default Welch, 1–15 Hz) |

**Reading:** over the whole sections, Mz is about 3.8× higher on the north-west one (9–21 m: 0.00194) than on the
south-east one (1–7 m: 0.00051; one spectrum per section, label-default Welch, `check_20260926_013725.json`); the 2 m
windows point the same way. Both values are far below the rock track's "smooth" strip (≈ 0.012), and the two sections
look alike from the drone, so the visual cue is weak; the area was never used to train a model.
**Run:** `.venv-terrain/bin/python results/20260929_rural_australia_figures/make_figures.py` from the repository root.
**Limits:** simulation, one run, one road; the 3.8× ratio depends on the PSD settings (`scripts/check_capture.py` notes 6.6×
with a fixed 128-sample window).
