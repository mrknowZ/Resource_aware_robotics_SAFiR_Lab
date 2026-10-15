# 20261015_summary — results page data (SIMULATION, Lake_Showcase)

Data tables behind the results page "Lake Simulation Results" (claude.ai artifact
https://claude.ai/artifact/ATZtDSv6x8vgKTqT6sArWe, private until shared). `results_page.html` is the page source.
Each CSV was exported from the result files named in its row of the page's Sources:
- `speed_by_controller.csv`, `vibration_by_controller.csv`, `readings_by_surface_speed.csv`:
  from `../20261014_sim_readings/lake/{nobrake_,chatter_,}readings_segments.csv`;
- `predictor_scores.csv`, `shading_vs_slope.csv`: from `../20261015_predictor/`;
- `explorer_missions.csv`, `elevation_check.csv`: from `../20261015_explorer/`.
Energy is modelled (Husky A200 battery model). This is not a Jackal result.
