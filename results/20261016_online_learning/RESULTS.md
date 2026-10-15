# Online learning — results (SIMULATION, Lake_Showcase, 2026-10-15)

Protocol frozen before the missions: [PROTOCOL.md](PROTOCOL.md) (commit `3802581e`). Scores: `scores.json`,
`RESULTS_TABLE.md`. Chart: `learning.png`. Runs: `experiments/20261015_1737*`–`_1853*_explore_B4_{off,on}{east,centre,west}/`
(each has RUN_RECORD.md, legs.csv, screen.mp4, decision screenshots, drone videos). Energy is **modelled** (the Husky
A200 battery model applied to the real driven motion). This is not a Jackal result.

## Result: success under the frozen rule
| Pooled over 3 starts | Learning OFF | Learning ON |
|---|---|---|
| Energy prediction error, legs 5+ (mean absolute) | **13.5 %** (24 legs) | **5.7 %** (29 legs) |
| Time prediction error, legs 5+ | 2.7 % | 2.3 % |
| Energy error, legs 1–2 (before learning has data) | 22.3 % | 24.6 % |
| Returned home within 40 kJ | 3/3 | 3/3 |
| Water cells driven | 0 | 0 |

- **Energy error drops by more than half** once a few legs have been driven. The fixed model over-predicts energy by
  about 10 %; the learned energy factors settle at 0.82–0.94.
- **Time** was already predicted well (the smooth speed controller holds the speed), so learning helps only a little
  there.
- **Safety is unchanged:** every mission returned home, with no water.
- **Area, per start (one run each):** the ON missions drove more legs and covered more area. Energy used was about
  the same (34.7 vs 34.6 kJ).

  | Start | OFF (m²) | ON (m²) |
  |---|---|---|
  | east | 4599 | 5647 |
  | centre | 3975 | 4426 |
  | west | 4844 | 5050 |

  A likely reason: the over-cautious fixed energy estimate stops exploring early. With one run per start, this is an
  observation, not a tested claim.

## Learned at the end of each ON mission
| Start | Legs | Time factor (grass / sand) | Energy factor (grass / sand) | Mz (grass / sand) |
|---|---|---|---|---|
| east | 16 | 1.00 / 1.00 | 0.88 / 1.00 | 0.0208 / 0.0258 |
| centre | 12 | 1.01 / 0.99 | 0.91 / 0.82 | 0.0276 / 0.0432 |
| west | 13 | 0.99 / 0.91 | 0.90 / 0.94 | 0.0209 / 0.0258 |

A sand factor at exactly 1.00 or 0.0258 means little sand was driven, so the starting value is kept.

## Problems met (kept, not hidden)
- **Centre ON, one leg STUCK** where the map said drivable. It was flagged and excluded from learning and errors.
- **West ON placement failed twice.** The drone was overhead but 2.3 m too low, and `Rig.place` closes only the
  horizontal gap. Fixed by raising the drone to 20 m first. The failed attempts are kept as
  `experiments/20261015_18*_explore_B4_onwest_FAILED_placement/`.
- **Leftover processes:** a crashed test run had left its screen recorder and resource logger running. They were
  found and stopped, and placement now happens before recording starts.

## Limits
- One mission per start and condition; no confidence intervals. The paths differ after leg 1, so OFF and ON are
  compared on the legs each actually drove.
- The energy "truth" is the battery model applied to real motion, so learning corrects the planner's
  simplifications, not the battery model.
- One simulated map.
- Disk: these runs used about 1.5 GB of media; 29 GB are free.
