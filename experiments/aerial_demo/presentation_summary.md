COMPLETED:
- Husky + UAV simulation (user-reported existing baseline).
- UAV RGB image processed; capture provenance is in input/metadata.json when captured with capture_rgb.py.
- Frozen pretrained DINOv2 on CPU; patch embeddings, PCA and visual groups.
- Synthetic assigned cost map and illustrative image-grid A*.

CURRENT PIPELINE: UAV → RGB → DINOv2 → terrain features → [future sparse Husky labels] → traversability prior → planner.

NEXT STEP: Collect/derive sparse Husky traversability observations and associate them spatially with UAV DINO features.

SCIENTIFIC LIMITATION: DINO visual similarity is NOT equivalent to traversability. Traversability must later be learned/calibrated using robot experience or other valid labels. Costs are SYNTHETIC / MANUALLY ASSIGNED FOR PIPELINE VALIDATION; no real-world path validity is claimed.
