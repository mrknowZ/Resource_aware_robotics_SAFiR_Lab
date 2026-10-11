# Same spot, different vibration: is it the driving? (REAL, within-day pairs)

Pairs = two passes (> 5 s apart, different 10 m stretches) whose patch centres are < 0.5 m apart in the SAME
odometry frame. Driving artefacts (stop, sharp acceleration, joystick released) were already removed.
r = agreement of the two Mz readings (1 = identical ranking, 0 = no agreement). "steady" = both passes:
speed variation < 10 %, acceleration < 0.5 m/s², turning < 10 °/s, joystick range < 0.05 m/s.

## s1 — 159 pairs; 71% of its patches were driven steadily

Random patches of the same surface (no repeatability at all): r = -0.02, median |ΔMz| = 0.103

| pairs | n | r (agreement) | median abs ΔMz |
|---|---|---|---|
| all pairs | 159 | 0.26 | 0.101 |
| both steady | 53 | 0.17 | 0.089 |
| not both steady | 106 | 0.32 | 0.141 |
| same direction | 14 | -0.85 | 0.19 |
| opposite direction | 145 | 0.29 | 0.099 |
| same direction + both steady | 0 | – | – |
| within 2 min (little odometry drift) | 0 | – | – |
| more than 5 min apart | 33 | 0.01 | 0.109 |
| same dir + steady + within 2 min | 0 | – | – |
| centres < 0.2 m apart | 22 | 0.15 | 0.09 |

Which difference between the two passes goes with a bigger |ΔMz|? (Spearman; 0 = none, 1 = strong)

| factor | Spearman |
|---|---|
| speed difference | 0.36 |
| speed variation (max of pair) | 0.40 |
| acceleration (max) | 0.44 |
| turn rate (max) | 0.35 |
| joystick range (max) | 0.14 |
| heading difference | 0.02 |
| time between passes | -0.32 |
| centre distance | 0.08 |

## s2 — 254 pairs; 85% of its patches were driven steadily

Random patches of the same surface (no repeatability at all): r = -0.02, median |ΔMz| = 0.197

| pairs | n | r (agreement) | median abs ΔMz |
|---|---|---|---|
| all pairs | 254 | 0.02 | 0.188 |
| both steady | 205 | 0.01 | 0.188 |
| not both steady | 49 | 0.13 | 0.172 |
| same direction | 16 | -0.04 | 0.108 |
| opposite direction | 230 | 0.02 | 0.195 |
| same direction + both steady | 16 | -0.04 | 0.108 |
| within 2 min (little odometry drift) | 134 | -0.2 | 0.188 |
| more than 5 min apart | 33 | -0.15 | 0.272 |
| same dir + steady + within 2 min | 0 | – | – |
| centres < 0.2 m apart | 38 | -0.24 | 0.178 |

Which difference between the two passes goes with a bigger |ΔMz|? (Spearman; 0 = none, 1 = strong)

| factor | Spearman |
|---|---|
| speed difference | -0.17 |
| speed variation (max of pair) | -0.14 |
| acceleration (max) | -0.24 |
| turn rate (max) | -0.13 |
| joystick range (max) | -0.04 |
| heading difference | 0.07 |
| time between passes | 0.13 |
| centre distance | 0.01 |

## s3r1 — 93 pairs; 52% of its patches were driven steadily

Random patches of the same surface (no repeatability at all): r = 0.02, median |ΔMz| = 0.192

| pairs | n | r (agreement) | median abs ΔMz |
|---|---|---|---|
| all pairs | 93 | 0.64 | 0.089 |
| both steady | 29 | -0.0 | 0.059 |
| not both steady | 64 | 0.58 | 0.123 |
| same direction | 14 | -0.45 | 0.226 |
| opposite direction | 72 | 0.69 | 0.081 |
| same direction + both steady | 0 | – | – |
| within 2 min (little odometry drift) | 41 | 0.89 | 0.081 |
| more than 5 min apart | 39 | 0.28 | 0.089 |
| same dir + steady + within 2 min | 0 | – | – |
| centres < 0.2 m apart | 8 | 0.42 | 0.08 |

Which difference between the two passes goes with a bigger |ΔMz|? (Spearman; 0 = none, 1 = strong)

| factor | Spearman |
|---|---|
| speed difference | 0.37 |
| speed variation (max of pair) | 0.19 |
| acceleration (max) | 0.16 |
| turn rate (max) | 0.36 |
| joystick range (max) | 0.11 |
| heading difference | -0.36 |
| time between passes | 0.17 |
| centre distance | -0.09 |

## s3r2 — 14 pairs; 53% of its patches were driven steadily

Random patches of the same surface (no repeatability at all): r = -0.0, median |ΔMz| = 0.153

| pairs | n | r (agreement) | median abs ΔMz |
|---|---|---|---|
| all pairs | 14 | -0.34 | 0.155 |
| both steady | 5 | – | – |
| not both steady | 9 | 0.05 | 0.241 |
| same direction | 0 | – | – |
| opposite direction | 14 | -0.34 | 0.155 |
| same direction + both steady | 0 | – | – |
| within 2 min (little odometry drift) | 14 | -0.34 | 0.155 |
| more than 5 min apart | 0 | – | – |
| same dir + steady + within 2 min | 0 | – | – |
| centres < 0.2 m apart | 2 | – | – |

Which difference between the two passes goes with a bigger |ΔMz|? (Spearman; 0 = none, 1 = strong)

| factor | Spearman |
|---|---|
| speed difference | -0.07 |
| speed variation (max of pair) | 0.62 |
| acceleration (max) | 0.18 |
| turn rate (max) | 0.86 |
| joystick range (max) | nan |
| heading difference | -0.15 |
| time between passes | 0.67 |
| centre distance | 0.41 |

