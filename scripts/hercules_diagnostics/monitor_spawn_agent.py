import json
import os
from pathlib import Path

import unreal


OUT_PATH = Path("/home/holetown/resource_aware_exploration/log/hercules_spawn_monitor.json")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def trace_ground_z(x_cm, y_cm):
    hit = unreal.SystemLibrary.line_trace_single(
        unreal.EditorLevelLibrary.get_editor_world(),
        unreal.Vector(x_cm, y_cm, 1_000_000.0),
        unreal.Vector(x_cm, y_cm, -1_000_000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True,
        [],
        unreal.DrawDebugTrace.NONE,
        True,
    )
    if hit is not None and bool(hit.to_tuple()[0]):
        return float(hit.to_tuple()[4].z)
    return None


def read_active_settings():
    settings_path = Path("/home/holetown/Documents/AirSim/settings.json")
    if not settings_path.exists():
        return {}
    with settings_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def tick(dt):
    world = unreal.EditorLevelLibrary.get_editor_world()
    player_starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    ps_info = []
    for ps in player_starts:
        loc = ps.get_actor_location()
        ps_info.append({
            "name": ps.get_name(),
            "x_cm": round(float(loc.x), 2),
            "y_cm": round(float(loc.y), 2),
            "z_cm": round(float(loc.z), 2),
        })

    cfg = read_active_settings()
    vehicle_info = {}
    for name in ["Husky1", "Drone1"]:
        if name in cfg.get("Vehicles", {}):
            vehicle_info[name] = {
                "x_m": cfg["Vehicles"][name].get("X"),
                "y_m": cfg["Vehicles"][name].get("Y"),
                "z_m": cfg["Vehicles"][name].get("Z"),
            }

    husky_ground = trace_ground_z(0.0, 0.0)
    drone_ground = trace_ground_z(300.0, 0.0)

    payload = {
        "player_starts": ps_info,
        "ground_z_cm": {
            "Husky1": husky_ground,
            "Drone1": drone_ground,
        },
        "spawn_settings": vehicle_info,
    }
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


state = {"handle": None}
state["handle"] = unreal.register_slate_post_tick_callback(tick)
print("Monitoring agent started. The spawn and PlayerStart state is being logged to:")
print(OUT_PATH)
