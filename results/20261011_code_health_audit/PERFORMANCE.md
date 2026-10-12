# Performance observations

Same machine/interpreter, OPENBLAS_NUM_THREADS=1 for bounded numeric checks. CPU implementations have no GPU backend; no large image job or research training. Timings are single-run observations, affected by caches/concurrent tests. No comparable older throughput logs were established: **no >20% regression verdict is justified**. No optimization performed. Peak RAM/model inference/full image cutting not benchmarked.

| Task / input | Before seconds | After seconds | Observed change |
|---|---:|---:|---:|
| Mz_one_window_s | 0.000323 | 0.000255 | -21.0% |
| saved_metrics_s | 0.025836 | 0.010085 | -61.0% |
| lidar_one_patch_s | 0.029710 | 0.029438 | -0.9% |
| planner shortest, 918×466 | 0.271568 | 0.283395 | +4.4% |
| planner least_cost, 918×466 | 0.297572 | 0.296526 | -0.4% |

Mz: one real ~3 s window; metric recomputation: 3 models × 3 seeds × 885 rows; LiDAR: one real patch, 16 scans, 5,657 selected points (scan filtering included). Source numerical kernels are unchanged. Repeated, isolated trials are required before interpreting timing differences.
