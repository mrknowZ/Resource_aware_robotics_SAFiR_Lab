# forest_verification — camera views of the forest map (no write-up)

**Date:** not in the name; files dated 2026-09-22 and first committed in `5cbf72f` (2026-09-22, "Add forest
environment setup, live telemetry, and capture tooling"). **Status: unverified.** There is no write-up and no
measurement file; what the images were meant to verify is not recorded. From the file names they appear to be
drone nadir and Husky front-camera views of the UE forest map, with and without material/view variants
(unverified).

## Contents

| File | What it is (from `file` and the name) |
|---|---|
| `drone_airborne_nadir.png` | PNG 1280×1280, drone nadir view while airborne |
| `drone_nadir_view.png` | PNG 1280×1280, drone nadir view |
| `drone_nadir_materials.png` | PNG 1280×1280, drone nadir view, materials variant |
| `husky_front_view.png` | PNG 1280×720, Husky front camera |
| `husky_front_materials.png` | PNG 1280×720, Husky front camera, materials variant |
| `drone_nadir.png` | **not a PNG**: 4,915,200 bytes = 1280×1280×3, i.e. a raw RGB buffer saved with a `.png` name (inferred from its size; `file` does not recognise it) |
| `husky_front.png` | **not a PNG**: 2,764,800 bytes = 1280×720×3, a raw RGB buffer (same inference) |

All files are tracked in git (the two raw buffers are stored as binary blobs). Related:
`../20260922_forest_env_check/`.
