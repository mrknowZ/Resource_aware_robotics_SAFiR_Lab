"""Synthetic HERCULES ``dataset_pipeline`` raw-capture layout, for testing
``ml.aerial_features.hercules_import`` only. Analytic geometry/signal fixture,
same spirit as ``ml.aerial_features.fixture`` -- never a captured simulation
dataset and never a research dataset.

Produces a directory shaped like a real ``generate_dataset.py`` output
(``<root>/<husky_name>/{imu.txt,odom.txt,pose_world_frame.txt}``,
``<root>/<drone_name>/{pose_world_frame.txt,rgb_stereo_right/<t>.png}``) so
``ml.aerial_features.hercules_import.convert()`` can be exercised end to end
without ever running Unreal/AirSim.

Geometry: Husky1 drives a straight line at constant speed/heading (NED north,
yaw=0) on the world z=0 plane; Drone1 flies directly above it (co-located
x/y) at a constant altitude, so every nadir frame is centered on the Husky's
path. IMU az/gx/gy are simple sinusoids in the FRD/NED body-frame convention
``ml.aerial_features.hercules_import`` expects to invert.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image


def make_hercules_fixture(output, husky_name='Husky1', drone_name='Drone1', duration_s=8.0,
                           imu_hz=100.0, pose_hz=20.0, cam_hz=5.0, speed_m_s=1.0,
                           altitude_m=10.0, image_px=1280):
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    husky_dir, drone_dir = out / husky_name, out / drone_name
    husky_dir.mkdir()
    drone_dir.mkdir()
    image_dir = drone_dir / 'rgb_stereo_right'
    image_dir.mkdir()

    # Husky1: straight line north (NED +x) at constant heading/speed, on the world z=0 plane.
    t_imu = np.arange(0, duration_s + 1e-9, 1.0 / imu_hz)
    with (husky_dir / 'imu.txt').open('w') as f:
        for t in t_imu:
            # FRD/NED body convention: at rest AirSim reports az ~ -9.81 (module docstring
            # assumption 2); an oscillation riding on that baseline stands in for terrain
            # vibration, at a frequency well inside a [1, 20] Hz label band.
            az = -9.81 - 0.6 * (1.0 + 0.15 * t) * math.sin(2 * math.pi * 5.0 * t)
            gx = 0.05 * math.sin(2 * math.pi * 3.0 * t)
            gy = 0.03 + 0.01 * t
            gz = 0.0
            f.write(f'{t:.6f} 0.000000 0.000000 {az:.6f} {gx:.6f} {gy:.6f} {gz:.6f}\n')

    t_pose = np.arange(0, duration_s + 1e-9, 1.0 / pose_hz)

    def write_pose_file(path, z_ned):
        with path.open('w') as f:
            for t in t_pose:
                x_n = speed_m_s * t   # NED north
                y_e = 0.0             # NED east
                # Identity quaternion (qw=1) -> yaw_ned=0, i.e. heading due north, matching x_n.
                f.write(f'{t:.6f} {x_n:.6f} {y_e:.6f} {z_ned:.6f} 1.000000 0.000000 0.000000 0.000000\n')

    write_pose_file(husky_dir / 'pose_world_frame.txt', z_ned=0.0)
    # odom.txt (pre-world-translation) is not read by the importer; kept only for layout realism.
    (husky_dir / 'odom.txt').write_text((husky_dir / 'pose_world_frame.txt').read_text())

    # Drone1: directly overhead the Husky's path (same x/y), constant altitude AGL.
    write_pose_file(drone_dir / 'pose_world_frame.txt', z_ned=-altitude_m)

    t_cam = np.arange(0, duration_s + 1e-9, 1.0 / cam_hz)
    for i, t in enumerate(t_cam):
        y, x = np.indices((image_px, image_px))
        rgb = np.stack([(x // 8 + i * 5) % 256, (y // 8 + i * 7) % 256, ((x + y) // 8 + i * 3) % 256],
                        axis=2).astype('uint8')
        Image.fromarray(rgb).save(image_dir / f'{t:.6f}.png')

    return out
