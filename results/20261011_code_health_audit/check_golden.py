"""Read-only historical checks. Audit outputs only; no training or robot connections."""
import csv, hashlib, json, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/field')]
from front_camera_model import load_calib,camera_pose,rot,OPT2LINK,project
from build_outdoor_patch_labels import read_table
from ml.terrain_costs.labels import compute_mz
from lidar_patch_features import plane_feats
from ml.costmap.costmap import dijkstra
out=Path(__file__).parent
phase=sys.argv[1]
report={}; timings={}; refs=set()
def read(p):
 p=Path(p);refs.add(p);return json.loads(p.read_text())
def rows(p):
 p=Path(p);refs.add(p);return list(csv.DictReader(p.open()))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# Legacy mount parity at actual saved sample centres, independent old four-axis formula.
calpath=ROOT/'results/20261010_s3_front_camera/camera_calibration_used.json'
c=read(calpath); cal,_,_=load_calib(calpath)
D=read(ROOT/'datasets/20261010_jackal_s3_pair_drone/dataset.json')
F=read(ROOT/'datasets/20261010_jackal_s3_pair_front/dataset.json')
identity=lambda s:(s['patch_id'],s['Mz'],s['run_id'],s['site_id'],s.get('split'))
assert [identity(s) for s in D['samples']]==[identity(s) for s in F['samples']]
report['pairing']={'n':len(D['samples']),'identity_sha256':hashlib.sha256(json.dumps([identity(s) for s in D['samples']]).encode()).hexdigest(),'domain':D['domain']}
K=np.array([[600.,0,320],[0,600,240],[0,0,1]]) # explicitly fixture intrinsics for algebra parity only
Rr=rot(.02,-.01,.4);old_R=Rr@rot(np.radians(cal['mount_roll_deg']),np.radians(cal['mount_pitch_deg']),0)@OPT2LINK
old_C=np.array([1.,2.,0.])+Rr@np.array([cal['forward_offset_m'],0.,cal['height_m']])
R,C=camera_pose(cal,1.,2.,.4,.02,-.01)
assert np.array_equal(R,old_R) and np.array_equal(C,old_C)
report['camera']={'legacy_pose_exact':True,'calibration':str(calpath.relative_to(ROOT)), 'qualification':'algebra parity, not a full image recut'}
# One actual raw Mz label; saved window bounds have millisecond precision.
labpath=ROOT/'results/20261011_outcome_labels/s1/s1_patch_1p5m.csv'; labs=rows(labpath);r=labs[0]
impath=ROOT/'datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables/sensors__imu_0__data_raw.csv.gz'
refs.add(impath);im=read_table(impath);fs=1/np.median(np.diff(im['t']));lo,hi=float(r['t_start']),float(r['t_end'])
t0=time.perf_counter();v=compute_mz(im['az'],im['t'],fs,(hi-lo)/2,[(lo+hi)/2],freq_band=(1,20),smooth=False)[0];timings['Mz_one_window_s']=time.perf_counter()-t0
report['Mz']={'saved_raw':float(r['Mz_raw']),'recomputed_raw':float(v),'abs_error':abs(v-float(r['Mz_raw'])),'tolerance':1e-5,'n_labels':len(labs),'label_sd':float(np.std([float(q['Mz']) for q in labs]))}
assert report['Mz']['abs_error']<=1e-5
# Recompute RMSE/MAE from all saved predictions, all 3 models/seeds; verify fold groups.
ev=ROOT/'results/20261010_s3_front_camera/pair_drone_Mz';summ=read(ev/'summary.json');folds=read(ev/'folds.json')
for f in folds:
 a,b,c=map(set,(f['train_keys'],f['val_keys'],f['test_keys']));assert not(a&b or a&c or b&c)
report['evaluation']={}
t0=time.perf_counter()
for model in ('resnet18','dinov2','dinov3'):
 vals=[]
 for seed in (0,1,2):
  rec=[]
  for p in sorted(ev.glob(f'fold_*/{model}_s{seed}_ev/predictions.json')):rec+=read(p)
  assert len(rec)==885 and len({x['patch_id'] for x in rec})==885
  err=np.array([x[model]-x['target'] for x in rec]); const=np.array([x['constant']-x['target'] for x in rec])
  val={'seed':seed,'rmse':float(np.sqrt(np.mean(err**2))),'mae':float(np.mean(abs(err)))}
  ref=summ['models'][model]['per_seed'][seed]
  assert abs(val['rmse']-ref['rmse'])<1e-12 and abs(val['mae']-ref['mae'])<1e-12
  assert abs(np.sqrt(np.mean(const**2))-summ['constant']['rmse'])<1e-12
  vals.append(val)
 report['evaluation'][model]=vals
report['evaluation']['constant']=summ['constant'];timings['saved_metrics_s']=time.perf_counter()-t0
# Actual first LiDAR patch reconstruction using unchanged active feature algorithm.
tables=ROOT/'datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables';media=tables.parent/'media'
idx=rows(media/'lidar_index.csv');od=read_table(tables/'platform__odom.csv.gz');iq=read_table(tables/'sensors__imu_0__data.csv.gz')
for p in (tables/'platform__odom.csv.gz',tables/'sensors__imu_0__data.csv.gz'):refs.add(p)
q=tuple(iq[k] for k in ('qx','qy','qz','qw'));roll=np.arctan2(2*(q[3]*q[0]+q[1]*q[2]),1-2*(q[0]**2+q[1]**2));pitch=np.arcsin(np.clip(2*(q[3]*q[1]-q[2]*q[0]),-1,1))
st=np.array([float(x['t']) for x in idx]);sx=np.interp(st,od['t'],od['x']);sy=np.interp(st,od['t'],od['y']);yaw=np.unwrap(od['yaw'])
d=np.hypot(float(r['x'])-sx,float(r['y'])-sy);chosen=np.flatnonzero((d>=1.5)&(d<=8)&(st<float(r['t_start'])))
acc=[];t0=time.perf_counter()
for k in chosen:
 p=media/'lidar_npz'/f"{idx[k]['file']}.npz";refs.add(p)
 xyz=np.load(p)['xyz'].astype(float);R=rot(np.interp(st[k],iq['t'],roll),np.interp(st[k],iq['t'],pitch),np.interp(st[k],od['t'],yaw));W=xyz@R.T+[sx[k],sy[k],0]
 rr=np.hypot(xyz[:,0],xyz[:,1]);W=W[(rr>1)&(rr<9.5)]
 cs,sn=np.cos(float(r['yaw'])),np.sin(float(r['yaw']));dx=W[:,0]-float(r['x']);dy=W[:,1]-float(r['y']);f=dx*cs+dy*sn;l=-dx*sn+dy*cs;m=(abs(f)<=.75)&(abs(l)<=.75)
 if m.any():acc.append(np.c_[f[m],l[m],W[m,2]])
pts=np.vstack(acc);feat=plane_feats(*pts.T);timings['lidar_one_patch_s']=time.perf_counter()-t0
saved=rows(ROOT/'results/20261011_lidar_baseline/lidar_features_s1.csv')[0]
assert len(pts)==int(saved['n_points']) and len(acc)==int(saved['n_scans'])
errors={k:abs(v-float(saved[k])) for k,v in feat.items()};assert max(errors.values())<1e-10
report['lidar']={'patch_id':saved['patch_id'],'n_points':len(pts),'n_scans':len(acc),'max_error':max(errors.values()),'features':feat}
# Preserve actual offline route/map artifacts. Full replay is separate, explicitly not implied by hashes.
for p in (ROOT/'results/20261010_s3_deployment/r1_Mz').glob('*'):
 if p.suffix in ('.json','.npz'):refs.add(p)
report['planner']={'qualification':'artifact preservation only; offline planner unit suite run separately'}
# Hash sample image contents for the first real pair as well as manifests.
for dat,base in ((D,ROOT/'datasets/20261010_jackal_s3_pair_drone'),(F,ROOT/'datasets/20261010_jackal_s3_pair_front')):refs.add(base/dat['samples'][0]['image'])
hashes={str(p.relative_to(ROOT)):digest(p) for p in sorted(refs)}
(out/f'golden_{phase}.json').write_text(json.dumps({'checks':report,'timings':timings,'hashes':hashes},indent=2))
print(json.dumps({'checks':report,'timings':timings,'hashed_files':len(hashes)},indent=2))
