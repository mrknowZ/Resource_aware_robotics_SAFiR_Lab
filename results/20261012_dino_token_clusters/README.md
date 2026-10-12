# 20261012_dino_token_clusters

**What:** Addendum K (preregistered): do DINO appearance groups (k-means on frozen patch tokens, ≈ 9 cm squares)
explain vibration WITHIN a surface, beyond knowing the surface type? REAL Jackal, steady patches (v6), GPU.

**Made by:** `scripts/field/dino_token_clusters.py` (run with `.venv-terrain/bin/python`, `HF_HUB_OFFLINE=1`; 13 s on GPU).

**Open first:** `RESULTS.md`, `cluster_examples.png`, `cluster_map.png`.

**Conclusion: NO.** Preregistered test (DINOv2, k = 8, Mz): within session 3 FAIL (RMSE 0.200 → 0.247 with
clusters), other days FAIL (0.177 → 0.183). DINOv3 k = 8 helped within session 3 (0.200 → 0.173, PASS) but hurt on
other days (FAIL), so it does not hold up. Mω: no change.

**What the groups are (looked at by eye):** grass; packed-gravel pattern; smooth asphalt; asphalt with cracks or
texture; a fine paving-like texture. So DINO does see differences inside asphalt, but they do not go with vibration
in a repeatable way: within s3 asphalt the "smooth" group is the highest Mz overall (0.40) yet the lowest inside one
40 m block (0.24); on 26 Sep (s1) the groups are equal (0.27). The apparent "smooth asphalt = low vibration" in the
pooled table comes from the day (most s1 patches are in that group and s1 has lower Mz), not from the look.

**Checks:** scaling of the cluster shares inspected per fold (max |z| ≤ 6.3, no blow-up); rerun gave identical numbers.
Caveat: the mosaic is 2.5 cm/px upsampled, so some fine "textures" may be image processing rather than ground.
