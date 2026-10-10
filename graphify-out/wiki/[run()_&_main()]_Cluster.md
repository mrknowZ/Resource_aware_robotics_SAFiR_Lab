# [run() & main()] Cluster

> 23 nodes · cohesion 0.16

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L134) (15 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L82) (9 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L107) (9 connections)
- [calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L1) (6 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L53) (5 connections)
- [ground_points()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L40) (4 connections)
- [score()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L69) (4 connections)
- [Flow](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L52) (4 connections)
- [heights()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L90) (4 connections)
- [plane_parallax()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L63) (4 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L30) (3 connections)
- [K_for()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L41) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L214) (3 connections)
- [patch_fit()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L97) (3 connections)
- [grad()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L63) (2 connections)
- [rect_H()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L46) (2 connections)
- [params (h, xc, pitch_m, roll_m, yaw_m); pose (x, y, yaw, roll, pitch); uv pixels](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L41) (1 connections)
- [__call__()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L58) (1 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L53) (1 connections)
- [FIXTURE (synthetic, labelled as such): textured ground tilted 5° uphill along +x](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L108) (1 connections)
- [Homography + decomposition + per-pixel gamma. Returns dict or None.](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L64) (1 connections)
- [Upward height (m, up to a per-pair constant) of each sampled pixel: −Z, Z = (d −](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L91) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py)

## Audit Trail

- EXTRACTED: 80 (83%)
- INFERRED: 16 (17%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
