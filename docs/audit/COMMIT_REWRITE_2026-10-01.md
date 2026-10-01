# Commit history rewrite — 2026-10-01 (AI-attribution trailers removed)

**Why:** the user's standing rule is no AI attribution in commits. Two commits from the 2026-09-28 outdoor-session work
(`233263a`, `b1af0ef`, made on the field branch and merged into `main`) carried `Co-Authored-By: Claude …` and
`Claude-Session: …` trailers. Found while preparing the push the user asked for; the user chose to clean both `main` and
the field branch (2026-10-01).

**Method (as on 2026-09-20):** every commit of `b603b11..main` was rebuilt with `git commit-tree`: same tree, parents
remapped, author and committer identity and raw dates unchanged, message unchanged except the removed trailer lines. No
checkout (Git LFS objects never touched). Verified before moving any ref: all 18 commits have identical trees,
identities, dates and parent counts; messages differ only by the removed lines; final tree identical; zero attribution
lines left. Then `main` was moved (`git update-ref`, old value checked) and pushed normally (`b603b11..a6fe2af`), and
`field/outdoor-s1-20260926` was force-pushed with a lease (`b1af0ef → 9abbfd9`, tree identical).

**Backups (local only, never pushed; ask before deleting):** `backup/pre-attribution-rewrite-20261001` (old `main`,
`c914235`) and `backup/field-outdoor-s1-pre-rewrite-20261001` (old field branch, `b1af0ef`).

**Release tag moved (user's choice, 2026-10-01):** `field-outdoor-s1-20260926` (the GitHub release with the session-1
data) was force-updated with a lease from `233263a` to the cleaned `c7591f0` (identical files). Afterwards none of the 9
branches and tags on GitHub reaches either old commit (checked with `git merge-base --is-ancestor`). GitHub may still
serve the old commits by direct ID until it garbage-collects them; no branch or tag shows them. The release itself
could not be checked from here (private repository, `gh` not set up): open its page once to confirm its files.

**References updated:** the commit IDs cited in `docs/HANDOFF.md`, `results/20260928_momega_eval/RESULTS.md`,
`results/20260930_costmap_heldout/RESULTS.md`, `results/20260930_costmap_drive_test/WORKLOG.md`,
`results/20261001_bev_vs_drone/RESULTS.md` and `WORKLOG.md` now use the new IDs. Older committed versions of files keep
the old IDs; use this table to translate.

| Old | New | Subject | Change |
|---|---|---|---|
| `4613951` | `4613951` | Add an end-of-session handoff page and the rule to keep it current | unchanged |
| `233263a` | `c7591f0` | Jackal outdoor session 1 (2026-09-26): cleaned data, analysis and field tools | trailers removed |
| `b1af0ef` | `9abbfd9` | Record outdoor session 1 in status, experiment log and signal audit | trailers removed |
| `e27da13` | `4336ea3` | Merge remote-tracking branch 'origin/field/outdoor-s1-20260926' | new parent |
| `9bd0714` | `267e0c9` | Record outdoor session 1 in the handoff and project brief; note the release download blocker | new parent |
| `9bb4039` | `51de251` | Graphify: refresh wiki and summaries after merging the outdoor field scripts | new parent |
| `c6b0f5f` | `8ca40c3` | Evaluate Momega (angular velocity) on the rock-track positive control | new parent |
| `7fef985` | `2e9b248` | Add cost maps and a Dijkstra planner; first maps on the held-out track | new parent |
| `f339ecd` | `48b8d22` | Add obstacle layer, drive planning and path following for the cost-map drive test | new parent |
| `1e763d4` | `5857351` | Drive test: the cost-map path is 95% smoother than the straight path (simulation) | new parent |
| `4d50733` | `583e2a6` | Fix rae drone up and Rig.place on Rural Australia | new parent |
| `85fddb9` | `9e60676` | BEV branch: front-camera logging, BEV homography, robust drone placement | new parent |
| `8fca673` | `fa44ed7` | BEV branch: captures done, paired drone/front datasets built | new parent |
| `a82504d` | `80d2df1` | Session 2 protocol for the Jackal; view-comparison script; review fixes | new parent |
| `b5fb5a8` | `52f018d` | Drone vs front-camera BEV on identical samples: both learn; drone ahead on new terrain once registered | new parent |
| `c4c88ca` | `1f0a4b5` | Plan: predict trajectory outcomes from the drone view; scope decision D-016 | new parent |
| `f17c563` | `d705ea3` | Outcome labels from existing drives: tilt follows terrain; sim speed controller overspeeds downhill | new parent |
| `c914235` | `a6fe2af` | Step 2: per-tick control log and LiDAR logging; the simulated Husky cannot brake gradually | new parent |
