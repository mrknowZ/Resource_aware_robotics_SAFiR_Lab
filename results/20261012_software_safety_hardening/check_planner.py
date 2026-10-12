"""Replay a saved real map offline with HEAD and working-tree planner; no inference/motion."""
import hashlib,json,subprocess,sys,time,types
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root))
from ml.costmap import costmap
old=types.ModuleType('audit_head_costmap');exec(subprocess.check_output(['git','show','HEAD:ml/costmap/costmap.py'],text=True),old.__dict__)
p=root/'results/20261010_s3_deployment/r1_Mz';s=json.loads((p/'routes_summary.json').read_text());a=np.load(p/'costmap.npz');z=a['cost'];cell=float(a['cell']);x0=float(a['x0']);y0=float(a['y0']);rr,cc=np.nonzero(np.isfinite(z))
def near(pt):
 r,c=int((pt[1]-y0)/cell),int((pt[0]-x0)/cell);i=np.argmin((rr-r)**2+(cc-c)**2);return int(rr[i]),int(cc[i])
start,goal=near(s['start_odom']),near(s['goal_odom']);out={}
for phase,mod in [('before_HEAD',old),('after',costmap)]:
 out[phase]={}
 for name,cost,weight in [('shortest',np.where(np.isfinite(z),0.,np.nan),1.),('least_cost',z,.2)]:
  t=time.perf_counter();path,val=mod.dijkstra(cost,start,goal,cell,distance_weight=weight);elapsed=time.perf_counter()-t
  xy=np.array([[x0+(c+.5)*cell,y0+(r+.5)*cell] for r,c in path]);seg=np.hypot(*np.diff(xy,axis=0).T);v=np.array([z[r,c] for r,c in path]);length=float(seg.sum());integ=float((.5*(v[1:]+v[:-1])*seg).sum())
  observed=dict(length_m=round(length,2),mean_pred=round(integ/length,4),integral_pred=round(integ,3))
  assert observed==s[name],(name,observed,s[name])
  out[phase][name]=dict(**observed,cells=len(path),path_sha256=hashlib.sha256(json.dumps(path).encode()).hexdigest(),seconds=elapsed)
for name in ('shortest','least_cost'):assert out['before_HEAD'][name]['path_sha256']==out['after'][name]['path_sha256']
out['shape']=list(z.shape);out['frame']='recording-local odometry; not globally navigable';out['distance_weight_note']='0.2 is source default; saved summary does not record it; reproduces all saved metrics'
Path(__file__).with_name('planner_replay.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
