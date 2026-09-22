# [Handler & H] Cluster

> 22 nodes · cohesion 0.11

## Key Concepts

- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- [state_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L181) (4 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L81) (3 connections)
- [poller()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L103) (3 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L746) (3 connections)
- [imu_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L109) (3 connections)
- [quat_rpy()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L75) (3 connections)
- **BaseHTTPRequestHandler** (2 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L274) (2 connections)
- [_spawn_off()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L49) (2 connections)
- [load_spawn()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L65) (2 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L812) (2 connections)
- [snap_orthomap()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L83) (2 connections)
- [.log_message()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L271) (1 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L292) (1 connections)
- [Husky-local -> Drone-local translation (NED m) from settings.json.      simGetVe](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L50) (1 connections)
- [log1p band power of vertical acceleration -- the Mz proxy.      Mirrors the labe](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L82) (1 connections)
- [camera_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L158) (1 connections)
- [.log_message()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L743) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
    class H {
        +telemetry_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)

## Audit Trail

- EXTRACTED: 52 (90%)
- INFERRED: 6 (10%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
