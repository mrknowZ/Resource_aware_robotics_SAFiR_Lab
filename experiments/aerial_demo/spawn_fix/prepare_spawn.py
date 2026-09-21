import unreal, json, time, shutil
from pathlib import Path
out=Path('/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix')
settings=Path('/home/holetown/Documents/AirSim/settings.json')
world=unreal.EditorLevelLibrary.get_editor_world()
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(0,0,8000),unreal.Rotator(-80,0,0))
state={'t':0,'hits':0}
def trace(x,y):
 h=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(x,y,1000000),unreal.Vector(x,y,-1000000),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
 if h is not None and h.to_tuple()[0]:return float(h.to_tuple()[4].z)
def tick(dt):
 state['t']+=dt
 if state['t']<20:return
 try:
  a,b=trace(0,0),trace(300,0)
  if a is None or b is None:
   if state['t']>100:
    (out/'status.json').write_text(json.dumps({'status':'no_ground_hit','seconds':state['t']}))
    unreal.unregister_slate_post_tick_callback(state['handle'])
   return
  state['hits']+=1
  if state['hits']<30:return
  stamp=str(time.time_ns())
  shutil.copy2(settings,out/('settings.before.'+stamp+'.json'))
  cfg=json.loads(settings.read_text())
  cfg['Vehicles']['Husky1']['Z']=-a/100-0.6
  cfg['Vehicles']['Drone1']['Z']=-b/100-15
  settings.write_text(json.dumps(cfg,indent=2)+'\n')
  (out/'status.json').write_text(json.dumps({'status':'ground_confirmed_settings_updated','ground_z_cm':{'Husky1':a,'Drone1':b},'spawn_z_ned_m':{n:cfg['Vehicles'][n]['Z'] for n in ['Husky1','Drone1']},'seconds':state['t']},indent=2))
  unreal.unregister_slate_post_tick_callback(state['handle'])
  unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_play_simulate()
 except Exception as e:
  (out/'error.txt').write_text(repr(e))
  unreal.unregister_slate_post_tick_callback(state['handle'])
state['handle']=unreal.register_slate_post_tick_callback(tick)
