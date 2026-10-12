# Battery energy per driven path — REAL Jackal (paper Mp summed over a path)

Script: `scripts/field/battery_path_energy.py`. Battery V and I from `platform/mcu/status/power` (1 Hz). Figure: `battery_paths.png`.

| path | day | length m | time s | speed m/s | battery energy kJ | idle W | mean W | J/m total | J/m driving | motor J/m (check) | main surface | mix |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s1_p00 | 26 Sep | 59 | 113 | 0.53 | 9.4 | 58 | 83 | 159 | 48 | 53 | asphalt | asphalt:100% |
| s1_p01 | 26 Sep | 44 | 85 | 0.52 | 9.1 | 58 | 107 | 205 | 94 | 85 | asphalt | asphalt:100% |
| s1_p02 | 26 Sep | 61 | 116 | 0.53 | 11.4 | 58 | 98 | 187 | 77 | 60 | asphalt | asphalt:100% |
| s1_p03 | 26 Sep | 62 | 115 | 0.54 | 11.8 | 58 | 102 | 190 | 83 | 63 | asphalt | asphalt:100% |
| s1_p04 | 26 Sep | 34 | 68 | 0.50 | 7.7 | 58 | 114 | 228 | 112 | 83 | no patches |  |
| s2_p00 | 4 Oct | 59 | 110 | 0.53 | 12.7 | 59 | 116 | 216 | 105 | 99 | grass | grass:100% |
| s2_p01 | 4 Oct | 60 | 113 | 0.53 | 14.2 | 59 | 126 | 239 | 127 | 130 | grass | grass:100% |
| s2_p02 | 4 Oct | 56 | 106 | 0.54 | 11.6 | 59 | 110 | 205 | 95 | 98 | grass | grass:100% |
| s2_p03 | 4 Oct | 15 | 28 | 0.52 | 3.5 | 59 | 122 | 237 | 122 | 124 | grass | grass:100% |
| s2_p04 | 4 Oct | 16 | 30 | 0.52 | 4.0 | 59 | 132 | 253 | 139 | 139 | no patches |  |
| s3r1_p00 | 7 Oct R1 | 285 | 537 | 0.53 | 52.4 | 56 | 98 | 184 | 79 | 81 | asphalt | asphalt:70% concrete:11% gravel_loose:10% gravel_packed:3% transition:7% |
| s3r1_p01 | 7 Oct R1 | 264 | 509 | 0.52 | 50.1 | 56 | 98 | 189 | 82 | 84 | gravel_packed | asphalt:6% concrete:10% grass:12% gravel_loose:5% gravel_packed:53% transition:15% |
| s3r1_p02 | 7 Oct R1 | 75 | 144 | 0.52 | 16.1 | 56 | 112 | 214 | 108 | 109 | no patches |  |
| s3r1_p03 | 7 Oct R1 | 94 | 179 | 0.52 | 20.1 | 56 | 112 | 214 | 108 | 113 | no patches |  |
| s3r1_p04 | 7 Oct R1 | 114 | 219 | 0.52 | 26.1 | 56 | 120 | 230 | 122 | 128 | no patches |  |
| s3r2_p00 | 7 Oct R2 | 153 | 286 | 0.54 | 32.8 | 54 | 115 | 214 | 113 | 118 | grass | grass:100% |

Battery driving energy vs motor energy over all 16 paths: Pearson r = 0.998; ratio (sum) = 1.00.

Caution: the battery power is logged once per second, and the absolute battery scale is not validated
(`results/20261011_energy_audit/`: integrated current is 2.1–3.4× the BMS charge drop). Comparisons between paths are supported.
