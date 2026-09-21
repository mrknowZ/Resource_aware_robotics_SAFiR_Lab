# Terrain-awareness ML workspace

See ../docs/plans/RESEARCH_SCOPE.md and ../docs/reference/REPOSITORY_MAP.md. Implement the paper's ResNet18 baseline and a DINOv2 extension after data validation. Implemented preparation: terrain_costs label math, data_readiness bag audit, aerial_features planar patch pipeline and traversability baseline. Tests and fixture smoke runs do not constitute research evaluation. Folder names do not establish trained capabilities.

Keep math/data/model code independent of ROS. Record dependencies before adding them; no ML package installation or training is performed by the scope update. Existing energy/JAFAR directories are deferred placeholders.
