import gzip,csv,sys
import numpy as np
S='datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables/'
def load(f,cols):
    r=csv.DictReader(gzip.open(S+f,'rt')); out={c:[] for c in cols}
    for row in r:
        for c in cols: out[c].append(float(row[c]))
    return {c:np.array(v) for c,v in out.items()}
fb=load('platform__motors__feedback.csv.gz',['t','drivers.0.measured_velocity','drivers.1.measured_velocity','drivers.0.current','drivers.1.current'])
im=load('sensors__imu_0__data_raw.csv.gz',['t','gz'])
R=0.098
wl=fb['drivers.0.measured_velocity']*R; wr=fb['drivers.1.measured_velocity']*R
gz=np.interp(fb['t'],im['t'],im['gz'])
mv=(wl+wr)/2>0.3
d=wr-wl
B=np.sum(d[mv]*gz[mv])/np.sum(gz[mv]**2)   # d = B*gz  -> effective track
print('moving samples',mv.sum(),'effective track B_eff %.3f m'%B, 'corr(d,gz) %.3f'%np.corrcoef(d[mv],gz[mv])[0,1])
L=[(float(r['t_start']),float(r['t_end']),r['surface']) for r in csv.DictReader(open('results/20261012_SAFIR_dataset/labels/labels_all.csv')) if r['recording']=='s3r1']
import collections as _c
def surf(a,b):
    c=_c.Counter(s for t0,t1,s in L if t0<b and t1>a); return c.most_common(1)[0][0] if c else 'none'
seg=[r for r in csv.DictReader(open('results/20261011_outcome_labels/s3r1/s3r1_segment_2p5m.csv')) if r['kind']=='pass']
by={}
rows=[]
for r in seg:
    m=(fb['t']>=float(r['t_start']))&(fb['t']<float(r['t_end']))&mv
    if m.sum()<50: continue
    wz_wheel=d[m]/B; res=np.mean(np.abs(wz_wheel-gz[m]))
    imb=np.mean(np.abs(fb['drivers.0.current'][m]-fb['drivers.1.current'][m]))
    rows.append((surf(float(r['t_start']),float(r['t_end'])),res,imb,float(r['Mz']),float(r['E_motor_J']),float(r['flag_turning'])))
import collections
g=collections.defaultdict(list)
for x in rows:
    if x[5]==0: g[x[0]].append(x)
print('straight segments: surface n  yaw-slip |wheel-gyro| rad/s median  | L-R current diff A median')
for k,v in sorted(g.items()):
    a=np.array([[x[1],x[2]] for x in v]); print('  %-14s %3d  %.4f   %.2f'%(k,len(v),np.median(a[:,0]),np.median(a[:,1])))
A=np.array([[x[1],x[3],x[4]] for x in rows if x[5]==0])
from statistics import mean
def sp(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return np.corrcoef(ra,rb)[0,1]
print('straight n=%d Spearman(yaw-slip, Mz)=%.2f  (yaw-slip, motor E)=%.2f'%(len(A),sp(A[:,0],A[:,1]),sp(A[:,0],A[:,2])))
