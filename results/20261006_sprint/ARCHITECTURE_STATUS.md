# Current architecture and validation status

```mermaid
flowchart LR
    A[HERCULES UAV/front RGB + IMU\npaired synthetic captures] --> B[1.5 m patches, 0.3 m spacing\nMz / Momega labels]
    B --> C[ResNet18, DINOv2, DINOv3\nstrict location test: supported]
    C --> D[Predicted Mz cost map]
    S[UAV depth survey] --> E[Obstacle/height grid\ngeometry: partial validation]
    D --> F[Fixed-goal path planner\nreproduced offline]
    E --> F
    F --> G[Matched simulated drives\nvibration: supported on one track]
    G --> H[Outcome labels\n53 drives / 671 windows]
    E --> I[Pre-drive area/clearance\nnot validated end-to-end]
    H -.-> J[Pre-drive time / speed / tilt heads\nheld-out test pending]
    P[Substep wheel counters\nT0–T7 FAIL] -.-> K[Battery-energy Mp\nunavailable in simulation]
    R[Jackal asphalt + grass\nexploratory field labels] -.-> T[Real aerial terrain model\nneeds interleaved sites + UAV]
    F -.-> U[Frontier / resource reserve\noriginal-plan integration open]
```

Solid arrows show built data flow; dotted arrows point to an unvalidated or unfinished gate. Simulation results are not field results. The planner's energy and tilt layers are placeholders and do not represent validated physical risk or battery use.
