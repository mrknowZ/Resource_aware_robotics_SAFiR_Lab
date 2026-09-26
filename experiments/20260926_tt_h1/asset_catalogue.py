#!/usr/bin/env python3
"""SIMULATION ONLY. Spawn candidate assets at scale 1 in a grid (physics off), photograph before/after from a fixed
drone pose, and measure each object's height (max depth decrease) and footprint (pixels raised > 3 cm) from the
DepthPlanar difference. Destroys its own TT_CAT_* objects at the end unless --keep.
Depth camera: 256x144, HFOV 90 deg; scene 1280x1280, HFOV 60 deg; camera 0.1 m below the drone; frames as tt_probe.
Usage: asset_catalogue.py OUTDIR --n0 19 --e0 -1.5 --cols 5 --step 1.5 --agl 9 ASSET [ASSET ...]"""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, '/home/holetown/resource_aware_exploration/scripts')
import tt_probe as tp  # noqa
airsim = tp.airsim; OFF = tp.OFF


def grab(dr):
    r = dr.simGetImages([airsim.ImageRequest('3', airsim.ImageType.Scene, False, True),
                         airsim.ImageRequest('3', airsim.ImageType.DepthPlanar, True, False)], vehicle_name='Drone1')
    dep = np.asarray(r[1].image_data_float, np.float64).reshape(r[1].height, r[1].width)
    return r[0].image_data_uint8, dep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('assets', nargs='+')
    ap.add_argument('--n0', type=float, default=19); ap.add_argument('--e0', type=float, default=-1.5)
    ap.add_argument('--cols', type=int, default=5); ap.add_argument('--step', type=float, default=1.5)
    ap.add_argument('--agl', type=float, default=9.0); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    car, dr = tp.clients()
    known = set(car.simListAssets())
    pos = []
    for k, asset in enumerate(a.assets):
        if asset not in known:
            raise SystemExit(f'{asset} not in simListAssets (spawning it would crash UE)')
        pos.append((a.n0 + (k // a.cols) * a.step, a.e0 + (k % a.cols) * a.step))
    nc = float(np.mean([p[0] for p in pos])); ec = float(np.mean([p[1] for p in pos]))
    h = car.simGetVehiclePose('Husky1').position
    tp.move_drone(dr, nc, ec, h.z_val - a.agl, 0.0, 3.0)
    time.sleep(2.0)
    p = dr.simGetVehiclePose('Drone1').position; cam = (p.x_val + OFF[0], p.y_val + OFF[1], p.z_val + OFF[2] + 0.1)
    yaw = tp.drone_state(dr)[3]
    img0, dep0 = grab(dr)
    H, W = dep0.shape; f = (W / 2) / math.tan(math.radians(45))

    def px(n, e, d):
        dn, de = n - cam[0], e - cam[1]
        fw = dn * math.cos(yaw) + de * math.sin(yaw); rt = -dn * math.sin(yaw) + de * math.cos(yaw)
        return W / 2 + rt / d * f - 0.5, H / 2 - fw / d * f - 0.5
    rows = []
    for k, (asset, (n, e)) in enumerate(zip(a.assets, pos)):
        u, v = px(n, e, a.agl)
        win = dep0[max(0, int(v) - 2):int(v) + 3, max(0, int(u) - 2):int(u) + 3]
        gz = cam[2] + float(np.median(win))
        name = f'TT_CAT_{k:03d}x'
        nm = car.simSpawnObject(name, asset, airsim.Pose(airsim.Vector3r(n, e, gz), airsim.Quaternionr(0, 0, 0, 1)),
                                airsim.Vector3r(a.scale, a.scale, a.scale), False, False)
        rows.append({'asset': asset, 'name': nm, 'n': n, 'e': e, 'ground_z': gz})
    time.sleep(1.5)
    img1, dep1 = grab(dr)
    p2 = dr.simGetVehiclePose('Drone1').position
    drift = math.dist((p.x_val, p.y_val, p.z_val), (p2.x_val, p2.y_val, p2.z_val))
    diff = dep0 - dep1
    for r in rows:
        d = r['ground_z'] - cam[2]
        u, v = px(r['n'], r['e'], d)
        rad = int(math.ceil((a.step / 2) / (d / f)))
        sl = (slice(max(0, int(v) - rad), int(v) + rad + 1), slice(max(0, int(u) - rad), int(u) + rad + 1))
        w = diff[sl]
        mpp = d / f
        r.update({'height_m': float(np.max(w)), 'footprint_m2': float((w > 0.03).sum() * mpp * mpp),
                  'px_depth': [u, v]})
    (out / 'before.png').write_bytes(img0); (out / 'after.png').write_bytes(img1)
    np.save(out / 'before.depth.npy', dep0); np.save(out / 'after.depth.npy', dep1)
    meta = {'cam_husky_frame': cam, 'yaw_deg': math.degrees(yaw), 'agl': a.agl, 'scale': a.scale,
            'drone_drift_m': drift, 'objects': rows}
    (out / 'catalogue.json').write_text(json.dumps(meta, indent=1))
    for r in rows:
        print(f"{r['asset']:18s} N{r['n']:.1f} E{r['e']:.1f} height {r['height_m']:.3f} m footprint {r['footprint_m2']:.3f} m2")
    print('drone drift between shots %.3f m' % drift)
    if not a.keep:
        for r in rows:
            car.simDestroyObject(r['name'])


if __name__ == '__main__':
    main()
