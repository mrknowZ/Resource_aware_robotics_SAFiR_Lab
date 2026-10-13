#!/usr/bin/env python3
"""Measure the endpoint fix on existing steady real points; never overwrite labels."""
import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from jackal_patch_study import ROOT, SESSIONS, gpu, gpu_labels, sha, write_json
from build_outdoor_patch_labels import read_table, cumdist
from output_safety import guard_outputs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'datasets/20261012_raw_image_dataset/points.csv')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(); guard_outputs([a.out]); a.out.mkdir(parents=True)
    torch=gpu(); points=list(csv.DictReader(open(a.source))); records=[]
    sources={str(a.source):sha(a.source)}
    for rec,folder in SESSIONS.items():
        op=folder/'tables/platform__odom.csv.gz'; ip=folder/'tables/sensors__imu_0__data_raw.csv.gz'
        od,im=read_table(op),read_table(ip); sources[str(op)]=sha(op); sources[str(ip)]=sha(ip)
        s=cumdist(od['x'],od['y']); su,ix=np.unique(s,return_index=True); tu=od['t'][ix]
        q=[r for r in points if r['rec']==rec and int(r['steady']) and r['surface']]
        pos=np.array([float(r['s_m']) for r in q])
        tc,ta,tb=[np.interp(pos+v,su,tu) for v in (0,-.75,.75)]
        half=(tb-ta)/2
        old=gpu_labels(im,list(zip(tc-half,tc+half)),torch)
        new=gpu_labels(im,list(zip(ta,tb)),torch)
        for r,o,n,c,start,end in zip(q,old,new,tc,ta,tb):
            records.append(dict(point_id=r['point_id'],recording=rec,shift_s=float(c-(start+end)/2),
                old_Mz=o['Mz'],new_Mz=n['Mz'],delta_Mz=n['Mz']-o['Mz'],
                old_Momega=o['Momega'],new_Momega=n['Momega'],delta_Momega=n['Momega']-o['Momega'],
                old_reproduction_error_Mz=o['Mz']-float(r['Mz']),
                old_reproduction_error_Momega=o['Momega']-float(r['Momega']),
                t_start=n['t_start'],t_end=n['t_end']))
    with open(a.out/'points.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    report={}
    for rec in SESSIONS:
        rr=[r for r in records if r['recording']==rec]
        report[rec]={'n':len(rr)}
        for col in ('shift_s','delta_Mz','delta_Momega','old_reproduction_error_Mz','old_reproduction_error_Momega'):
            x=np.array([r[col] for r in rr]); report[rec][col]=dict(abs_median=float(np.median(abs(x))),abs_p95=float(np.quantile(abs(x),.95)),abs_max=float(np.max(abs(x))),rms=float(np.sqrt(np.mean(x*x))))
    write_json(a.out/'summary.json',dict(domain='real',sources_sha256=sources,source_sha256=sha(__file__),results=report))
    lines=['# Explicit-endpoint label sensitivity (REAL Jackal)','',
        'Same 523 steady, surface-labelled historical raw-image points; GPU recomputation. No new model training in this diagnostic.',
        'Old labels are reproduced before comparing the corrected interval. Original datasets remain unchanged.','',
        '| recording | n | max timing shift s | Mz change RMS | Mz change max | Momega change RMS | old Mz reproduction max |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for rec,r in report.items():
        lines.append(f"| {rec} | {r['n']} | {r['shift_s']['abs_max']:.6f} | {r['delta_Mz']['rms']:.6f} | {r['delta_Mz']['abs_max']:.6f} | {r['delta_Momega']['rms']:.6f} | {r['old_reproduction_error_Mz']['abs_max']:.6g} |")
    lines+=['','These are label differences, not a causal explanation of model accuracy. See the separate matched scale/BEV training experiment.']
    (a.out/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__': main()
