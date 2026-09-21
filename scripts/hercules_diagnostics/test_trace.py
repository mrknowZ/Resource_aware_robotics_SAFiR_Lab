import unreal
import time

world = unreal.EditorLevelLibrary.get_editor_world()
print(f"=== TEST TRACE ON MAP: {world.get_name()} ===")

tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
ts = tilesets[0] if tilesets else None

def trace(x, y):
    h = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, 1000000),
        unreal.Vector(x, y, -1000000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if h is not None:
        tup = h.to_tuple()
        if tup[0]:
            return float(tup[4].z)
    return None

state = {'ticks': 0}
def tick(dt):
    state['ticks'] += 1
    if state['ticks'] < 30:
        return
    zh = trace(0.0, 0.0)
    zd = trace(300.0, 0.0)
    print(f"GROUND TRACE: Husky(0,0)={zh} cm, Drone(300,0)={zd} cm")
    unreal.unregister_slate_post_tick_callback(state['handle'])
    unreal.SystemLibrary.quit_editor()

state['handle'] = unreal.register_slate_post_tick_callback(tick)
