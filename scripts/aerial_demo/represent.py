#!/usr/bin/env python3
"""Frozen CPU DINOv2 tokens -> PCA / k-means, plus explicitly synthetic costs."""
import argparse
import hashlib
import heapq
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PALETTE=np.array([[41,128,185],[230,126,34],[39,174,96],[142,68,173],
                  [241,196,15],[231,76,60],[26,188,156],[127,140,141]],dtype=np.uint8)


def cluster(x,k=6,seed=42):
    if not np.isfinite(x).all() or len(x)<k:raise ValueError('Invalid embedding matrix')
    x=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    rng=np.random.default_rng(seed);centers=[x[rng.integers(len(x))]]
    for _ in range(1,k):
        dist=np.min(((x[:,None]-np.array(centers)[None])**2).sum(2),axis=1)
        centers.append(x[int(np.argmax(dist))])
    centers=np.array(centers)
    for _ in range(50):
        labels=np.argmin(((x[:,None]-centers[None])**2).sum(2),axis=1)
        new=np.array([x[labels==i].mean(0) if np.any(labels==i) else centers[i] for i in range(k)])
        if np.allclose(new,centers):break
        centers=new
    labels=np.argmin(((x[:,None]-centers[None])**2).sum(2),axis=1)
    return labels,centers


def pca_rgb(x):
    centered=x-x.mean(0);_,_,v=np.linalg.svd(centered,full_matrices=False)
    basis=v[:3].copy()
    for row in basis:
        if row[np.argmax(np.abs(row))]<0:row*=-1
    scores=centered@basis.T
    lo=np.percentile(scores,2,axis=0);hi=np.percentile(scores,98,axis=0)
    return np.uint8(np.clip((scores-lo)/np.maximum(hi-lo,1e-8),0,1)*255),basis,lo,hi


def astar(cost,start,goal):
    if not np.isfinite(cost).all() or np.any(cost<0) or np.any(cost>1):raise ValueError('Costs must be finite in [0,1]')
    h,w=cost.shape
    if any(not(0<=r<h and 0<=c<w) for r,c in [start,goal]):raise ValueError('Endpoints out of bounds')
    todo=[(0.,0.,start)];best={start:0.};prev={}
    while todo:
        _,g,u=heapq.heappop(todo)
        if g!=best[u]:continue
        if u==goal:
            path=[u]
            while u in prev:u=prev[u];path.append(u)
            return path[::-1],g
        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            v=(u[0]+dr,u[1]+dc)
            if not(0<=v[0]<h and 0<=v[1]<w):continue
            candidate=g+1+4*float((cost[u]+cost[v])/2)
            if candidate<best.get(v,float('inf')):
                best[v]=candidate;prev[v]=u
                heuristic=abs(v[0]-goal[0])+abs(v[1]-goal[1])
                heapq.heappush(todo,(candidate+heuristic,candidate,v))
    raise ValueError('No path')


def font(size):
    p='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p,size) if Path(p).exists() else ImageFont.load_default()


def main():
    import torch
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=Path('experiments/aerial_demo/input/uav_rgb.png'))
    p.add_argument('--repo',type=Path,required=True);p.add_argument('--weights',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('experiments/aerial_demo'))
    p.add_argument('--max-side',type=int,default=518);p.add_argument('--clusters',type=int,default=6)
    args=p.parse_args()
    if not 2<=args.clusters<=len(PALETTE) or not 112<=args.max_side<=700:raise ValueError('Invalid bounded demo parameters')
    features=args.output/'features';features.mkdir(parents=True,exist_ok=True)
    if (features/'embeddings.npy').exists():raise SystemExit('Features already exist; choose a new output directory.')
    torch.set_num_threads(2);torch.manual_seed(42)
    im=Image.open(args.input).convert('RGB');w,h=im.size
    scale=min(args.max_side/w,args.max_side/h)
    rw=max(14,round(w*scale/14)*14);rh=max(14,round(h*scale/14)*14)
    a=np.array(im.resize((rw,rh),Image.BICUBIC),dtype=np.float32)/255.
    x=torch.from_numpy(a.transpose(2,0,1).copy())[None]
    x=(x-torch.tensor([0.485,0.456,0.406])[None,:,None,None])/torch.tensor([0.229,0.224,0.225])[None,:,None,None]
    started=time.monotonic()
    net=torch.hub.load(str(args.repo),'dinov2_vits14',source='local',pretrained=False)
    net.load_state_dict(torch.load(args.weights,map_location='cpu',weights_only=True))
    net.eval().cpu()
    for parameter in net.parameters():parameter.requires_grad_(False)
    with torch.inference_mode():embedding=net.forward_features(x)['x_norm_patchtokens'][0].cpu().numpy()
    elapsed=time.monotonic()-started
    gh,gw=rh//14,rw//14
    assert embedding.shape==(gh*gw,384) and np.isfinite(embedding).all()
    np.save(features/'embeddings.npy',embedding)
    patches=[{'patch_id':i,'grid_row':i//gw,'grid_col':i%gw,
              'pixel_xyxy':[i%gw*w/gw,i//gw*h/gh,(i%gw+1)*w/gw,(i//gw+1)*h/gh],
              'embedding_row':i} for i in range(gh*gw)]
    (features/'patches.json').write_text(json.dumps(patches,indent=2)+'\n')
    rgb,basis,lo,hi=pca_rgb(embedding);labels,centers=cluster(embedding,args.clusters)
    np.savez(features/'representation.npz',labels=labels.reshape(gh,gw),centers=centers,pca_basis=basis,pca_mean=embedding.mean(0),pca_low=lo,pca_high=hi)
    pca=Image.fromarray(rgb.reshape(gh,gw,3)).resize(im.size,Image.NEAREST)
    groups=Image.fromarray(PALETTE[labels].reshape(gh,gw,3)).resize(im.size,Image.NEAREST)
    pca.save(args.output/'dino_pca.png');groups.save(args.output/'dino_groups.png')
    # Arbitrary group index ordering is a demonstration mapping, not a learned meaning.
    assigned=np.linspace(0,1,args.clusters);cost=assigned[labels].reshape(gh,gw)
    np.save(features/'synthetic_cost.npy',cost)
    color=np.stack([cost*230+20,(1-cost)*190+30,np.full_like(cost,60)],axis=2).astype('uint8')
    cost_image=Image.fromarray(color).resize(im.size,Image.NEAREST)
    cost_image.save(args.output/'synthetic_cost_map.png')
    start=(gh-2,1);goal=(1,gw-2);path,total=astar(cost,start,goal)
    overlay=Image.blend(im,cost_image,0.30);draw=ImageDraw.Draw(overlay)
    points=[((c+0.5)*w/gw,(r+0.5)*h/gh) for r,c in path]
    draw.line(points,fill='white',width=max(3,w//200))
    for label,point in [('S',points[0]),('G',points[-1])]:
        xx,yy=point;draw.ellipse((xx-8,yy-8,xx+8,yy+8),fill='black')
        draw.text((min(xx+10,w-25),max(0,yy-25)),label,font=font(20),fill='white')
    overlay.save(args.output/'synthetic_path_overlay.png')
    pathdata={'status':'SYNTHETIC / MANUALLY ASSIGNED FOR PIPELINE VALIDATION',
              'cost_meaning':{'0':'preferred/easy (assigned only)','1':'undesirable/difficult (assigned only)'},
              'cluster_costs':assigned.tolist(),'assignment_rule':'arbitrary ascending group ID; no terrain labels',
              'start_rc':start,'goal_rc':goal,'path_rc':path,'path_pixel_xy':points,'total_objective':total,
              'edge_objective':'1 + 4 * mean endpoint cost; 4-connected image grid',
              'limitations':'No obstacles, calibration, metric map, collision checks or executable robot path.'}
    (args.output/'synthetic_path.json').write_text(json.dumps(pathdata,indent=2)+'\n')
    # Single slide-ready figure; readable labels emphasize scientific limitations.
    panel_w=760;panel_h=round(panel_w*h/w);title_h=58;footer_h=120
    canvas=Image.new('RGB',(panel_w*2+60,(panel_h+title_h)*2+footer_h+100),'#101923');d=ImageDraw.Draw(canvas)
    d.text((24,15),'DINOv2 visual terrain representation',font=font(32),fill='white')
    panels=[('1  UAV aerial RGB',im),('2  DINOv2 visual groups (not classes)',groups),
            ('3  SYNTHETIC assigned costs: 0 easy / 1 difficult',cost_image),('4  A* on synthetic costs - image-grid demo',overlay)]
    for i,(title,picture) in enumerate(panels):
        xx=20+(i%2)*(panel_w+20);yy=70+(i//2)*(panel_h+title_h)
        d.text((xx,yy),title,font=font(22),fill='#dbe7ef')
        canvas.paste(picture.resize((panel_w,panel_h),Image.BILINEAR),(xx,yy+40))
    yy=canvas.height-footer_h+5
    d.text((24,yy),'Frozen pretrained ViT-S/14 | CPU | no fine-tuning | visual similarity is NOT traversability',font=font(23),fill='#ffdc85')
    d.text((24,yy+36),'Costs are SYNTHETIC / MANUALLY ASSIGNED FOR PIPELINE VALIDATION. No robot execution.',font=font(21),fill='#ffdc85')
    d.text((24,yy+70),'Next: associate sparse Husky observations spatially with UAV DINO features.',font=font(23),fill='white')
    canvas.save(args.output/'presentation.png');canvas.save(args.output/'presentation.pdf','PDF',resolution=150)
    info={'title':'DINOv2 visual terrain representation','model':'dinov2_vits14','frozen':True,'device':'cpu','input_sha256':hashlib.sha256(args.input.read_bytes()).hexdigest(),
          'weights_sha256':hashlib.sha256(args.weights.read_bytes()).hexdigest(),'weights_path':str(args.weights),
          'repo_commit':subprocess.check_output(['git','-C',str(args.repo),'rev-parse','HEAD'],text=True).strip(),
          'torch':str(torch.__version__),'numpy':str(np.__version__),'image_size':[w,h],'resized_size':[rw,rh],
          'token_grid':[gh,gw],'embedding_shape':list(embedding.shape),'seed':42,'clusters':args.clusters,
          'inference_and_load_seconds':elapsed,'patch_note':'Contextual 14x14 ViT patch tokens; coordinates mapped to original image pixels.',
          'scientific_limit':'Visual groups are not traversability classes. Synthetic costs are not predictions.'}
    (args.output/'run.json').write_text(json.dumps(info,indent=2)+'\n')
    (args.output/'presentation_summary.md').write_text(
        'COMPLETED:\n- Husky + UAV simulation (user-reported existing baseline).\n'
        '- UAV RGB image processed; capture provenance is in input/metadata.json when captured with capture_rgb.py.\n'
        '- Frozen pretrained DINOv2 on CPU; patch embeddings, PCA and visual groups.\n'
        '- Synthetic assigned cost map and illustrative image-grid A*.\n\n'
        'CURRENT PIPELINE: UAV → RGB → DINOv2 → terrain features → [future sparse Husky labels] → traversability prior → planner.\n\n'
        'NEXT STEP: Collect/derive sparse Husky traversability observations and associate them spatially with UAV DINO features.\n\n'
        'SCIENTIFIC LIMITATION: DINO visual similarity is NOT equivalent to traversability. '
        'Traversability must later be learned/calibrated using robot experience or other valid labels. '
        'Costs are SYNTHETIC / MANUALLY ASSIGNED FOR PIPELINE VALIDATION; no real-world path validity is claimed.\n')
    print(json.dumps(info))


if __name__=='__main__':main()
