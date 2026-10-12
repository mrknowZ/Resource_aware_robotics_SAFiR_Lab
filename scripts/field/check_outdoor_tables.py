#!/usr/bin/env python3
"""Independent read-only checks on clean_v1 tables of bag 20260926T175216Z_s1_lane20m_passes (numpy only).
Usage: python3 scripts/field/check_outdoor_tables.py <clean_v1/tables dir> [summary.json]
Tables come from release field-outdoor-s1-20260926 (jackal_outdoor_s1_20260926_clean_v1_tables.tar).
Env OUT (json path) and SAMPLES (dir) set output locations.
"""
import numpy as np, csv, gzip, json, os
import sys
if __package__:
    from .output_safety import guard_outputs, consume_overwrite_flag
else:
    from output_safety import guard_outputs, consume_overwrite_flag
guard_outputs([os.environ.get('OUT', 'bag_checks.json'), os.environ.get('SAMPLES', 'samples')], overwrite=consume_overwrite_flag())
T=(sys.argv[1] if len(sys.argv)>1 else 'clean_v1/tables').rstrip('/')+'/'
def rd(n):
    with gzip.open(T+n+'.csv.gz','rt') as f:
        r=list(csv.reader(f))
    h=r[0]; cols={}
    for k,c in enumerate(h):
        vals=[row[k] if k<len(row) else '' for row in r[1:]]
        try: cols[c]=np.array([float(x) if x!='' else np.nan for x in vals])
        except ValueError: cols[c]=np.array(vals)
    cols['_hdr']=h; cols['_rows']=r[1:]; return cols
od=rd('platform__odom'); fb=rd('platform__motors__feedback'); pw=rd('platform__mcu__status__power')
bms=rd('platform__bms__state'); imu=rd('sensors__imu_0__data_raw'); gps=rd('sensors__gps_0__fix')
js=rd('platform__joint_states'); es=rd('platform__emergency_stop'); cmd=rd('joy_teleop__cmd_vel')
out={}; t=od['t']; v=np.abs(od['vx']); dt=np.diff(t,prepend=t[0])
out['duration_s']=round(float(t[-1]-t[0]),1); out['distance_m']=round(float((v*dt).sum()),1); out['moving_time_s']=round(float(dt[v>0.05].sum()),1)
e=[0.05,0.2,0.4,0.5,0.6,0.8,1.0,1.5,2.5]; h,_=np.histogram(v[v>0.05],bins=e)
out['speed_hist_s']={f'{e[i]}-{e[i+1]} m/s':round(float(h[i]*0.02),1) for i in range(len(h))}
yaw=np.unwrap(od['yaw']); mv=v>0.15; segs=[]; i=0; n=len(t)
while i<n:
    if not mv[i]: i+=1; continue
    j=i; s=v[i]; c=1
    while j+1<n and mv[j+1] and abs(yaw[j+1]-yaw[i])<np.radians(5) and abs(v[j+1]-s/c)<0.2*s/c: j+=1; s+=v[j]; c+=1
    L=float(np.hypot(od['x'][j]-od['x'][i],od['y'][j]-od['y'][i]))
    if L>=10: segs.append(dict(t0=round(float(t[i]),2),t1=round(float(t[j]),2),utc0=str(np.datetime64(int(t[i]*1e3),'ms')),dur_s=round(float(t[j]-t[i]),1),len_m=round(L,1),mean_v=round(float(v[i:j+1].mean()),3),v_cv=round(float(v[i:j+1].std()/v[i:j+1].mean()),3),heading_deg=round(float(np.degrees(od['yaw'][i])),1)))
    i=j+1
out['straight_segments_ge10m']=segs
P=pw['measured_voltages.0']*pw['measured_currents.0']; vi=np.interp(pw['t'],t,v)
out['power_parked_W']=round(float(P[vi<0.02].mean()),1); out['power_moving_gt0.3_W']=round(float(P[vi>0.3].mean()),1)
out['drive_I2_parked_A']=round(float(pw['measured_currents.2'][vi<0.02].mean()),2); out['drive_I2_moving_A']=round(float(pw['measured_currents.2'][vi>0.3].mean()),2)
out['min_total_I0_A']=round(float(np.nanmin(pw['measured_currents.0'])),3); out['min_drive_I2_A']=round(float(np.nanmin(pw['measured_currents.2'])),3)
out['battery_V_start_end']=[round(float(pw['measured_voltages.0'][0]),2),round(float(pw['measured_voltages.0'][-1]),2)]
out['bms_pct_start_end']=[round(float(bms['percentage'][0]),3),round(float(bms['percentage'][-1]),3)]
out['corr_bms_current_vs_mcu_I0']=round(float(np.corrcoef(np.interp(pw['t'],bms['t'],bms['current']),pw['measured_currents.0'])[0,1]),3)
fv=np.interp(fb['t'],t,v); Il=fb['drivers.0.current']; Ir=fb['drivers.1.current']
out['motor_I_min_A']=round(float(min(np.nanmin(Il),np.nanmin(Ir))),3)
# motor-electrical power proxy: (I_left+I_right)*V_batt at 50 Hz vs MCU drive current I2 at 1 Hz
Vb=np.interp(fb['t'],pw['t'],pw['measured_voltages.0']); I2_50=np.interp(fb['t'],pw['t'],pw['measured_currents.2'])
# compare 1 s means
sec=np.floor(fb['t']); u,inv=np.unique(sec,return_inverse=True); sm=np.bincount(inv,Il+Ir)/np.bincount(inv)
I2s=np.interp(u+0.5,pw['t'],pw['measured_currents.2']); out['corr_1s_motorIsum_vs_I2']=round(float(np.corrcoef(sm,I2s)[0,1]),3)
out['ratio_I2_over_motorIsum_moving']=round(float(np.median(I2s[np.interp(u,t,v)>0.3]/sm[np.interp(u,t,v)>0.3])),3)
b=np.arange(0,1.3,0.1); k=np.digitize(fv,b); tab={}
for q in np.unique(k):
    m=k==q
    if m.sum()>50: tab[f'{b[q-1]:.1f}-{b[q-1]+0.1:.1f}']=dict(I_left=round(float(np.nanmean(Il[m])),2),I_right=round(float(np.nanmean(Ir[m])),2),n=int(m.sum()))
out['motor_current_vs_speed']=tab
lanes=json.load(open(sys.argv[2] if len(sys.argv)>2 else 'results/20260926_jackal_outdoor_s1/summary.json'))['lanes']; per=[]
for L in lanes:
    m=(pw['t']>=L['t_start'])&(pw['t']<=L['t_end']); f=(fb['t']>=L['t_start'])&(fb['t']<=L['t_end'])
    per.append(dict(pass_=L['pass'],v=L['mean_speed'],len_m=L['path_m'],P_batt_W=round(float(P[m].mean()),1),P_sd=round(float(P[m].std()),1),n_power_samples=int(m.sum()),I_left=round(float(np.nanmean(Il[f])),2),I_right=round(float(np.nanmean(Ir[f])),2),motor_temp_max=round(float(max(np.nanmax(fb['drivers.0.motor_temperature'][f]),np.nanmax(fb['drivers.1.motor_temperature'][f]))),1)))
out['per_pass']=per
st={}
for nm,d in (('odom',od),('imu_raw',imu),('feedback',fb),('power',pw),('bms',bms),('gps',gps),('joint_states',js)):
    tt=d['t']; lag=d['t_bag']-tt; g=np.diff(tt)
    st[nm]=dict(rate_hz=round(len(tt)/(tt[-1]-tt[0]),2),bag_minus_header_ms_median=round(float(np.median(lag)*1e3),1),p99_ms=round(float(np.percentile(lag,99)*1e3),1),gaps_gt_0p2s=int((g>0.2).sum()),max_gap_s=round(float(g.max()),3))
out['streams']=st
iv=np.interp(imu['t'],t,v); out['imu_raw_az_parked_mean']=round(float(imu['az'][iv<0.02].mean()),3)
u_,c_=np.unique(gps['status.status'],return_counts=True); out['gps_status_counts']={str(int(a)):int(b) for a,b in zip(u_,c_)}
out['gps_cov_xx_median_m2']=float(np.median(gps['position_covariance.0'])); out['gps_latlon_mean']=[round(float(np.mean(gps['latitude'])),6),round(float(np.mean(gps['longitude'])),6)]
out['estop_true_count']=int((es['data']=='True').sum()); out['cmd_max_linear']=float(np.nanmax(np.abs(cmd['linear.x'])))
json.dump(out,open(os.environ.get('OUT','bag_checks.json'),'w'),indent=1); print(json.dumps(out,indent=1))
t0=lanes[0]['t_start']+10; t1=t0+60; S=os.environ.get('SAMPLES','samples'); os.makedirs(S,exist_ok=True)
for nm,d,tc in (('imu_0_data_raw',imu,'t'),('odom',od,'t'),('joint_states',js,'t'),('motors_feedback',fb,'t'),('power',pw,'t'),('cmd_vel',cmd,'t_bag'),('bms_state',bms,'t'),('gps_fix',gps,'t')):
    m=(d[tc]>=t0)&(d[tc]<=t1)
    with open(f'{S}/P1_60s_{nm}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(d['_hdr']); w.writerows([r for r,k in zip(d['_rows'],m) if k])
