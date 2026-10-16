# Trajectory geometry

`geometry.py` implements geometric discovered-area, obstacle-distance and slope predictors and LiDAR label helpers. It uses NumPy and explicit frame conversion between AirSim NED and east/north/up. See its module docstring for label definitions. The CLI is `scripts/geometric_predictors.py`; evaluation outputs belong in `results/`. Code existence does not establish predictive validity.
