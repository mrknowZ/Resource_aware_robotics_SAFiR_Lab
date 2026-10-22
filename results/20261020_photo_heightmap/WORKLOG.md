# WORKLOG — height map from the UAV photo alone (2026-10-20, SIMULATION)

1. The user asked for both: the existing depth-image height map and a photo-only estimate, compared.
2. Wrote `PROTOCOL.md` before any estimate.
3. Downloaded Depth Anything V2 Large (HF `depth-anything/Depth-Anything-V2-Large-hf`, revision `7581137e`,
   CC-BY-NC-4.0) into `~/.cache/huggingface`. It runs on the GPU (RTX PRO 6000); there was no CPU fallback.
4. `estimate.py`: photos C, E, W. Height r 0.86, 2 m slope r 0.09, segment grade r 0.54. Bug fixed: the flat-ground
   grade reference first used the SD instead of the RMS (3.18 → 3.32°).
5. `evaluate_photo.py`: 362 rows, the same for every model. Photo DEM energy 132–149 J vs speed 141 J and true 86 J.
6. `fig_compare.py` → `fig_photo_to_heightmap.png`. Checked: orientation matches (lake south in C); tree blocks visible.
7. RViz viewer extended (`scripts/predictor_input_rviz.py`, `config/rviz/predictor_inputs.rviz`): `/pred/terrain_photo`,
   and a 3-panel image (photo | height from photo | true height). Started with `rae predictor`.
