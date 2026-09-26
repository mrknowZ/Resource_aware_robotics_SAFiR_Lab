#!/usr/bin/env python3
"""SIMULATION ONLY. H1 probe (positive-control programme, 2026-09-26): does a runtime-spawned
mesh (simSpawnObject, physics off) have collision the Husky feels?

Sub-commands (all talk only to the local AirSim RPC ports; never a physical robot):
  ground  --n N --e E [--agl 6] --out F     drone nadir over (N,E); ground z from centre depth; photo
  spawn   --name X --asset A --n N --e E --z Z --scale S [--yaw DEG]
  destroy --name X
  measure --n N --e E --ground-z Z --out F  drone nadir over (N,E); photo + depth; object protrusion
                                            = ground depth - min depth within 0.4 m of the centre
  drive   (see tt_probe.drive)              --heading --distance --speed --out
Uses scripts/tt_probe.py (predecessor's probe helpers). Frames: Husky frame = global NED (Husky
spawn offset (0,0,0) in settings.json); drone local = Husky frame - (3, 0, -1).
"""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
REPO = Path('/home/holetown/resource_aware_exploration')
sys.path.insert(0, str(REPO / 'scripts'))
import tt_probe as tp  # noqa: E402
airsim = tp.airsim; OFF = tp.OFF
DEPTH_HFOV = 90.0   # depth request uses default capture settings (256x144); checked below from image


def nadir(car, dr, n, e, agl):
    h = car.simGetVehiclePose('Husky1').position
    ok = tp.move_drone(dr, n, e, h.z_val - agl, 0.0, 3.0)
    g, dep = tp.depth_centre(dr)
    p = dr.simGetVehiclePose('Drone1').position
    cam_z = p.z_val + OFF[2] + 0.1
    return ok, g, dep, cam_z, p


def shoot(dr, out):
    rs = dr.simGetImages([airsim.ImageRequest('3', airsim.ImageType.Scene, False, True)], vehicle_name='Drone1')
    Path(out).write_bytes(rs[0].image_data_uint8)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('ground'); s.add_argument('--n', type=float); s.add_argument('--e', type=float)
    s.add_argument('--agl', type=float, default=6.0); s.add_argument('--out')
    s = sub.add_parser('spawn'); s.add_argument('--name'); s.add_argument('--asset')
    for k in ('n', 'e', 'z', 'scale'):
        s.add_argument('--' + k, type=float)
    s.add_argument('--yaw', type=float, default=0.0); s.add_argument('--physics', action='store_true')
    s = sub.add_parser('destroy'); s.add_argument('--name')
    s = sub.add_parser('measure'); s.add_argument('--n', type=float); s.add_argument('--e', type=float)
    s.add_argument('--ground-z', type=float); s.add_argument('--agl', type=float, default=6.0); s.add_argument('--out')
    s = sub.add_parser('drive'); s.add_argument('--heading', type=float); s.add_argument('--distance', type=float)
    s.add_argument('--speed', type=float, default=0.5); s.add_argument('--out')
    a = ap.parse_args()
    car, dr = tp.clients()
    if a.cmd == 'ground':
        ok, g, dep, cam_z, p = nadir(car, dr, a.n, a.e, a.agl)
        gz = cam_z + g
        shoot(dr, a.out)
        np.save(Path(a.out).with_suffix('.depth.npy'), dep)
        meta = {'n': a.n, 'e': a.e, 'settled': ok, 'centre_depth_m': g, 'cam_z': cam_z, 'ground_z': gz,
                'drone_local': [p.x_val, p.y_val, p.z_val], 'depth_shape': list(dep.shape)}
        Path(a.out).with_suffix('.json').write_text(json.dumps(meta, indent=1))
        print(json.dumps(meta))
    elif a.cmd == 'spawn':
        q = airsim.euler_to_quaternion(0.0, 0.0, math.radians(a.yaw))
        pose = airsim.Pose(airsim.Vector3r(a.n, a.e, a.z), q)
        assets = set(car.simListAssets())
        if a.asset not in assets:   # spawnObject dereferences a null asset -> would crash UE
            raise SystemExit(f'asset {a.asset} not in simListAssets()')
        t0 = time.time()
        nm = car.simSpawnObject(a.name, a.asset, pose, airsim.Vector3r(a.scale, a.scale, a.scale), a.physics, False)
        time.sleep(0.5)
        op = car.simGetObjectPose(nm); sc = car.simGetObjectScale(nm)
        print(json.dumps({'requested': a.name, 'spawned': nm, 'asset': a.asset, 'req': [a.n, a.e, a.z],
                          'got': [op.position.x_val, op.position.y_val, op.position.z_val],
                          'scale': [sc.x_val, sc.y_val, sc.z_val], 'spawn_s': round(time.time() - t0, 3)}))
    elif a.cmd == 'destroy':
        print(car.simDestroyObject(a.name))
    elif a.cmd == 'measure':
        ok, g, dep, cam_z, p = nadir(car, dr, a.n, a.e, a.agl)
        shoot(dr, a.out)
        np.save(Path(a.out).with_suffix('.depth.npy'), dep)
        H, W = dep.shape
        # object at (n,e); drone centre at drone position -> pixel offset
        dn = a.n - (p.x_val + OFF[0]); de = a.e - (p.y_val + OFF[1])
        ground_depth = a.ground_z - cam_z
        mpp = 2 * ground_depth * math.tan(math.radians(DEPTH_HFOV / 2)) / W
        u = W / 2 + de / mpp; v = H / 2 - dn / mpp
        r = max(2, int(0.4 / mpp))
        win = dep[max(0, int(v) - r):int(v) + r + 1, max(0, int(u) - r):int(u) + r + 1]
        prot = ground_depth - float(np.min(win))
        meta = {'n': a.n, 'e': a.e, 'settled': ok, 'cam_z': cam_z, 'ground_z': a.ground_z,
                'ground_depth_expected': ground_depth, 'depth_centre_median': g,
                'depth_px_m': mpp, 'obj_px': [u, v], 'min_depth_window': float(np.min(win)),
                'protrusion_m': prot, 'window_median_depth': float(np.median(win))}
        Path(a.out).with_suffix('.json').write_text(json.dumps(meta, indent=1))
        print(json.dumps(meta))
    elif a.cmd == 'drive':
        m = tp.drive(car, dr, a.heading, a.distance, a.speed, a.out, None)
        return 0 if not m['stuck'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
