"""Work Package 5: Map and Route Evaluation.

Provides 2D terrain costmap generation from DINO spatial representations,
multi-patch stitching, 8-connected A* planning comparing uniform vs DINO routes,
and publication-ready visualization and metrics generation.
"""

from .costmap import (
    DEFAULT_RESOLUTION_M,
    MIN_ACCEPTABLE_VARIANCE,
    costmap_to_world_coords,
    load_dino_costmap,
    stitch_costmap_patches,
)
from .planner import (
    euclidean_distance,
    manhattan_distance,
    octile_distance,
    plan_astar,
)
from .visualize import export_evaluation_artifacts

__all__ = [
    "load_dino_costmap",
    "stitch_costmap_patches",
    "costmap_to_world_coords",
    "plan_astar",
    "octile_distance",
    "manhattan_distance",
    "euclidean_distance",
    "export_evaluation_artifacts",
    "DEFAULT_RESOLUTION_M",
    "MIN_ACCEPTABLE_VARIANCE",
]
