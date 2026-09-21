"""Generate geometry/signal test fixtures, never a research dataset."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image


def make_fixture(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    config={'schema_version':1,'patch_size_m':2.,'spacing_m':1.,'image_pixels':64,
            'max_pose_gap_s':0.21,'max_image_gap_s':0.11,'min_speed_m_s':0.5,
            'max_speed_m_s':1.5,'max_yaw_rate_rad_s':0.1,'label_band_hz':[1.,20.],
            'max_imu_jitter_fraction':0.02,'min_imu_samples':32,
            'max_speed_variation_fraction':0.1,'smoothing_sigma_points':0.5,'runs':[]}
    for i,split in enumerate(['train','val','test']):
        directory=out/split;directory.mkdir()
        for name in ['calibration','pose','clock']:
            (directory/(name+'.txt')).write_text('Analytic fixture only; not sensor calibration.\n')
        t=np.linspace(0,8,41)
        with (directory/'poses.csv').open('w') as f:
            writer=csv.writer(f);writer.writerow(['t','x','y','yaw']);writer.writerows(zip(t,t,np.zeros(len(t)),np.zeros(len(t))))
        t=np.arange(801)/100
        with (directory/'imu.csv').open('w') as f:
            writer=csv.writer(f);writer.writerow(['t','az','wx','wy'])
            writer.writerows(zip(t,9.81+(1+t*0.2)*np.sin(2*np.pi*5*t),0.1+t*0.01,np.zeros(len(t))))
        y,x=np.indices((128,128));rgb=np.stack([(x*2+i*17)%256,(y*2+i*23)%256,(x+y+i*29)%256],axis=2).astype('uint8')
        Image.fromarray(rgb).save(directory/'aerial.png')
        manifest={'schema_version':1,'coordinate_convention':'ENU_m_yaw_rad_z0_plane',
                  'imu_units':'m/s^2,rad/s','imu_axes':'base_FLU','imu_alignment_verified':True,
                  'calibration_verified':True,'rectified_images':True,'clock_mapping_verified':True,
                  'calibration_reference':'calibration.txt','pose_reference':'pose.txt','clock_reference':'clock.txt',
                  'poses_csv':'poses.csv','imu_csv':'imu.csv','image_clock':{'scale':1.,'offset_s':0.},
                  'images':[{'t':float(t),'path':'aerial.png','image_size_px':[128,128],
                             'world_to_pixel':[[10.,0.,16.],[0.,-10.,64.],[0.,0.,1.]]} for t in np.linspace(0,8,41)]}
        (directory/'run.json').write_text(json.dumps(manifest,indent=2)+'\n')
        config['runs'].append({'run_id':split,'site_id':'fixture_'+split,'domain':'fixture','split':split,
                               'platform':'analytic_test','terrain':'analytic_pattern','manifest':split+'/run.json'})
    (out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
    return out/'config.json'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    make_fixture(p.parse_args().output)
