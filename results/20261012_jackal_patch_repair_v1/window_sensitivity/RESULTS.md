# Explicit-endpoint label sensitivity (REAL Jackal)

Same 523 steady, surface-labelled historical raw-image points; GPU recomputation. No new model training in this diagnostic.
Old labels are reproduced before comparing the corrected interval. Original datasets remain unchanged.

| recording | n | max timing shift s | Mz change RMS | Mz change max | Momega change RMS | old Mz reproduction max |
|---|---:|---:|---:|---:|---:|---:|
| s3r1 | 386 | 0.050458 | 0.002082 | 0.012896 | 0.000368 | 4.99301e-06 |
| s3r2 | 137 | 0.011813 | 0.001990 | 0.011896 | 0.000303 | 4.9498e-06 |

These are label differences, not a causal explanation of model accuracy. See the separate matched scale/BEV training experiment.
