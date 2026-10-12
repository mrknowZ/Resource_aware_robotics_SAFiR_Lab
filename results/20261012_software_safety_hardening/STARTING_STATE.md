# Starting state — continuation of uncommitted audit

User requested folder date 20261012; client date 2026-10-11 America/Toronto. No commits/pushes or physical motion authorized.

## git status --short
```
 M config/field/j100_0751_recording.json
 M docs/HANDOFF.md
 M docs/SAFIR_MASTER_EXECUTION_PLAN.md
 M docs/knowledge_base/evaluation.md
 M docs/knowledge_base/tooling.md
 M graphify-out/COMPASS.md
 M graphify-out/GRAPH_REPORT.md
 D graphify-out/cache/3b700a829b866a31a0779e95b635198106ea43cc414deb358882d49dc10995cf.json
 D graphify-out/cache/4169fdfecaef69173d42cf716ba8f9f1035772621a77d97d5b2ef371a942238d.json
 D graphify-out/cache/47e7b2274cfce977eb3cef21d1df3ed2297e8c30047194bf9e2bb6ad1634f2fe.json
 D graphify-out/cache/8ffe6933140b13bfd2d494789b6b239cf8871b180a9cbb34bedbc078b222fb02.json
 M graphify-out/graph.compact.txt
 M graphify-out/graph.html
 M graphify-out/graph.json
 M graphify-out/intelligence.json
 M graphify-out/metadata.json
 M graphify-out/source_hashes.json
 M graphify-out/wiki/OPEN.md
 M graphify-out/wiki/[Battery_&_synth()]_Cluster.md
 M graphify-out/wiki/[FirstMotionWatchdog_&_StopPhaseHarness]_Cluster.md
 M graphify-out/wiki/[Grid_&_run()]_Cluster.md
 D graphify-out/wiki/[Listener_&_count()]_Cluster.md
 M graphify-out/wiki/[OPEN_&_load()]_Cluster.md
 M graphify-out/wiki/[ValueError_&_sha256()]_Cluster.md
 M graphify-out/wiki/[analyze_capture()_&_main()]_Cluster.md
 D graphify-out/wiki/[audit_bag()_&_Samples]_Cluster.md
 D graphify-out/wiki/[build()_&_make_fixture()]_Cluster.md
 M graphify-out/wiki/[build_experiments_index()_&_search()]_Cluster.md
 M graphify-out/wiki/[close()_&_grid()]_Cluster.md
 M graphify-out/wiki/[main()_&_PathFollower]_Cluster.md
 M graphify-out/wiki/[main()_&_main()]_Cluster.md
 D graphify-out/wiki/[now()_&_main()]_Cluster.md
 D graphify-out/wiki/[path_&_convert()]_Cluster.md
 D graphify-out/wiki/[read_table()_&_cmd_patches()]_Cluster.md
 M graphify-out/wiki/[save()_&_load_dino_costmap()]_Cluster.md
 M graphify-out/wiki/[str_&_export_evaluation_artifacts()]_Cluster.md
 M graphify-out/wiki/[write()_&_stage_tables()]_Cluster.md
 M graphify-out/wiki/build().md
 M graphify-out/wiki/convert().md
 M graphify-out/wiki/index.md
 M graphify-out/wiki/load().md
 M graphify-out/wiki/path.md
 M graphify-out/wiki/read_table().md
 M graphify-out/wiki/save().md
 M graphify-out/wiki/sha256().md
 M graphify-out/wiki/write().md
 M scripts/field/README.md
 M scripts/field/build_paired_view_datasets.py
 M scripts/field/cut_front_camera_patches.py
 M scripts/field/front_camera_model.py
 M scripts/field/tests/test_record_outdoor.py
 M scripts/tests/README.md
?? graphify-out/cache/5e962878388547ffa6645f3b7e29804f35825bd273123bab4858909425a570e2.json
?? graphify-out/cache/8ed2e5b5515eed682ac49e0bc1f172a665dc71e4ac28f125c5c1a568cb1ce6ad.json
?? graphify-out/cache/9fefc507d57285c5ad680b98d257b7f3bf61ca425d09a01a9bd57cde98c3cef5.json
?? graphify-out/cache/a84a1f6132f8c05e6cb1bea18f9745b2f93200a81d9d5cb13f5c34261b238505.json
?? graphify-out/cache/cf5be9ef14bd2b28119d6a76e02c122ee1c57307859b7500f9100750e152d1a7.json
?? graphify-out/cache/dd80011c2b133ccbe767a9c7401f726ded7b28b346d4256d0d9459bfe4cf51b2.json
?? graphify-out/wiki/[Parameters_&_main()]_Cluster.md
?? graphify-out/wiki/[audit_bag()_&_Listener]_Cluster.md
?? graphify-out/wiki/[convert()_&_build_images_manifest()]_Cluster.md
?? graphify-out/wiki/[load_backbone()_&_solve()]_Cluster.md
?? graphify-out/wiki/[main()_&_load_calib()]_Cluster.md
?? graphify-out/wiki/[path_&_read_table()]_Cluster.md
?? results/20261011_code_health_audit/
?? scripts/field/tests/test_scientific_boundaries.py
```
## git branch --show-current
```
main
```
## git rev-parse HEAD
```
146e71fc95bbb950a184d45264e01b7d46e78ea5
```
## git diff --stat
```
 config/field/j100_0751_recording.json              |    2 +-
 docs/HANDOFF.md                                    |   56 +-
 docs/SAFIR_MASTER_EXECUTION_PLAN.md                |   20 +
 docs/knowledge_base/evaluation.md                  |   13 +
 docs/knowledge_base/tooling.md                     |   21 +
 graphify-out/COMPASS.md                            |    8 +-
 graphify-out/GRAPH_REPORT.md                       |   90 +-
 ...95b635198106ea43cc414deb358882d49dc10995cf.json |    1 -
 ...716ba8f9f1035772621a77d97d5b2ef371a942238d.json |    1 -
 ...21d1df3ed2297e8c30047194bf9e2bb6ad1634f2fe.json |    1 -
 ...789b6b239cf8871b180a9cbb34bedbc078b222fb02.json |    1 -
 graphify-out/graph.compact.txt                     |   81 +-
 graphify-out/graph.html                            |    8 +-
 graphify-out/graph.json                            | 6389 +++++++++++---------
 graphify-out/intelligence.json                     |   12 +-
 graphify-out/metadata.json                         |  532 +-
 graphify-out/source_hashes.json                    |   10 +-
 graphify-out/wiki/OPEN.md                          |  461 +-
 graphify-out/wiki/[Battery_&_synth()]_Cluster.md   |   13 +-
 ...stMotionWatchdog_&_StopPhaseHarness]_Cluster.md |   28 +-
 graphify-out/wiki/[Grid_&_run()]_Cluster.md        |   11 +-
 graphify-out/wiki/[Listener_&_count()]_Cluster.md  |   83 -
 graphify-out/wiki/[OPEN_&_load()]_Cluster.md       |   51 +-
 .../wiki/[ValueError_&_sha256()]_Cluster.md        |   62 +-
 .../wiki/[analyze_capture()_&_main()]_Cluster.md   |   13 +-
 .../wiki/[audit_bag()_&_Samples]_Cluster.md        |   64 -
 .../wiki/[build()_&_make_fixture()]_Cluster.md     |   61 -
 ...uild_experiments_index()_&_search()]_Cluster.md |   44 +-
 graphify-out/wiki/[close()_&_grid()]_Cluster.md    |   12 +-
 .../wiki/[main()_&_PathFollower]_Cluster.md        |   11 +-
 graphify-out/wiki/[main()_&_main()]_Cluster.md     |   13 +-
 graphify-out/wiki/[now()_&_main()]_Cluster.md      |  123 -
 graphify-out/wiki/[path_&_convert()]_Cluster.md    |   69 -
 .../wiki/[read_table()_&_cmd_patches()]_Cluster.md |   66 -
 .../wiki/[save()_&_load_dino_costmap()]_Cluster.md |   23 +-
 ...str_&_export_evaluation_artifacts()]_Cluster.md |   14 +-
 .../wiki/[write()_&_stage_tables()]_Cluster.md     |   27 +-
 graphify-out/wiki/build().md                       |  385 +-
 graphify-out/wiki/convert().md                     |  421 +-
 graphify-out/wiki/index.md                         |  572 +-
 graphify-out/wiki/load().md                        |  540 +-
 graphify-out/wiki/path.md                          |  699 +--
 graphify-out/wiki/read_table().md                  |  371 +-
 graphify-out/wiki/save().md                        |  491 +-
 graphify-out/wiki/sha256().md                      |  524 +-
 graphify-out/wiki/write().md                       |  497 +-
 scripts/field/README.md                            |   12 +-
 scripts/field/build_paired_view_datasets.py        |    6 +-
 scripts/field/cut_front_camera_patches.py          |    2 +
 scripts/field/front_camera_model.py                |   20 +-
 scripts/field/tests/test_record_outdoor.py         |    8 +
 scripts/tests/README.md                            |   18 +-
 52 files changed, 6898 insertions(+), 6163 deletions(-)
```
## git log -5 --oneline
```
146e71f Upload remaining result files and point to the screen-recording release
6666d3f Slope check: direction of travel matters, slope size does not; slope adds no predictive skill
984fc09 Mistakes-and-lessons page; same-spot repeatability explained; clean-label retraining
a46b250 Repository clean-up: archive leftovers, dataset index, folder READMEs
4001df2 Index all 72 field scripts in scripts/README.md; add clean-up plan
```

## Baseline recorded before source edits
406 passed / 0 failed / 2 skipped (before_main.xml:272; before_labels.xml:42; before_extra.xml:92+2 skips). Golden 88 hashes and values reproduce; planner replay saved in planner_replay.json. Existing audit files will not be overwritten.

Final Git check: HEAD advanced externally during this session from 146e71fc95bbb950a184d45264e01b7d46e78ea5 to 5d1d394ab092fb73d56f9cb67060aba885c4a3f1 (paper-comparison documentation and one knowledge-base lesson only). This agent issued no commit/push and did not revert that commit. Safety-hardening changes remain uncommitted; tested code was unaffected.
