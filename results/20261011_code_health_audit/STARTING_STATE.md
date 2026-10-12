# Starting state — 2026-10-11 America/Toronto

Before audit artifacts: tracked modifications 0; untracked Git entries 0. Ignored evidence is not counted as untracked status. No commit/push authorized.

## `git status`
```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```
## `git branch --show-current`
```
main
```
## `git rev-parse HEAD`
```
146e71fc95bbb950a184d45264e01b7d46e78ea5
```
## `git log --oneline -20`
```
146e71f Upload remaining result files and point to the screen-recording release
6666d3f Slope check: direction of travel matters, slope size does not; slope adds no predictive skill
984fc09 Mistakes-and-lessons page; same-spot repeatability explained; clean-label retraining
a46b250 Repository clean-up: archive leftovers, dataset index, folder READMEs
4001df2 Index all 72 field scripts in scripts/README.md; add clean-up plan
2f9087f Refresh Graphify graph after the 2026-10-11 scripts and results
a512ecf Save result records of 2026-10-02..10 that were never committed
3f28c2e Data audit, camera mount from depth, LiDAR session registration, prior-map tests
94c5de8 Planner safety layers fail closed
7f69231 Addendum F results: route-level energy within 5.5 %; drone slope adds nothing; fused energy gain not confirmed on a new field
a1affdf Preregister addendum F: fused new-field test, exploratory drone slope, route-level model
cce8156 Add GPU-first rule to AGENTS.md
4eca856 GPU drone terrain slope (RAFT plane+parallax); gate A borderline: rho 0.47-0.48 at 1.5 m, 0.51-0.53 at 3 m
62d24d8 Addendum E results: drone+front fusion beats surface type for energy; drone/front verdict robust to camera mount
754e823 Preregister addendum E: drone photogrammetry geometry, drone+front fusion, camera-mount sensitivity
a55ddd5 Commit missing ml/trajectory/geometry.py and the 2026-10-06 drone-lane scripts; add 2026-10-10 repo audit
b15cccb Week 9 record: session-3 drone data, verification, training, front camera and route results
1d8fd6c Route figures from the drone video for vibration, bumpiness and energy (paper Fig. 5 style)
bbedf04 Real-data paper Table I, Fig. 3 and Fig. 4: drone advantage not reproduced; distance and blur trends reproduced
08c52d2 Front-camera BEV patches and paired drone/front datasets; preregister addendum D
```
## `git diff`
```
```
## `git diff --stat`
```
```
## `git describe --tags --abbrev=0`
```
power-validation-videos-20261006
```
## `git rev-list --left-right --count HEAD...@{upstream}`
```
0	0
```
