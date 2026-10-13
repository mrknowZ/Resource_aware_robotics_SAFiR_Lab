#!/usr/bin/env python3
"""Versioned real-Jackal scale/BEV study; GPU labels, image resampling and training.

rae jackal-study prepare|train|extend|report --tag 20261012_jackal_patch_repair_v1
No physical robot or simulator connection. Historical datasets are read-only.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts/field'))
from build_outdoor_patch_labels import read_table, cumdist
from front_camera_model import load_calib, camera_pose, project
from output_safety import guard_outputs
from ml.terrain_costs.windows import interval_indices

SCALES = (.5, 1., 1.5)
ARMS = ('drone', 'front_bev', 'front_perspective')
BASE = ROOT / 'datasets/20261010_jackal_s3_pair_drone'
FRONT = ROOT / 'datasets/20261010_jackal_s3_pair_front_all'
CAL = ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json'
FIELD = ROOT / 'datasets/field/20261007_jackal_outdoor_s3'
SESSIONS = {'s3r1': FIELD/'20261007T212358Z_j100_0751_s3_clean_v1',
            's3r2': FIELD/'20261007T220054Z_j100_0751_s3_clean_v1'}


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(2**20), b''):
            h.update(b)
    return h.hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def key(length, arm):
    return f'p{length:g}_{arm}'.replace('.', 'p')


def gpu():
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA required: no CPU fallback authorized for this experiment')
    torch.set_num_threads(4)
    torch.ones(1, device='cuda').sum().item()
    print('CUDA:', torch.cuda.get_device_name(0), flush=True)
    return torch


def spatial_roles(rows, block_m=20., margin=2.):
    """Label-blind split, buffered squares, same-frame ownership; no random patch split."""
    out, rejected = [], Counter()
    for r in rows:
        r = dict(r)
        xy = np.asarray(r['xy_yaw'][:2]); b = np.floor(xy/block_m).astype(int)
        edge = np.minimum(xy-b*block_m, (b+1)*block_m-xy).min()
        if edge < margin:
            rejected['spatial_edge_buffer'] += 1
            continue
        r['group'] = f"{r['recording']}_{b[0]}_{b[1]}"
        out.append(r)
    groups = sorted({r['group'] for r in out if r['recording']=='s3r1'},
                    key=lambda s: hashlib.sha256(('jackal-v1:'+s).encode()).hexdigest())
    if len(groups)<5:
        raise ValueError('insufficient R1 spatial groups')
    nv = max(1, round(len(groups)*.2)); nt = max(1, round(len(groups)*.2))
    roles = {g: 'val' if i<nv else 'spatial_test' if i<nv+nt else 'train' for i,g in enumerate(groups)}
    for r in out:
        r['split'] = roles[r['group']] if r['recording']=='s3r1' else 'external_test'
    owners = defaultdict(Counter)
    for r in out:
        for source in r['source_frames']:
            owners[source][r['split']] += 1
    owner = {f: sorted(c, key=lambda k: (-c[k], k))[0] for f,c in owners.items()}
    kept=[]
    for r in out:
        if all(owner[f]==r['split'] for f in r['source_frames']):
            kept.append(r)
        else:
            rejected['source_frame_split_conflict'] += 1
    return kept, dict(rejected)


def validate_roles(rows):
    sources=defaultdict(set)
    if len({r['patch_id'] for r in rows})!=len(rows):
        raise ValueError('duplicate patch identities')
    for role in ('train','val','spatial_test','external_test'):
        q=[r for r in rows if r['split']==role]
        if len(q)<10:
            raise ValueError(f'insufficient {role}: {len(q)}')
        for r in q:
            for f in r['source_frames']:
                sources[f].add(role)
    if any(len(v)>1 for v in sources.values()):
        raise ValueError('source frames leak across splits')
    mins={}
    for a,b in [('train','val'),('train','spatial_test'),('val','spatial_test')]:
        x=np.array([r['xy_yaw'][:2] for r in rows if r['split']==a])
        y=np.array([r['xy_yaw'][:2] for r in rows if r['split']==b])
        d=float(np.sqrt(((x[:,None]-y[None])**2).sum(2)).min())
        if d < 3.:
            raise ValueError('physical patch support overlaps across splits')
        mins[a+'_'+b]=d
    return mins


def gpu_labels(im, windows, torch):
    """Exactly the repository Welch estimator, batched by measured sample count on CUDA."""
    fs=1/np.median(np.diff(im['t'])); groups=defaultdict(list); out=[None]*len(windows)
    for i,(a,b) in enumerate(windows):
        lo,hi=interval_indices(im['t'],a,b)
        if hi-lo>256:
            raise ValueError('study expects <=256 samples; do not silently change Welch segmentation')
        groups[hi-lo].append((i,lo,hi))
    for n, members in groups.items():
        arr=np.stack([np.stack([im[k][lo:hi] for k in ('az','gx','gy')]) for _,lo,hi in members])
        if not np.isfinite(arr).all():
            raise ValueError('nonfinite raw IMU')
        x=torch.tensor(arr, dtype=torch.float64, device='cuda')
        w=torch.hann_window(n, periodic=True, dtype=torch.float64, device='cuda')
        p=torch.fft.rfft((x[:,0]-x[:,0].mean(1,keepdim=True))*w).abs().square()/(fs*w.square().sum())
        p[:,1:-1 if n%2==0 else None]*=2
        f=torch.fft.rfftfreq(n,1/fs,device='cuda',dtype=torch.float64); mask=(f>=1)&(f<=20)
        if int(mask.sum())<2:
            raise ValueError('insufficient in-band frequencies')
        mz=torch.log1p(torch.trapezoid(p[:,mask],f[mask].double(),dim=1)).cpu().numpy()
        mo=torch.sqrt(x[:,1].square()+x[:,2].square()).mean(1).cpu().numpy()
        freq=f[mask].cpu().numpy()
        for j,(i,lo,hi) in enumerate(members):
            a,b=windows[i]
            out[i]=dict(Mz=float(mz[j]),Momega=float(mo[j]),t_start=float(a),t_end=float(b),
                        imu_samples=n,duration_s=float(b-a),imu_center_t=float((a+b)/2),
                        first_bin_hz=float(freq[0]),last_bin_hz=float(freq[-1]),bin_spacing_hz=float(fs/n),
                        short_for_1hz=bool(b-a<1.))
    return out


def ground_grid(row,length,pixels=128):
    a=(np.arange(pixels)+.5)/pixels*length-length/2
    right,down=np.meshgrid(a,a); fw,lf=-down,-right
    x,y,yaw=row['xy_yaw']; c,s=np.cos(yaw),np.sin(yaw)
    return np.c_[x+c*fw.ravel()-s*lf.ravel(),y+s*fw.ravel()+c*lf.ravel(),np.zeros(pixels*pixels)]


def sample_gpu(image, uv, torch):
    import torch.nn.functional as F
    h,w=image.shape[:2]
    it=torch.as_tensor(image.copy(),device='cuda').permute(2,0,1)[None].float()/255
    grid=torch.tensor(uv,dtype=torch.float32,device='cuda')
    grid=grid/torch.tensor([w-1,h-1],device='cuda')*2-1
    out=F.grid_sample(it,grid[None],align_corners=True,mode='bilinear')[0]
    return out


def front_images(image, uv, torch):
    """Same source polygon; BEV warp vs masked perspective bbox, no extra RGB context."""
    bev=sample_gpu(image,uv,torch)
    corners=uv[[0,0,-1,-1],[0,-1,-1,0]]
    low,high=corners.min(0),corners.max(0)
    ax=(np.arange(128)+.5)/128
    u,v=np.meshgrid(low[0]+ax*(high[0]-low[0]),low[1]+ax*(high[1]-low[1]))
    grid=np.stack([u,v],-1)
    xy=torch.tensor(grid,device='cuda'); co=torch.tensor(corners,device='cuda')
    edges=torch.roll(co,-1,0)-co
    rel=xy[:,:,None,:]-co
    cross=edges[:,0]*rel[:,:,:,1]-edges[:,1]*rel[:,:,:,0]
    mask=(cross>=-1e-8).all(2)|(cross<=1e-8).all(2)
    perspective=sample_gpu(image,grid,torch)
    mean=torch.tensor([.485,.456,.406],device='cuda')[:,None,None]
    perspective=torch.where(mask[None],perspective,mean)
    return bev,perspective


def prepare(args, ds, out):
    import cv2
    from PIL import Image
    torch=gpu()
    guard_outputs([ds,out])
    ds.mkdir(parents=True); out.mkdir(parents=True)
    protocol=dict(domain='real',platform='Jackal_j100_0751',scales_m=SCALES,arms=ARMS,
        center_policy='existing paired centres; odometric distance endpoints around source centre time',
        nominal_source_spacing_m=.3,band_hz=[1,20],label_smoothing=False,
        images='128px source UAV subcrops; GPU 128px front crops from original RGB; 256px ResNet inputs',
        frame_selection='pre-traversal UAV check_err<=0.10m, prefer canonical then sharpness; front closest to 3m in 2-5m',
        split='R1 20m squares with 2m interior margin, deterministic 60/20/20 groups; R2 external holdout',
        quality='steady all scales; no IMU gaps >50ms; largest-scale geometry must fit',
        limitations=['front calibration estimated; independent 10cm ground registration not established',
                    'R1/R2 nearby fields, one day; historical test data, not newly unseen research evidence',
                    'small UAV crops inherit stored 128px sampling; no new full-resolution aerial information',
                    '0.5m spectral target has limited low-frequency support; exploratory',
                    'one canonical image per modality; no multiview or smoothing confound'],
        epochs=args.epochs,seeds=args.seeds,models=args.models,metrics=['Mz','Momega'],
        lr=5e-5,batch_size=256,selection='minimum R1 validation RMSE; no test-based choices',
        preprocessing='ImageNet mean/std for all arms; not paper minmax image preprocessing',
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in [BASE/'dataset.json',FRONT/'dataset.json',CAL]},
        source_sha256=sha(__file__),git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        device=torch.cuda.get_device_name(0))
    write_json(out/'PROTOCOL.json',protocol) # frozen before computing labels or seeing scores
    D=json.loads((BASE/'dataset.json').read_text()); FD=json.loads((FRONT/'dataset.json').read_text())
    if D['domain']!='real' or FD['domain']!='real':
        raise ValueError('real data required')
    F={r['patch_id']:r for r in FD['samples']}; cal,cal_status,_=load_calib(CAL)
    rows=[]; rejected=Counter(); label_windows=defaultdict(list); image_arrays=defaultdict(list)
    inputs={}
    for rec,folder in SESSIONS.items():
        tables=folder/'tables'; media=folder/'media'
        od=read_table(tables/'platform__odom.csv.gz'); im=read_table(tables/'sensors__imu_0__data_raw.csv.gz')
        att=read_table(tables/'sensors__imu_0__data.csv.gz'); info=read_table(tables/'sensors__camera_0__color__camera_info.csv.gz')
        cmd=read_table(tables/'joy_teleop__cmd_vel.csv.gz'); ct=cmd.get('t',cmd.get('t_bag'))
        t=od['t']; s=cumdist(od['x'],od['y']); su,ui=np.unique(s,return_index=True); tu=t[ui]
        acc=np.gradient(np.convolve(od['vx'],np.ones(10)/10,'same'),t)
        yr=np.degrees(np.gradient(np.unwrap(od['yaw']),t))
        q=[att['orientation.'+c] if 'orientation.'+c in att else att['q'+c] for c in 'xyzw']
        roll=np.arctan2(2*(q[3]*q[0]+q[1]*q[2]),1-2*(q[0]**2+q[1]**2))
        pitch=np.arcsin(np.clip(2*(q[3]*q[1]-q[2]*q[0]),-1,1))
        K=np.array([[info['k.0'][0],0,info['k.2'][0]],[0,info['k.4'][0],info['k.5'][0]],[0,0,1]])
        with gzip.open(media/'d435_color_frames.csv.gz','rt') as f:
            ft={int(r['frame']):float(r['t']) for r in csv.DictReader(f)}
        for p in tables.glob('*.csv.gz'):
            if p.name in ['platform__odom.csv.gz','sensors__imu_0__data_raw.csv.gz','sensors__imu_0__data.csv.gz',
                          'joy_teleop__cmd_vel.csv.gz','sensors__camera_0__color__camera_info.csv.gz']:
                inputs[str(p.relative_to(ROOT))]=sha(p)
        candidates=[r for r in D['samples'] if r['patch_id'].startswith(rec+'_')]
        for source in candidates:
            pid=source['patch_id']; centre=float(source['t']); sc=np.interp(centre,t,s)
            endpoints=[]; reason=None
            for length in SCALES:
                if sc-length/2<su[0] or sc+length/2>su[-1]:
                    reason='incomplete odometry'; break
                a,b=np.interp([sc-length/2,sc+length/2],su,tu)
                m=(t>=a)&(t<=b); v=od['vx'][m]; cm=(ct>=a)&(ct<=b)
                if (len(v)<5 or v.mean()<.2 or v.std()/v.mean()>=.10 or np.abs(acc[m]).max()>=.5
                    or np.abs(yr[m]).max()>=10 or cm.sum()<2 or np.ptp(cmd['linear.x'][cm])>=.05):
                    reason='nonsteady at one or more scales'; break
                try:
                    interval_indices(im['t'],a,b)
                except ValueError as e:
                    reason=str(e); break
                endpoints.append((a,b))
            if reason:
                rejected[reason]+=1; continue
            dvs=[v for v in source['views'] if v['lead_s']>0 and v['check_err_m']<=.10]
            dvs=sorted(dvs,key=lambda v:(not v.get('best',False),-v.get('sharpness',0)))
            if not dvs:
                rejected['no pre-drive UAV view passing 10cm robot-check proxy']+=1; continue
            dv=dvs[0]; dronepath=BASE/dv['image']
            if sha(dronepath)!=dv['patch_sha256']:
                raise ValueError('UAV source image hash mismatch')
            r=dict(patch_id=pid,recording=rec,xy_yaw=source['xy_yaw'],terrain=source['terrain'],
                   image_center_t=centre,distance_center_m=float(sc),uav_check_err_m=dv['check_err_m'],
                   uav_gsd_mm=dv['gsd_mm'],uav_source_image=str(dronepath.relative_to(ROOT)),
                   uav_source_sha256=sha(dronepath),domain='real')
            # The stored image centre/heading is preserved exactly, to avoid extrapolating old UAV crops.
            choices=[]
            for fv in F[pid]['views']:
                tt=ft[fv['frame']]
                if tt>=endpoints[-1][0]: continue
                Rc,C=camera_pose(cal,np.interp(tt,t,od['x']),np.interp(tt,t,od['y']),
                    np.interp(tt,t,np.unwrap(od['yaw'])),np.interp(tt,att['t'],roll),np.interp(tt,att['t'],pitch))
                dist=float(np.linalg.norm(np.array(r['xy_yaw'][:2])-C[:2]))
                if not 2<=dist<=5: continue
                uv,z=project(K,Rc,C,ground_grid(r,1.5))
                if (z<=.3).any() or uv[:,0].min()<1 or uv[:,1].min()<1 or uv[:,0].max()>info['width'][0]-2 or uv[:,1].max()>info['height'][0]-2:
                    continue
                choices.append((abs(dist-3),fv,tt,Rc,C,dist))
            if not choices:
                rejected['no common valid front frame 2-5m']+=1; continue
            _,fv,tt,Rc,C,dist=min(choices,key=lambda c:c[0])
            frontpath=media/'color_jpg'/f"{fv['frame']:06d}.jpg"
            r.update(front_frame=fv['frame'],front_time=tt,front_distance_m=dist,
                     front_source_image=str(frontpath.relative_to(ROOT)),front_source_sha256=sha(frontpath),
                     source_frames=['uav:'+dv['source_image_sha256'],f"front:{rec}:{fv['frame']}"])
            drone=np.asarray(Image.open(dronepath).convert('RGB')); front=cv2.imread(str(frontpath))[:,:,::-1].copy()
            for length,(a,b) in zip(SCALES,endpoints):
                n=128; ax=(np.arange(n)+.5)/n-.5
                u,v=np.meshgrid((.5+ax*length/1.5)*drone.shape[1]-.5,(.5+ax*length/1.5)*drone.shape[0]-.5)
                dimg=sample_gpu(drone,np.stack([u,v],-1),torch)
                uv,_=project(K,Rc,C,ground_grid(r,length)); uv=uv.reshape(n,n,2)
                bev,pers=front_images(front,uv,torch)
                for arm,img in zip(ARMS,[dimg,bev,pers]):
                    image_arrays[key(length,arm)].append(img.clamp(0,1).mul(255).round().byte().cpu().numpy())
                label_windows[rec].append((len(rows),length,a,b))
            rows.append(r)
        entries=label_windows[rec]
        labs=gpu_labels(im,[(a,b) for _,_,a,b in entries],torch)
        for (i,length,a,b),lab in zip(entries,labs):
            rows[i].setdefault('labels',{})[str(length)]=lab
        print(rec,'candidates',len(candidates),'accepted cumulative',len(rows),'rejections',dict(rejected),flush=True)
    write_json(out/'INPUT_HASHES.json',inputs)
    kept,splitreject=spatial_roles(rows); distances=validate_roles(kept)
    idx={r['patch_id']:i for i,r in enumerate(rows)}; inds=[idx[r['patch_id']] for r in kept]
    arrays={k:np.stack(v)[inds] for k,v in image_arrays.items()}
    np.savez_compressed(ds/'images.npz',**arrays)
    write_json(ds/'dataset.json',dict(domain='real',status='exploratory_registration_not_independently_validated',
        samples=kept,protocol_sha256=sha(out/'PROTOCOL.json'),images_sha256=sha(ds/'images.npz')))
    summary=dict(candidates=len(D['samples']),before_split=len(rows),retained=len(kept),
        counts=dict(Counter(r['split'] for r in kept)),groups={role:len({r['group'] for r in kept if r['split']==role}) for role in ('train','val','spatial_test','external_test')},
        rejected=dict(rejected),split_rejections=splitreject,minimum_cross_split_center_distance_m=distances,
        calibration_status=cal_status,label_statistics={})
    for length in SCALES:
        labels=[r['labels'][str(length)] for r in kept]
        summary['label_statistics'][str(length)]={k:dict(min=float(np.min([l[k] for l in labels])),median=float(np.median([l[k] for l in labels])),max=float(np.max([l[k] for l in labels])),std=float(np.std([l[k] for l in labels])))
            for k in ('Mz','Momega','duration_s','imu_samples','first_bin_hz','bin_spacing_hz')}
    write_json(out/'DATA_CHECK.json',summary)
    # Fixed representative indices selected without labels. Montage is an inspection aid only.
    montage=Image.new('RGB',(128*9,150*8),'white')
    from PIL import ImageDraw
    draw=ImageDraw.Draw(montage)
    for rr,i in enumerate(np.linspace(0,len(kept)-1,8).astype(int)):
        for cc,(length,arm) in enumerate((l,a) for l in SCALES for a in ARMS):
            montage.paste(Image.fromarray(arrays[key(length,arm)][i].transpose(1,2,0)),(cc*128,rr*150))
            draw.text((cc*128,rr*150+128),f'{length:g} {arm}',fill='black')
    montage.save(out/'paired_crops.jpg')
    (ds/'README.md').write_text('# Real Jackal paired scale/BEV dataset\n\nExploratory; estimated ground registration. See results/'+args.tag+'/PROTOCOL.json and DATA_CHECK.json.\n')
    print('PREPARED',summary['counts'],flush=True)


def train(args,ds,out,models):
    torch=gpu()
    import paper_protocol_cv as pc
    protocol=json.loads((out/'PROTOCOL.json').read_text())
    if args.epochs!=protocol['epochs'] or args.seeds!=protocol['seeds'] or args.models!=protocol['models']:
        raise ValueError('training arguments differ from frozen protocol')
    d=json.loads((ds/'dataset.json').read_text()); rows=d['samples']; validate_roles(rows)
    if d['domain']!='real' or sha(out/'PROTOCOL.json')!=d['protocol_sha256'] or sha(ds/'images.npz')!=d['images_sha256']:
        raise ValueError('dataset/protocol hash mismatch')
    extending = args.stage == 'extend'
    suffix = f'_head{args.head_epochs}' if extending else ''
    fitdir = out/('fits'+suffix)
    manifest = out/('extension'+suffix+'.json') if extending else out/'training_manifest.json'
    if extending:
        if not (out/'TRAINING_COMPLETE.json').exists():
            raise ValueError('extension requires completed preserved original fits')
        models = models/f'heads{args.head_epochs}'
    guard_outputs([manifest, models, fitdir])
    models.mkdir(parents=True); fitdir.mkdir()
    z=np.load(ds/'images.npz'); fit_args=SimpleNamespace(epochs=args.epochs,batch_size=256,lr=5e-5,pixels=256,
        resnet_weights=ROOT/'models/pretrained/resnet18_imagenet1k_v1.pth')
    tr=np.array([i for i,r in enumerate(rows) if r['split']=='train'])
    va=np.array([i for i,r in enumerate(rows) if r['split']=='val'])
    te=np.array([i for i,r in enumerate(rows) if r['split'].endswith('test')])
    folds={role:[(int(i),[int(i)]) for i in ix] for role,ix in [('train',tr),('val',va),('test',te)]}
    write_json(manifest,dict(dataset_sha256=sha(ds/'dataset.json'),source_sha256=sha(__file__),
        trainer_sha256=sha(ROOT/'scripts/paper_protocol_cv.py'),weights_sha256=sha(fit_args.resnet_weights),
        seeds=args.seeds,epochs=args.head_epochs if extending else args.epochs,
        reason='validation-only extension: all 108 frozen-head fits best at epoch 60; test scores not inspected before decision' if extending else 'frozen initial protocol',
        train_ids=[rows[i]['patch_id'] for i in tr],val_ids=[rows[i]['patch_id'] for i in va],
        test_ids=[rows[i]['patch_id'] for i in te],gpu=torch.cuda.get_device_name(0),torch=torch.__version__))
    # All configurations are fixed in advance. Report final results only after all fits.
    for kind in args.models:
        if extending and kind=='resnet18':
            continue
        fit_args.epochs = args.head_epochs if extending else args.epochs
        extractor=net=None
        if kind!='resnet18':
            extractor,net,meta=pc.dino_extractor(kind,'cuda')
            write_json(out/f'{kind}_backbone.json',meta)
        for length in SCALES:
            for arm in ARMS:
                images=torch.tensor(z[key(length,arm)],device='cuda').float()/255
                feats=None
                if extractor is not None:
                    feature=torch.cat([extractor(pc.to_model_input(images[b:b+64],224)) for b in range(0,len(rows),64)])
                    feats={'all':feature,'mu':feature[tr].mean(0),'sd':feature[tr].std(0,unbiased=False).clamp_min(1e-6)}
                for metric in ('Mz','Momega'):
                    y=np.array([r['labels'][str(length)][metric] for r in rows]); lo=y[tr].min(); span=np.ptp(y[tr])
                    if not np.isfinite(y).all() or span<=1e-9:
                        raise ValueError('nonfinite/degenerate labels')
                    yn={role:(y[ix]-lo)/span for role,ix in [('train',tr),('val',va),('test',te)]}
                    for seed in args.seeds:
                        name=f'{kind}_{key(length,arm)}_{metric}_seed{seed}'
                        start=time.time(); state={}
                        pred,hist,epoch,best=pc.train_one(kind,folds,yn,images,feats,fit_args,seed,'cuda',1,keep_state=state)
                        checkpoint=dict(state_dict=state['state_dict'],kind=kind,metric=metric,scale_m=length,arm=arm,
                            normalization=dict(min=float(lo),range=float(span)),dataset_sha256=sha(ds/'dataset.json'),
                            epoch=epoch,pixels=256 if kind=='resnet18' else 224,preprocessing='ImageNet',
                            feature_mu=feats['mu'].cpu() if feats else None,feature_sd=feats['sd'].cpu() if feats else None)
                        torch.save(checkpoint,models/(name+'.pt'))
                        write_json(fitdir/(name+'.json'),dict(model=kind,scale_m=length,arm=arm,metric=metric,seed=seed,
                            best_epoch=epoch,validation_rmse=float(best*span),seconds=time.time()-start,
                            history=hist,test_indices=te.tolist(),predictions=(pred*span+lo).tolist(),
                            checkpoint=str((models/(name+'.pt')).relative_to(ROOT))))
                        print('FIT',name,'epoch',epoch,'val',round(best*span,5),'seconds',round(time.time()-start,1),flush=True)
                del images,feats
        del extractor,net
        torch.cuda.empty_cache()
    active_models=[k for k in args.models if not extending or k!='resnet18']
    write_json(out/('TRAINING_COMPLETE'+suffix+'.json'),dict(expected_fits=len(active_models)*len(SCALES)*len(ARMS)*2*len(args.seeds),
        completed_fits=len(list(fitdir.glob('*.json')))))


def rmse(y,p):
    return float(np.sqrt(np.mean((np.asarray(y)-np.asarray(p))**2)))


def bootstrap_diff(y,p,q,groups,seed=42):
    groups=np.asarray(groups); keys=np.unique(groups); rng=np.random.default_rng(seed)
    sums=np.array([[np.sum((y[groups==k]-p[groups==k])**2),np.sum((y[groups==k]-q[groups==k])**2),sum(groups==k)] for k in keys])
    ix=rng.integers(len(keys),size=(3000,len(keys))); b=sums[ix].sum(1)
    delta=np.sqrt(b[:,0]/b[:,2])-np.sqrt(b[:,1]/b[:,2])
    return dict(delta=rmse(y,p)-rmse(y,q),ci95=np.quantile(delta,[.025,.975]).tolist(),groups=len(keys),
                interpretation='descriptive only' if len(keys)<5 else 'cluster bootstrap conditional on one split')


def report(args,ds,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    guard_outputs([out/'results.json', out/'RESULTS.md', out/'skill_vs_scale.png'])
    rows=json.loads((ds/'dataset.json').read_text())['samples']; protocol=json.loads((out/'PROTOCOL.json').read_text())
    fits=[json.loads(p.read_text()) for p in sorted((out/'fits').glob('*.json'))]
    if args.use_head_extension:
        extension=[json.loads(p.read_text()) for p in sorted((out/f'fits_head{args.head_epochs}').glob('*.json'))]
        if len(extension)!=len([f for f in fits if f['model']!='resnet18']):
            raise ValueError('incomplete frozen-head extension')
        fits=[f for f in fits if f['model']=='resnet18']+extension
    expected=len(protocol['models'])*3*3*2*len(protocol['seeds'])
    if len(fits)!=expected: raise ValueError(f'incomplete training {len(fits)}/{expected}')
    pred=defaultdict(list)
    for f in fits: pred[(f['model'],f['scale_m'],f['arm'],f['metric'])].append(f)
    expected_indices=[i for i,r in enumerate(rows) if r['split'].endswith('test')]
    for ff in pred.values():
        if sorted(f['seed'] for f in ff)!=sorted(protocol['seeds']):
            raise ValueError('missing or duplicate fit seeds')
        for f in ff:
            if f['test_indices']!=expected_indices or len(f['predictions'])!=len(expected_indices):
                raise ValueError('test sample identity mismatch')
            if not np.isfinite(f['predictions']).all():
                raise ValueError('nonfinite predictions')
    records=[]; contrasts=[]
    for (kind,length,arm,metric),ff in pred.items():
        ix=np.array(ff[0]['test_indices']); p=np.mean([f['predictions'] for f in ff],axis=0)
        y=np.array([r['labels'][str(length)][metric] for r in rows]); tr=np.array([i for i,r in enumerate(rows) if r['split']=='train'])
        const=np.full(len(ix),y[tr].mean()); surf=np.array([np.mean([y[i] for i in tr if rows[i]['terrain']==rows[j]['terrain']])
            if any(rows[i]['terrain']==rows[j]['terrain'] for i in tr) else y[tr].mean() for j in ix])
        for role in ('spatial_test','external_test'):
            mask=np.array([rows[i]['split']==role for i in ix]); yy=y[ix][mask]; pp=p[mask]; cl=[rows[i]['group'] for i in ix[mask]]
            records.append(dict(model=kind,scale_m=length,arm=arm,metric=metric,test=role,n=int(mask.sum()),
                label_std=float(np.std(yy)),rmse=rmse(yy,pp),constant_rmse=rmse(yy,const[mask]),surface_rmse=rmse(yy,surf[mask]),
                relative_to_constant=1-rmse(yy,pp)/rmse(yy,const[mask]),
                versus_constant=bootstrap_diff(yy,pp,const[mask],cl),versus_surface=bootstrap_diff(yy,pp,surf[mask],cl),
                mean_validation_rmse=float(np.mean([f['validation_rmse'] for f in ff]))))
            if arm=='front_bev':
                for other in ('front_perspective','drone'):
                    qq=np.mean([f['predictions'] for f in pred[(kind,length,other,metric)]],axis=0)[mask]
                    contrasts.append(dict(model=kind,scale_m=length,metric=metric,test=role,comparison='front_bev minus '+other,
                                          **bootstrap_diff(yy,pp,qq,cl)))
    write_json(out/'results.json',dict(metrics=records,paired_contrasts=contrasts))
    lines=['# Jackal patch/window repair: real-data exploratory evaluation','',
        'All fits use measured real data, GPU, fixed paired samples and splits. Results do not certify 10 cm registration, independent-site generalization, or field readiness.',
        'Three seeds averaged. Negative paired RMSE differences favour the first predictor. CIs with fewer than five spatial groups are descriptive only.',
        f"Training: ResNet18 {protocol['epochs']} epochs; frozen heads {args.head_epochs if args.use_head_extension else protocol['epochs']} epochs. Checkpoints chosen by validation only. Extension decision preserved before test-score inspection.",
        'Scale changes also change the target interval: compare baseline-relative skill, not absolute error across scales.',
        '', '| model | patch m | view | target | test | n | RMSE | constant | surface | gain vs constant |',
        '|---|---:|---|---|---|---:|---:|---:|---:|---:|']
    for r in records:
        lines.append(f"| {r['model']} | {r['scale_m']} | {r['arm']} | {r['metric']} | {r['test']} | {r['n']} | {r['rmse']:.4f} | {r['constant_rmse']:.4f} | {r['surface_rmse']:.4f} | {100*r['relative_to_constant']:.1f}% |")
    lines+=['','## Paired view differences','', '| model | patch m | target | test | comparison | difference | 95% CI | groups |','|---|---:|---|---|---|---:|---|---:|']
    for r in contrasts:
        lines.append(f"| {r['model']} | {r['scale_m']} | {r['metric']} | {r['test']} | {r['comparison']} | {r['delta']:.4f} | [{r['ci95'][0]:.4f}, {r['ci95'][1]:.4f}] | {r['groups']} |")
    lines+=['','## Limits and remaining gates','',
        '- Front extrinsics remain estimated; small-patch ground accuracy is not independently verified.',
        '- UAV subcrops inherit 128px parent images; one view per modality. Perspective crops mask outside the same ground polygon.',
        '- R2 is a nearby field from the same day; only a few spatial groups may be available.',
        '- This retained training set contains no grass; the grass-only R2 holdout tests an unseen terrain class. Validation has no gravel, limiting checkpoint selection.',
        '- Exact short windows have different effective spectral bins; these are not identical physical targets across scales.',
        '- No electrical-energy model or physical driving performed. New field calibration, independent sites and route trials remain open.',
        '- See PROTOCOL.json, DATA_CHECK.json, INPUT_HASHES.json, training_manifest.json and fits/ for provenance.']
    (out/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True)
    for row,metric in enumerate(('Mz','Momega')):
        for col,role in enumerate(('spatial_test','external_test')):
            ax=axes[row,col]
            for kind in protocol['models']:
                for arm,style in zip(ARMS,['-','--',':']):
                    rr=sorted([r for r in records if r['model']==kind and r['arm']==arm and r['metric']==metric and r['test']==role],key=lambda r:r['scale_m'])
                    ax.plot([r['scale_m'] for r in rr],[100*r['relative_to_constant'] for r in rr],style,marker='o',label=f'{kind} {arm}')
            ax.axhline(0,color='black',lw=.7); ax.set_title(metric+' / '+role); ax.set_ylabel('RMSE improvement over constant (%)'); ax.set_xticks(SCALES); ax.set_xlabel('Patch side (m)')
    axes[0,0].legend(fontsize=6,ncol=2); fig.suptitle('Exploratory Jackal scale/BEV study — positive is better; registration remains estimated')
    fig.tight_layout(); fig.savefig(out/'skill_vs_scale.png',dpi=150); plt.close(fig)
    print('REPORT',out/'RESULTS.md',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['prepare','train','extend','report'])
    p.add_argument('--tag',default='20261012_jackal_patch_repair_v1')
    p.add_argument('--epochs',type=int,default=60)
    p.add_argument('--head-epochs',type=int,default=600)
    p.add_argument('--use-head-extension',action='store_true',help='report the separately preserved validation-guided extension')
    p.add_argument('--seeds',type=int,nargs='+',default=[0,1,2])
    p.add_argument('--models',nargs='+',choices=['resnet18','dinov2','dinov3'],default=['resnet18','dinov2','dinov3'])
    a=p.parse_args()
    if not a.tag or Path(a.tag).name!=a.tag or a.tag in ('.','..') or a.epochs<1 or a.head_epochs<1:
        p.error('invalid tag or epoch count')
    ds=ROOT/'datasets'/a.tag; out=ROOT/'results'/a.tag; models=ROOT/'models'/a.tag
    if a.stage=='prepare': prepare(a,ds,out)
    elif a.stage in ('train','extend'): train(a,ds,out,models)
    else: report(a,ds,out)


if __name__=='__main__':
    main()
