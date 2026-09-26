# simulation/hercules/assets_cc0/ — CC0 ground textures (git-ignored, local only)

Four photoscanned ground materials, each as a zip and an unpacked folder (colour, normal, displacement,
ambient-occlusion maps and a `.blend`, at 1K PNG): `Grass004`, `Gravel023`, `Ground054`, `Rock030`. About
143 MB in total.

**This folder is git-ignored** (`.gitignore`: `simulation/hercules/assets_cc0/`). It exists only on this
desktop and is not backed up by git. This README is ignored by the same rule: to track it, the rule has to
become `simulation/hercules/assets_cc0/*` plus `!simulation/hercules/assets_cc0/README.md` (git cannot
re-include a file inside an ignored directory), or the file must be added with `git add -f`.

- Used by: `../validation_env/make_landscape_heightmap.py`, which reads the displacement maps to give each
  landscape band its roughness (measured displacement std: Ground054 0.104, Grass004 0.144, Gravel023 0.150,
  Rock030 0.220, from that script's docstring).
- Licence: CC0 according to the folder name and the heightmap script. The download source is not recorded
  in the repository; the names match the ambientCG catalogue (unverified).
- To restore on another machine: download the same four materials (1K PNG) again and unpack them here.

Related: [`../validation_env/README.md`](../validation_env/README.md) · [`../README.md`](../README.md)
