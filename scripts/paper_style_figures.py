#!/usr/bin/env python3
"""Plot existing simulation/Jackal evidence; no training, inference or robot commands."""
import json
import hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/20261012_paper_style_figures'
SIM=ROOT/'results/20261002_paper_completion'
REAL=ROOT/'results/20261012_jackal_patch_repair_v1'
MODELS=['resnet18','dinov2','dinov3']
COLORS=['#2171b5','#d95f02','#239b76']
SOURCES={}; PAGES=[]; SELECTIONS=[]

def read(p):
    p=Path(p); SOURCES[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
    return json.loads(p.read_text())

def photo(p):
    p=Path(p); SOURCES[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
    return np.array(Image.open(p).convert('RGB'))

def save(fig,name,caption):
    fig.text(.06,.018,caption,fontsize=8,va='bottom')
    fig.tight_layout(rect=(0,.095,1,.94))
    fig.savefig(OUT/(name+'.png'),dpi=220)
    fig.savefig(OUT/(name+'.pdf'))
    PAGES.append(fig)


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT/'figures.pdf').exists():raise SystemExit('Refusing to overwrite existing figure pack')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'pdf.fonttype':42})
    sim=read(SIM/'e1_strict/ACD_r7_tiltreg_lolo/table1/table1.json')['metrics']
    real=read(REAL/'results.json')['metrics']
    # Table-I style comparison: separate domains, native targets, independent axes.
    fig,axes=plt.subplots(2,3,figsize=(13,7.5))
    for j,metric in enumerate(['Mz','Momega']):
        for col,role in enumerate(['simulation','spatial_test','external_test']):
            ax=axes[j,col];x=np.arange(3)
            arms=['drone','front_bev'] if col==0 else ['drone','front_bev','front_perspective']
            w=.24
            for a,arm in enumerate(arms):
                vals=[]
                for model in MODELS:
                    if col==0:
                        r=sim[metric]['models'][model]['whole'];val=r['rmse_uav' if arm=='drone' else 'rmse_ugv'];base=r['const_uav']
                    else:
                        r=next(r for r in real if r['model']==model and r['metric']==metric and r['arm']==arm and r['scale_m']==1.5 and r['test']==role);val=r['rmse'];base=r['constant_rmse']
                    vals.append(val)
                ax.bar(x+(a-(len(arms)-1)/2)*w,vals,w,color=COLORS[a],label={'drone':'UAV','front_bev':'Front BEV','front_perspective':'Front perspective'}[arm])
            ax.axhline(base,color='black',ls='--',lw=1,label='Constant baseline')
            ax.set_xticks(x,MODELS);ax.set_ylim(bottom=0);ax.set_ylabel(metric+' RMSE (native scale)')
            ax.set_title(['Simulation: held location\n1,443 patches / 22 runs','Real Jackal: same-area holdout\n14 patches / 3 spatial groups','Real Jackal: nearby R2 holdout\n39 grass patches / 6 groups'][col],fontsize=10)
    axes[0,1].legend(fontsize=7,loc='upper left');axes[0,0].legend(fontsize=7)
    fig.suptitle('Terrain-cost prediction: simulation and recorded real-world data',fontsize=15)
    save(fig,'01_model_comparison','Different domains, label bands and protocols: compare bars within each panel, not absolute errors across domains.\nSimulation: historical 1.5 m / 2 s windows, no no-BEV arm. Real: corrected 1.5 m traversal windows; exploratory registration.\nReal DINO heads: 600 epochs; ResNet18: 60. Bars show three-seed ensembles; uncertainty is detailed in source reports.')
    # Historical Fig.3 curves, not conflated with repaired experiment.
    sd=read(SIM/'e2_distance/regionA_p15/front_Mz/report/distance_report.json')
    rd=read(ROOT/'results/20261010_s3_front_camera/table1.json')
    fig,axes=plt.subplots(1,2,figsize=(12,4.8))
    bins=sd['models']['resnet18']['bins'];x=[np.mean(b['bin_m']) for b in bins];y=[b['rmse'] for b in bins]
    axes[0].plot(x,y,'o-',color=COLORS[1],label='Front BEV / ResNet18')
    axes[0].fill_between(x,[b['rmse_ci'][0] for b in bins],[b['rmse_ci'][1] for b in bins],color=COLORS[1],alpha=.15,label='Reported 95% interval')
    axes[0].axhline(bins[0]['rmse']-bins[0]['minus_uav'],color=COLORS[0],ls='--',label='UAV reference')
    b=sorted((int(k),v) for k,v in rd['fig3'].items());axes[1].plot([k+.5 for k,v in b],[v['rmse'] for k,v in b],'o-',color=COLORS[1],label='Front BEV / ResNet18')
    for k,v in b:axes[1].annotate('n='+str(v['n']),(k+.5,v['rmse']),xytext=(0,7),textcoords='offset points',ha='center',fontsize=7)
    axes[1].axhline(rd['table1']['Mz|resnet18']['whole']['uav'],color=COLORS[0],ls='--',label='UAV reference')
    for ax,title in zip(axes,['Simulation: Region A (historical)','Real Jackal: s3 (historical, one seed)']):
        ax.set(title=title,xlabel='Front camera to patch distance (m)',ylabel='Vibration Mz RMSE');ax.legend(fontsize=8);ax.set_xticks(range(2,11,2))
    fig.suptitle('Figure 3-style comparison: prediction error versus camera distance',fontsize=14)
    save(fig,'02_distance_curves','Historical distance experiments, not the repaired October 12 study. Real n counts views, not independent patches.\nPatch composition changes across bins; the UAV line is a global reference. Geometry errors and sparse far-range samples\nprevent attributing the curves solely to blur. Different protocols and label bands; do not compare absolute panel heights.')
    # Matched image examples from each domain, selected without model errors.
    dp=ROOT/'datasets/20261002_paper_pair_drone_ACD_r7_tiltreg/dataset';fp=ROOT/'datasets/20261002_paper_pair_front_ACD_r7/dataset'
    ds=read(dp/'dataset.json');fs=read(fp/'dataset.json');assert ds['domain']==fs['domain']=='synthetic'
    fronts={r['patch_id']:r for r in fs['samples']}; candidates=[r for r in ds['samples'] if r['patch_id'] in fronts]
    fig,axes=plt.subplots(3,5,figsize=(11,7))
    for col,i in enumerate(np.linspace(0,len(candidates)-1,5).astype(int)):
        r=candidates[i];f=fronts[r['patch_id']];SELECTIONS.append(dict(domain='simulation',patch_id=r['patch_id']))
        for row,root,rec in [(0,dp,r),(1,fp,f)]:axes[row,col].imshow(photo(root/rec['image']));axes[row,col].set_title(('UAV' if row==0 else 'Front BEV')+f' / example {col+1}',fontsize=9)
        axes[2,col].text(.5,.5,'Perspective arm\nnot evaluated',ha='center',va='center',fontsize=10,color='#777777')
    for ax in axes.flat:ax.axis('off')
    fig.suptitle('Simulation imagery: matching 1.5 m ground patches',fontsize=15)
    save(fig,'03_simulation_images','HERCULES / Cosys-AirSim CPHusky simulation, not field photographs. Paired by patch ID; evenly spaced manifest examples.\nHistorical tilt-registered UAV and front BEV crops. Registration and fixed-window limitations remain; image appearance is not accuracy evidence.')
    dr=ROOT/'datasets/20261012_jackal_patch_repair_v1';meta=read(dr/'dataset.json');assert meta['domain']=='real'
    p=dr/'images.npz';SOURCES[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest();imgs=np.load(p)
    # First held-out sample of each observed terrain, fixed without viewing prediction errors.
    chosen=[];seen=set()
    for i,r in enumerate(meta['samples']):
        if r['split'].endswith('test') and r['terrain'] not in seen:chosen.append(i);seen.add(r['terrain'])
    fig,axes=plt.subplots(3,len(chosen),figsize=(11,7),squeeze=False)
    for col,i in enumerate(chosen):
        r=meta['samples'][i];SELECTIONS.append(dict(domain='real',patch_id=r['patch_id'],terrain=r['terrain'],split=r['split']))
        for row,arm in enumerate(['drone','front_bev','front_perspective']):
            axes[row,col].imshow(imgs['p1p5_'+arm][i].transpose(1,2,0));axes[row,col].axis('off');axes[row,col].set_title(arm.replace('_',' ')+'\n'+r['terrain'].replace('_',' '),fontsize=9)
    fig.suptitle('Real Jackal imagery: identical ground targets, three views',fontsize=15)
    save(fig,'04_real_images','Recorded s3 Jackal data; 1.5 m patches. First held-out sample per terrain, selected without prediction errors.\nFront BEV and perspective use the same source frame and ground polygon; grey outside the perspective polygon is masked.\nUAV crops inherit stored 128 px sampling. Estimated ground registration has not been independently validated to 10 cm.')
    # Latest scale sensitivity in readable backbone panels.
    fig,axes=plt.subplots(2,3,figsize=(12,7))
    for col,model in enumerate(MODELS):
        for row,role in enumerate(['spatial_test','external_test']):
            ax=axes[row,col]
            for arm,color in zip(['drone','front_bev','front_perspective'],COLORS):
                rr=sorted([r for r in real if r['model']==model and r['metric']=='Mz' and r['test']==role and r['arm']==arm],key=lambda r:r['scale_m'])
                ax.plot([r['scale_m'] for r in rr],[100*r['relative_to_constant'] for r in rr],'o-',color=color,label=arm.replace('_',' '))
            ax.axhline(0,color='black',ls='--',lw=1);ax.set_xticks([.5,1,1.5]);ax.set_xlabel('Patch side (m)');ax.set_ylabel('Improvement over constant (%)');ax.set_title(model+' / '+('same area' if row==0 else 'R2 grass'))
    axes[0,0].legend(fontsize=8);fig.suptitle('Real Jackal: patch-size and BEV sensitivity for vibration prediction',fontsize=14)
    save(fig,'05_real_scale_sensitivity','Positive means better than the training-mean constant. Changing patch size also changes the measured label interval.\nSame-area holdout: 14 points / 3 groups; R2: 39 points / 6 groups, grass absent from training.\nThese data do not establish an optimal Jackal footprint, general BEV benefit or reliable within-terrain prediction.')
    with PdfPages(OUT/'figures.pdf') as pdf:
        for fig in PAGES:pdf.savefig(fig);plt.close(fig)
    (OUT/'SOURCES.json').write_text(json.dumps(dict(sha256=SOURCES,image_selection=SELECTIONS),indent=2)+'\n')
    print('Saved five PNG/PDF figures and figures.pdf to',OUT)

if __name__=='__main__':main()
