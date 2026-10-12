# Split and data boundary audit — PASS

What happened: same-split duplicate IDs could collapse into dictionary entries, and malformed folds/targets could reach later pipeline steps. The block-fold writer could emit an empty test fold when k exceeded site count.
Cause: overlap checks alone did not establish unique sample identity, required metadata or nonempty partitions.
Fix: ml/data_readiness/boundaries.py validates unique/nonempty patch IDs, required run/site/group keys, finite selected targets and nonempty disjoint train/val/test groups. paper_protocol_cv uses it before constructing folds or loading merged sample dictionaries; pipeline.validate_splits and standalone regressors reject invalid samples. Paired/fused field builders reject duplicates before mapping and require aligned identities/labels/group fields. make_block_folds now rejects invalid k and missing/duplicate sample keys before writing.

Tests cover duplicates within a split, each pairwise train/val/test overlap, null/nonfinite/missing labels, missing group/ID, duplicate groups and empty partitions. data_repro.log, pair_duplicate_repro.log and block_fold_repro.log retain the failures; final_verified.xml/final_focused.log show the fixes.

No split assignments, group names, label definitions, seeds or thresholds changed for valid inputs. Duplicate groups within a partition are errors; test groups may legitimately recur across separately specified evaluation folds. These software checks do not establish spatial independence. Existing cross-day/same-site results remain cross-day/same-site.
