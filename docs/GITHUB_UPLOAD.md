# GitHub project snapshot

Upload requested on 2026-09-11 to the existing project repository:
https://github.com/mrknowZ/Resource_aware_robotics_SAFiR_Lab

The snapshot includes current code, documentation, diagrams, Graphify outputs,
experiment evidence and logs, results, generated J100 assets, and ROS recordings.
Existing local commits are preserved. ROS `.db3` and `.mcap` files use Git LFS;
install Git LFS and run `git lfs pull` after cloning to retrieve recordings.

Excluded: reproducible ROS build/install trees, local runtime and test caches,
Python bytecode, Git internals and machine-specific IDE settings. External
HERCULES/Unreal installations and datasets outside this repository are not part
of the snapshot. Generated J100 assets retain their existing third-party notice.

This upload changes the previous metadata-only policy for ROS bags in Git:
recording payloads are now stored in GitHub LFS under the user's explicit upload
instruction. LFS storage and download quotas apply to the repository owner.

Upload checks cover candidate file sizes, common credential patterns, Git object
integrity and LFS pointers. They do not establish ROS or simulator correctness;
no simulation or physical robot is started for the upload.
