#!/usr/bin/env python3
"""Live telemetry and map tracking board for Husky1 + Drone1 in HERCULES.

Provides real-time:
- Photorealistic 2D Forest Navigation Map linked directly to /Game/Maps/HerculesForestMap in HERCULES
- Overview mode (full 300m level) & Follow Rover mode (zoomed-in tracking)
- Real-time vehicle positions, headings, breadcrumb trails, and UAV camera ground footprint
- Live In-Game Camera feeds (Husky front camera + Drone nadir camera)
- High-rate IMU telemetry (accelerometer, gyroscope, attitude, Mz vibration power)
- Vehicle drive telemetry (speed, motor RPM, gear, collision detection)
- UAV aerial relative tracking (AGL altitude, lead distance, camera FOV status)
- On-demand aerial orthomap refresh directly from active Hercules simulation
"""
from __future__ import annotations

import argparse
import json
import math
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sys

import numpy as np

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

BAND = (1.0, 30.0)
LOCK = threading.Lock()
CAMERA_FRAMES = {"husky": b"", "drone": b""}

ORTHO_PATH = Path("/home/holetown/resource_aware_exploration/simulation/hercules/forest/hercules_forest_orthomap_full.png")
ORTHO_BYTES: bytes = b""
if ORTHO_PATH.exists():
    try:
        ORTHO_BYTES = ORTHO_PATH.read_bytes()
    except Exception:
        pass

S = {
    "connected": False, "err": "",
    "imu_hz": 0.0, "imu_n": 0, "imu_jitter": 0.0, "imu_dropped": 0,
    "ax": 0.0, "ay": 0.0, "az": 0.0, "wx": 0.0, "wy": 0.0, "wz": 0.0,
    "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
    "speed": 0.0, "yaw_rate": 0.0, "rpm": 0.0, "maxrpm": 0.0, "gear": 0,
    "handbrake": False, "collided": False, "collision_count": 0,
    "hx": 0.0, "hy": 0.0, "hz": 0.0, "distance": 0.0,
    "dx": 0.0, "dy": 0.0, "dz": 0.0, "dyaw": 0.0,
    "path_husky": [], "path_drone": [],
    "gps": None,
    "agl": 0.0, "lead": 0.0, "half_fov": 0.0, "seen": False,
    "drone_tilt": 0.0, "landed": True, "drone_collided": False,
    "mz": None, "valid": False, "reason": "waiting",
    "valid_frac": 0.0, "usable_s": 0.0,
    "trace_az": [], "trace_w": [], "trace_speed": [], "trace_mz": [],
    "ortho_loaded": len(ORTHO_BYTES) > 0,
    "map_name": "HerculesForestMap",
}
SPAWN = {"Husky1": [0.0, 0.0, 0.0], "Drone1": [3.0, 0.0, -1.0]}


def load_spawn():
    try:
        veh = json.loads((Path.home() / "Documents" / "AirSim" / "settings.json").read_text()).get("Vehicles", {})
        for name in SPAWN:
            v = veh.get(name, {})
            SPAWN[name] = [float(v.get(ax, 0.0)) for ax in ("X", "Y", "Z")]
    except Exception:
        pass


def quat_rpy(q):
    w, x, y, z = q.w_val, q.x_val, q.y_val, q.z_val
    roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x))))
    yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)


def snap_orthomap() -> bool:
    global ORTHO_BYTES
    try:
        d = airsim.MultirotorClient(port=41451)
        d.confirmConnection()
        orig_pose = d.simGetVehiclePose("Drone1")
        high_pose = airsim.Pose(airsim.Vector3r(0, 0, -150), orig_pose.orientation)
        d.simSetVehiclePose(high_pose, ignore_collision=True, vehicle_name="Drone1")
        time.sleep(0.4)
        resp = d.simGetImages([airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)], vehicle_name="Drone1")
        d.simSetVehiclePose(orig_pose, ignore_collision=True, vehicle_name="Drone1")
        if resp and len(resp[0].image_data_uint8) > 0:
            raw = bytes(resp[0].image_data_uint8)
            with LOCK:
                ORTHO_BYTES = raw
                S["ortho_loaded"] = True
            try:
                ORTHO_PATH.write_bytes(raw)
            except Exception:
                pass
            return True
    except Exception as e:
        print(f"Error refreshing orthomap: {e}")
    return False


def imu_worker(port, vehicle, imu_name):
    c = airsim.CarClient(port=port)
    c.confirmConnection()
    ts_hist = deque(maxlen=600)
    az_hist = deque(maxlen=600)
    last_ts = None
    while True:
        try:
            d = c.getImuData(imu_name=imu_name, vehicle_name=vehicle)
        except Exception:
            time.sleep(0.05)
            continue
        ts = int(d.time_stamp)
        if ts == last_ts:
            continue
        last_ts = ts
        la, av = d.linear_acceleration, d.angular_velocity
        ts_hist.append(ts * 1e-9)
        az_hist.append(la.z_val)
        r, p, y = quat_rpy(d.orientation)
        with LOCK:
            S.update(ax=la.x_val, ay=la.y_val, az=la.z_val,
                     wx=av.x_val, wy=av.y_val, wz=av.z_val,
                     roll=r, pitch=p, yaw=y, imu_n=S["imu_n"] + 1)
            S["trace_az"] = list(az_hist)[-160:]
            S["trace_w"] = (S["trace_w"] + [math.hypot(av.x_val, av.y_val)])[-160:]
        if len(ts_hist) > 40:
            dt = np.diff(np.array(ts_hist))
            med = float(np.median(dt))
            if med > 0:
                jit = float(np.max(np.abs(dt / med - 1)))
                drops = int((np.abs(dt / med - 1) > 0.02).sum())
                hz = 1.0 / med
                mz = None
                if hz > 2 * BAND[1] and len(az_hist) >= 128:
                    a = np.array(az_hist, dtype=float)
                    a = a - a.mean()
                    n = len(a)
                    f = np.fft.rfftfreq(n, d=med)
                    psd = (np.abs(np.fft.rfft(a * np.hanning(n))) ** 2) / n
                    m = (f >= BAND[0]) & (f <= BAND[1])
                    if m.any():
                        mz = float(np.log1p(np.trapezoid(psd[m], f[m])))
                with LOCK:
                    S.update(imu_hz=hz, imu_jitter=jit, imu_dropped=drops, mz=mz)
                    if mz is not None:
                        S["trace_mz"] = (S["trace_mz"] + [mz])[-120:]


def camera_worker(car_port):
    c = airsim.CarClient(port=car_port)
    c.confirmConnection()
    d = airsim.MultirotorClient(port=41451)
    d.confirmConnection()
    while True:
        try:
            h_res = c.simGetImages([airsim.ImageRequest("front_center", airsim.ImageType.Scene, False, True)], vehicle_name="Husky1")
            if h_res and len(h_res[0].image_data_uint8) > 0:
                with LOCK:
                    CAMERA_FRAMES["husky"] = bytes(h_res[0].image_data_uint8)
        except Exception:
            pass
        try:
            d_res = d.simGetImages([airsim.ImageRequest("3", airsim.ImageType.Scene, False, True)], vehicle_name="Drone1")
            if d_res and len(d_res[0].image_data_uint8) > 0:
                with LOCK:
                    CAMERA_FRAMES["drone"] = bytes(d_res[0].image_data_uint8)
        except Exception:
            pass
        time.sleep(0.35)


def state_worker(car_port, hz):
    c = airsim.CarClient(port=car_port)
    c.confirmConnection()
    d = airsim.MultirotorClient(port=41451)
    d.confirmConnection()
    with LOCK:
        S["connected"] = True
    off = [SPAWN["Husky1"][i] - SPAWN["Drone1"][i] for i in range(3)]
    dt = 1.0 / hz
    last = None
    last_yaw = None
    valid_win = deque(maxlen=int(hz * 20))
    usable = 0.0
    coll = 0
    path_h = []
    path_d = []
    sample_tick = 0

    while True:
        t0 = time.time()
        sample_tick += 1
        try:
            st = c.getCarState("Husky1")
            hp = c.simGetVehiclePose("Husky1")
            dp = d.simGetVehiclePose("Drone1")
            ds = d.getMultirotorState("Drone1")
            h, dq = hp.position, dp.orientation
            _, _, hyaw = quat_rpy(hp.orientation)
            _, _, dyaw = quat_rpy(dp.orientation)

            # Drone coordinates in world coordinate frame
            drone_x = dp.position.x_val - off[0]
            drone_y = dp.position.y_val - off[1]
            drone_z = dp.position.z_val

            agl = h.z_val + off[2] - dp.position.z_val
            half = max(agl, 0.0) * math.tan(math.radians(45.0))
            lead = math.hypot(h.x_val + off[0] - dp.position.x_val,
                              h.y_val + off[1] - dp.position.y_val)
            tilt = math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (dq.x_val ** 2 + dq.y_val ** 2)))))
            yr = 0.0
            if last_yaw is not None:
                dy = math.atan2(math.sin(math.radians(hyaw - last_yaw)),
                                math.cos(math.radians(hyaw - last_yaw)))
                yr = abs(dy / dt)
            last_yaw = hyaw
            spd = float(st.speed)
            ok = (0.3 <= spd <= 1.5) and yr <= 0.2
            valid_win.append(1 if ok else 0)
            if ok:
                usable += dt
            reason = ("ok" if ok else
                      "stopped" if spd < 0.3 else
                      "too fast" if spd > 1.5 else "turning too hard")
            try:
                gps = c.getGpsData(gps_name="gps", vehicle_name="Husky1")
                g = {"lat": gps.gnss.geo_point.latitude,
                     "lon": gps.gnss.geo_point.longitude,
                     "alt": gps.gnss.geo_point.altitude}
            except Exception:
                g = None
            ci = st.collision
            if getattr(ci, "has_collided", False):
                coll += 1

            if sample_tick % 4 == 0:
                path_h.append([round(h.x_val, 2), round(h.y_val, 2)])
                path_d.append([round(drone_x, 2), round(drone_y, 2)])
                if len(path_h) > 400:
                    path_h.pop(0)
                if len(path_d) > 400:
                    path_d.pop(0)

            with LOCK:
                if last is not None:
                    S["distance"] += math.hypot(h.x_val - last[0], h.y_val - last[1])
                S.update(speed=spd, yaw_rate=yr, rpm=float(st.rpm),
                         maxrpm=float(st.maxrpm), gear=int(st.gear),
                         handbrake=bool(st.handbrake),
                         collided=bool(getattr(ci, "has_collided", False)),
                         collision_count=coll,
                         hx=h.x_val, hy=h.y_val, hz=h.z_val,
                         dx=drone_x, dy=drone_y, dz=drone_z, dyaw=dyaw,
                         path_husky=path_h, path_drone=path_d,
                         gps=g, agl=agl, lead=lead, half_fov=half, seen=lead < half,
                         drone_tilt=tilt, landed=(ds.landed_state == 0),
                         drone_collided=bool(getattr(ds.collision, "has_collided", False)),
                         valid=ok, reason=reason, usable_s=usable,
                         valid_frac=(sum(valid_win) / len(valid_win)) if valid_win else 0.0)
                S["trace_speed"] = (S["trace_speed"] + [spd])[-160:]
            last = (h.x_val, h.y_val)
        except Exception as e:
            with LOCK:
                S["err"] = str(e)[:140]
        rest = dt - (time.time() - t0)
        if rest > 0:
            time.sleep(rest)


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hercules Forest Map & Live Telemetry</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap">
<style>
:root{--bg:#090C0E;--pan:#13181E;--pan2:#1B222B;--ru:#26323E;--ink:#EAEFF3;--i2:#A1B1C0;--i3:#6A7B8B;
--ok:#4EC9B0;--warn:#E5934E;--bad:#E76C71;--info:#79B8FF;--accent:#388BFD}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:"IBM Plex Sans",system-ui,sans-serif;font-size:14px}
.wrap{max-width:1440px;margin:0 auto;padding:16px 20px 60px}
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;border-bottom:1px solid var(--ru);padding-bottom:12px;flex-wrap:wrap;gap:10px}
h1{font-size:20px;margin:0;font-weight:600;letter-spacing:-.01em}
.badge{display:inline-flex;align-items:center;gap:6px;background:rgba(78,201,176,0.12);border:1px solid rgba(78,201,176,0.3);color:var(--ok);font-size:11px;padding:3px 8px;border-radius:4px;font-family:"IBM Plex Mono",monospace}
.badge.warn{background:rgba(229,147,78,0.12);border-color:rgba(229,147,78,0.3);color:var(--warn)}
.badge.bad{background:rgba(231,108,113,0.12);border-color:rgba(231,108,113,0.3);color:var(--bad)}
.sub{color:var(--i3);font-size:12px;font-family:"IBM Plex Mono",monospace}
h2{font-size:11.5px;font-family:"IBM Plex Mono",monospace;letter-spacing:.13em;text-transform:uppercase;color:var(--i3);margin:24px 0 10px;font-weight:600}
.g{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.c{background:var(--pan);border:1px solid var(--ru);border-radius:6px;padding:10px 14px}
.l{font-family:"IBM Plex Mono",monospace;font-size:9.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--i3)}
.v{font-size:22px;font-weight:600;font-variant-numeric:tabular-nums;line-height:1.2;margin-top:2px;font-family:"IBM Plex Mono",monospace}
.u{font-size:11px;color:var(--i3);font-weight:400}
.n{font-size:11px;color:var(--i3);margin-top:2px}
.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}.info{color:var(--info)}
svg{display:block;width:100%;height:46px}

/* Map & Camera Section */
.hero-grid{display:grid;grid-template-columns:1.25fr 1fr;gap:14px;margin-bottom:14px}
@media(max-width:1060px){.hero-grid{grid-template-columns:1fr}}

.map-card{background:var(--pan);border:1px solid var(--ru);border-radius:6px;padding:12px 14px;display:flex;flex-direction:column}
.map-toolbar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:8px 0}
.btn-group{display:inline-flex;border:1px solid var(--ru);border-radius:4px;overflow:hidden}
.btn{background:var(--pan2);border:none;color:var(--i2);padding:5px 11px;font-size:11.5px;font-family:"IBM Plex Mono",monospace;cursor:pointer;transition:all .15s}
.btn:hover{background:var(--ru);color:#fff}
.btn.active{background:var(--accent);color:#fff;font-weight:600}
.btn-snap{background:#238636;color:#fff;border:none;padding:5px 12px;border-radius:4px;font-size:11.5px;font-family:"IBM Plex Mono",monospace;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.btn-snap:hover{background:#2ea043}

.map-container{position:relative;width:100%;aspect-ratio:1/1;max-height:540px;background:#050907;border:1px solid var(--ru);border-radius:4px;overflow:hidden}
#map-canvas{width:100%;height:100%;display:block;cursor:crosshair}
.map-status-overlay{position:absolute;bottom:8px;left:8px;background:rgba(9,12,14,0.85);backdrop-filter:blur(4px);padding:4px 8px;border-radius:4px;border:1px solid var(--ru);font-family:"IBM Plex Mono",monospace;font-size:11px;color:var(--i2)}
.map-legend{display:flex;gap:14px;flex-wrap:wrap;margin-top:8px;font-family:"IBM Plex Mono",monospace;font-size:11px;color:var(--i2)}
.leg-item{display:flex;align-items:center;gap:5px}
.leg-dot{width:8px;height:8px;border-radius:50%}

.cams-column{display:flex;flex-direction:column;gap:12px}
.cam-card{background:var(--pan);border:1px solid var(--ru);border-radius:6px;padding:10px 12px;flex:1;display:flex;flex-direction:column}
.cam-box{position:relative;width:100%;aspect-ratio:16/9;background:#030507;border:1px solid var(--ru);border-radius:4px;overflow:hidden;margin-top:6px}
.cam-box.square{aspect-ratio:1/1}
.cam-img{width:100%;height:100%;object-fit:cover;display:block}
.cam-tag{position:absolute;top:6px;left:6px;background:rgba(0,0,0,0.7);padding:2px 6px;border-radius:3px;font-family:"IBM Plex Mono",monospace;font-size:10px;letter-spacing:.05em;color:#fff}

.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(72px,1fr));gap:8px}
.row .v{font-size:17px}
</style></head><body><div class="wrap">

<header>
  <div>
    <h1>Husky1 / Drone1 &mdash; Hercules Forest Map Dashboard</h1>
    <div class="sub" id="hdr">Connecting to Hercules simulation…</div>
  </div>
  <div style="display:flex;gap:8px;align-items:center">
    <div id="badge-hercules" class="badge">● LINKED TO HERCULES MAP</div>
    <div id="badge-hz" class="badge">333 Hz IMU</div>
  </div>
</header>

<div class="hero-grid">
  <!-- MAP COLUMN -->
  <div class="map-card">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <div class="l">Hercules Window Map (/Game/Maps/HerculesForestMap)</div>
      <div id="coord-txt" class="sub" style="color:var(--ok)">Husky: X=0.0m Y=0.0m</div>
    </div>

    <div class="map-toolbar">
      <div class="btn-group">
        <button id="btn-full" class="btn active" onclick="setMode('full')">Full Level (300m)</button>
        <button id="btn-follow" class="btn" onclick="setMode('follow')">Follow Rover (60m)</button>
      </div>

      <div style="display:flex;gap:12px;align-items:center;font-size:11px;font-family:'IBM Plex Mono',monospace">
        <label style="cursor:pointer"><input type="checkbox" id="chk-ortho" checked onchange="redraw()"> Satellite Orthomap</label>
        <label style="cursor:pointer"><input type="checkbox" id="chk-corridor" checked onchange="redraw()"> Trail</label>
        <label style="cursor:pointer"><input type="checkbox" id="chk-fov" checked onchange="redraw()"> UAV FOV</label>
      </div>

      <button class="btn-snap" onclick="triggerSnap()">
        <span id="snap-icon">📸</span> <span id="snap-txt">Refresh Map</span>
      </button>
    </div>

    <div class="map-container">
      <canvas id="map-canvas" width="600" height="600"></canvas>
      <div class="map-status-overlay" id="mouse-coords">Cursor: X=0.0m | Y=0.0m</div>
    </div>

    <div class="map-legend">
      <div class="leg-item"><div class="leg-dot" style="background:#E5934E"></div><span>Husky1 (Rover)</span></div>
      <div class="leg-item"><div class="leg-dot" style="background:#4EC9B0"></div><span>Drone1 (UAV)</span></div>
      <div class="leg-item"><div class="leg-dot" style="background:#79B8FF"></div><span>UAV Footprint</span></div>
      <div class="leg-item"><div class="leg-dot" style="background:#E5C07B;border-radius:0;width:10px;height:2px"></div><span>Trail Path</span></div>
    </div>
  </div>

  <!-- IN-GAME CAMERAS COLUMN -->
  <div class="cams-column">
    <div class="cam-card">
      <div class="l">Husky Front Camera &mdash; In-Game Driver View</div>
      <div class="cam-box">
        <span class="cam-tag">HUSKY FRONT 1280x720</span>
        <img id="img-husky" class="cam-img" src="/camera/husky.png" alt="Husky Front Camera">
      </div>
      <div class="n" style="margin-top:6px">Streaming directly from Hercules vehicle viewport (/husky/camera/front).</div>
    </div>

    <div class="cam-card">
      <div class="l">Drone Nadir Camera &mdash; Overhead Aerial Terrain View</div>
      <div class="cam-box square">
        <span class="cam-tag">DRONE NADIR 1280x1280</span>
        <img id="img-drone" class="cam-img" src="/camera/drone.png" alt="Drone Nadir Camera">
      </div>
      <div class="n" style="margin-top:6px">Top-down 90° FOV terrain perception camera (/drone/camera/downward).</div>
    </div>
  </div>
</div>

<h2>Label Validity (Feature Extraction Window)</h2>
<div class="g" id="valid"></div>

<h2>IMU Telemetry (333 Hz Sensor Clock)</h2>
<div class="g" id="imu"></div>

<h2>Motion Telemetry</h2>
<div class="g" id="motion"></div>

<h2>UAV Geometry & Nadir Coverage</h2>
<div class="g" id="uav"></div>

<h2>Health & Diagnostics</h2>
<div class="g" id="health"></div>
</div>

<script>
function spark(a,col,zero){if(!a||a.length<2)return'';
 var n=a.length,mn=Math.min.apply(null,a),mx=Math.max.apply(null,a);
 if(zero){var m=Math.max(Math.abs(mn),Math.abs(mx))||1;mn=-m;mx=m;}
 var r=(mx-mn)||1,pts=a.map(function(v,i){return (i/(n-1)*100).toFixed(2)+','+(42-(v-mn)/r*38).toFixed(2)}).join(' ');
 var z=zero?'<line x1="0" y1="'+(42-(0-mn)/r*38).toFixed(2)+'" x2="100" y2="'+(42-(0-mn)/r*38).toFixed(2)+'" stroke="var(--ru)" stroke-width=".5"/>':'';
 return '<svg viewBox="0 0 100 46" preserveAspectRatio="none">'+z+'<polyline points="'+pts+'" fill="none" stroke="'+col+'" stroke-width="1.2" vector-effect="non-scaling-stroke"/></svg>';}

function card(l,v,u,n,cls){return '<div class="c"><div class="l">'+l+'</div><div class="v '+(cls||'')+'">'+v+(u?' <span class="u">'+u+'</span>':'')+'</div>'+(n?'<div class="n">'+n+'</div>':'')+'</div>';}
function f(x,d){return (x===null||x===undefined)?'—':Number(x).toFixed(d===undefined?2:d);}

const canvas = document.getElementById('map-canvas');
const ctx = canvas.getContext('2d');
let orthoImg = new Image();
orthoImg.src = '/map/forest_ortho.png?t=' + Date.now();

let viewMode = 'full'; // 'full' or 'follow'
let lastData = null;

function setMode(m){
  viewMode = m;
  document.getElementById('btn-full').classList.toggle('active', m === 'full');
  document.getElementById('btn-follow').classList.toggle('active', m === 'follow');
  redraw();
}

function redraw(){
  if(lastData) drawMap(lastData);
}

async function triggerSnap(){
  const btn = document.getElementById('snap-txt');
  btn.textContent = 'Snapping...';
  try{
    let res = await fetch('/action/refresh_map');
    let j = await res.json();
    if(j.status === 'ok'){
      orthoImg = new Image();
      orthoImg.onload = redraw;
      orthoImg.src = '/map/forest_ortho.png?t=' + Date.now();
      btn.textContent = 'Map Refreshed!';
    } else {
      btn.textContent = 'Failed';
    }
  }catch(e){
    btn.textContent = 'Error';
  }
  setTimeout(() => { btn.textContent = 'Refresh Map'; }, 2000);
}

// Coordinate mapping:
// In AirSim NED: +X is North (up), +Y is East (right).
// Full level: X in [-150, 150], Y in [-150, 150] (300m x 300m).
// Orthomap is 1280x1280 px covering exactly 300m x 300m centered at (0,0).
const RAW_SPAN = 300.0;
const RAW_PPM = 1280.0 / RAW_SPAN; // 4.2667 px/m

function worldToScreen(wx, wy, cw, ch, hx, hy){
  if(viewMode === 'full'){
    let scale = cw / RAW_SPAN;
    let sx = (cw / 2) + wy * scale;
    let sy = (ch / 2) - wx * scale;
    return [sx, sy, scale];
  } else {
    // Follow mode: 60m span centered on Husky
    let span = 60.0;
    let scale = cw / span;
    let sx = (cw / 2) + (wy - hy) * scale;
    let sy = (ch / 2) - (wx - hx) * scale;
    return [sx, sy, scale];
  }
}

function screenToWorld(sx, sy, cw, ch, hx, hy){
  if(viewMode === 'full'){
    let scale = cw / RAW_SPAN;
    let wy = (sx - cw / 2) / scale;
    let wx = -(sy - ch / 2) / scale;
    return [wx, wy];
  } else {
    let span = 60.0;
    let scale = cw / span;
    let wy = (sx - cw / 2) / scale + hy;
    let wx = -(sy - ch / 2) / scale + hx;
    return [wx, wy];
  }
}

canvas.addEventListener('mousemove', (e) => {
  if(!lastData) return;
  const rect = canvas.getBoundingClientRect();
  const sx = (e.clientX - rect.left) * (canvas.width / rect.width);
  const sy = (e.clientY - rect.top) * (canvas.height / rect.height);
  const [wx, wy] = screenToWorld(sx, sy, canvas.width, canvas.height, lastData.hx||0, lastData.hy||0);
  const dist = Math.hypot(wx - (lastData.hx||0), wy - (lastData.hy||0));
  document.getElementById('mouse-coords').textContent =
    'Cursor: X=' + f(wx, 1) + 'm | Y=' + f(wy, 1) + 'm · Dist to Husky: ' + f(dist, 1) + 'm';
});

function drawMap(d){
  const cw = canvas.width, ch = canvas.height;
  ctx.fillStyle = '#060d09';
  ctx.fillRect(0, 0, cw, ch);

  const hx = d.hx || 0.0, hy = d.hy || 0.0;
  const showOrtho = document.getElementById('chk-ortho').checked;
  const showCorridor = document.getElementById('chk-corridor').checked;
  const showFov = document.getElementById('chk-fov').checked;

  // 1. Draw Orthomosaic Background from Hercules
  if(showOrtho && orthoImg.complete && orthoImg.naturalWidth > 0){
    if(viewMode === 'full'){
      ctx.drawImage(orthoImg, 0, 0, cw, ch);
    } else {
      // Crop around Husky
      let spanM = 60.0;
      let srcW = spanM * RAW_PPM;
      let srcH = spanM * RAW_PPM;
      let srcX = 640 + hy * RAW_PPM - srcW / 2;
      let srcY = 640 - hx * RAW_PPM - srcH / 2;
      ctx.drawImage(orthoImg, srcX, srcY, srcW, srcH, 0, 0, cw, ch);
    }
  }

  // 2. Coordinate Grid Lines
  ctx.strokeStyle = showOrtho ? 'rgba(255,255,255,0.12)' : 'rgba(255,255,255,0.06)';
  ctx.lineWidth = 1;
  let gridStep = viewMode === 'full' ? 25 : 10;
  let minCoord = viewMode === 'full' ? -150 : Math.floor((Math.min(hx, hy) - 40) / 10) * 10;
  let maxCoord = viewMode === 'full' ? 150 : Math.ceil((Math.max(hx, hy) + 40) / 10) * 10;

  for(let c = minCoord; c <= maxCoord; c += gridStep){
    let [x1, y1] = worldToScreen(c, -150, cw, ch, hx, hy);
    let [x2, y2] = worldToScreen(c, 150, cw, ch, hx, hy);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();

    let [qx1, qy1] = worldToScreen(-150, c, cw, ch, hx, hy);
    let [qx2, qy2] = worldToScreen(150, c, cw, ch, hx, hy);
    ctx.beginPath(); ctx.moveTo(qx1, qy1); ctx.lineTo(qx2, qy2); ctx.stroke();
  }

  // 3. Trail Corridor & Centerline
  if(showCorridor){
    let [, , scale] = worldToScreen(0, 0, cw, ch, hx, hy);
    // Trail ribbon
    ctx.strokeStyle = showOrtho ? 'rgba(229,192,123,0.35)' : 'rgba(90,160,100,0.3)';
    ctx.lineWidth = 8.0 * scale;
    ctx.beginPath();
    for(let x = -100; x <= 100; x += 2){
      let y = 3.5 * Math.sin(x / 25.0);
      let [sx, sy] = worldToScreen(x, y, cw, ch, hx, hy);
      if(x === -100) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
    }
    ctx.stroke();

    // Centerline dashed
    ctx.strokeStyle = '#E5C07B';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    for(let x = -100; x <= 100; x += 2){
      let y = 3.5 * Math.sin(x / 25.0);
      let [sx, sy] = worldToScreen(x, y, cw, ch, hx, hy);
      if(x === -100) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
    }
    ctx.stroke();
    ctx.setLineDash([]);
  }

  // 4. Trajectory Trails
  if(d.path_husky && d.path_husky.length > 1){
    ctx.strokeStyle = '#E5934E';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    d.path_husky.forEach((pt, i) => {
      let [sx, sy] = worldToScreen(pt[0], pt[1], cw, ch, hx, hy);
      if(i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
    });
    ctx.stroke();
  }

  if(d.path_drone && d.path_drone.length > 1){
    ctx.strokeStyle = 'rgba(78,201,176,0.6)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    d.path_drone.forEach((pt, i) => {
      let [sx, sy] = worldToScreen(pt[0], pt[1], cw, ch, hx, hy);
      if(i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
    });
    ctx.stroke();
  }

  // 5. Drone Ground FOV Footprint
  const dx = d.dx || 0.0, dy = d.dy || 0.0;
  const [sdx, sdy, sc] = worldToScreen(dx, dy, cw, ch, hx, hy);
  if(showFov){
    const halfSpanM = Math.max(d.half_fov || 8.0, 1.0);
    const fovPx = halfSpanM * sc;
    ctx.strokeStyle = d.seen ? '#4EC9B0' : '#E76C71';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([5, 4]);
    ctx.strokeRect(sdx - fovPx, sdy - fovPx, fovPx * 2, fovPx * 2);
    ctx.fillStyle = d.seen ? 'rgba(78,201,176,0.06)' : 'rgba(231,108,113,0.06)';
    ctx.fillRect(sdx - fovPx, sdy - fovPx, fovPx * 2, fovPx * 2);
    ctx.setLineDash([]);
  }

  // 6. Drone Quadrotor Icon
  ctx.save();
  ctx.translate(sdx, sdy);
  ctx.rotate((d.dyaw || 0) * Math.PI / 180);
  ctx.strokeStyle = '#4EC9B0';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(-8, -8); ctx.lineTo(8, 8);
  ctx.moveTo(-8, 8); ctx.lineTo(8, -8);
  ctx.stroke();
  ctx.fillStyle = '#4EC9B0';
  ctx.beginPath(); ctx.arc(0, 0, 4, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // 7. Husky Rover Vehicle Icon
  const [shx, shy] = worldToScreen(hx, hy, cw, ch, hx, hy);
  ctx.save();
  ctx.translate(shx, shy);
  // Heading: in NED, yaw=0 is +X (Up). In canvas, rotate around Z
  ctx.rotate((d.yaw || 0) * Math.PI / 180);
  // Rover body: length along X (North/Up is forward in our vehicle frame)
  ctx.fillStyle = '#E5934E';
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.roundRect(-5, -9, 10, 18, 2);
  ctx.fill();
  ctx.stroke();
  // Front bumper / heading vector
  ctx.strokeStyle = '#FFD54F';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(0, -9); ctx.lineTo(0, -17);
  ctx.stroke();
  ctx.restore();

  document.getElementById('coord-txt').textContent =
    'Husky: X=' + f(hx, 1) + 'm Y=' + f(hy, 1) + 'm Yaw=' + f(d.yaw, 1) + '° | Drone AGL=' + f(d.agl, 1) + 'm';
}

let lastImgTick = 0;
async function tick(){
  let d;
  try{
    d = await (await fetch('/data')).json();
  }catch(e){
    document.getElementById('hdr').textContent='Lost connection to simulation server.';
    document.getElementById('badge-hercules').className = 'badge bad';
    document.getElementById('badge-hercules').textContent = '● DISCONNECTED';
    return;
  }
  lastData = d;
  document.getElementById('hdr').textContent =
    (d.connected?'Active HERCULES Session':'Waiting for Simulation')+' · '+d.imu_hz.toFixed(1)+' Hz IMU · '+d.imu_n+' samples · '+(d.err||'Simulation Physics Nominal');
  document.getElementById('badge-hercules').className = d.connected ? 'badge' : 'badge bad';
  document.getElementById('badge-hercules').textContent = d.connected ? '● LINKED TO HERCULES MAP' : '● DISCONNECTED';
  document.getElementById('badge-hz').textContent = d.imu_hz.toFixed(0) + ' Hz IMU';

  drawMap(d);

  const now = Date.now();
  if(now - lastImgTick > 350){
    lastImgTick = now;
    document.getElementById('img-husky').src = '/camera/husky.png?t=' + now;
    document.getElementById('img-drone').src = '/camera/drone.png?t=' + now;
  }

  var vc = d.valid ? 'ok' : 'bad';
  document.getElementById('valid').innerHTML =
    card('status', d.valid ? 'VALID' : 'WAITING', '', d.reason, vc)+
    card('valid fraction', (d.valid_frac * 100).toFixed(0), '%', 'last 20 s', d.valid_frac > 0.8 ? 'ok' : (d.valid_frac > 0.4 ? 'warn' : 'bad'))+
    card('usable motion', f(d.usable_s, 1), 's', 'cumulative banked')+
    card('speed band', '0.3 – 1.5', 'm/s', 'accepted capture window');

  document.getElementById('imu').innerHTML =
    '<div class="c"><div class="l">accel z (vertical)</div><div class="v">'+f(d.az)+' <span class="u">m/s²</span></div>'+spark(d.trace_az,'var(--info)')+'</div>'+
    '<div class="c"><div class="l">angular rate |wx,wy|</div><div class="v">'+f(d.trace_w.slice(-1)[0],3)+' <span class="u">rad/s</span></div>'+spark(d.trace_w,'var(--warn)')+'</div>'+
    '<div class="c"><div class="l">Mz (live roughness)</div><div class="v '+(d.mz===null?'warn':'')+'">'+(d.mz===null?'n/a':f(d.mz,4))+'</div>'+
      (d.mz===null?'<div class="n">waiting for motion</div>':spark(d.trace_mz,'var(--ok)'))+'</div>'+
    '<div class="c"><div class="l">accel x / y</div><div class="row"><div><div class="l">ax</div><div class="v">'+f(d.ax)+'</div></div>'+
      '<div><div class="l">ay</div><div class="v">'+f(d.ay)+'</div></div></div></div>'+
    '<div class="c"><div class="l">gyro x / y / z</div><div class="row"><div><div class="l">wx</div><div class="v">'+f(d.wx,2)+'</div></div>'+
      '<div><div class="l">wy</div><div class="v">'+f(d.wy,2)+'</div></div><div><div class="l">wz</div><div class="v">'+f(d.wz,2)+'</div></div></div></div>';

  document.getElementById('motion').innerHTML =
    '<div class="c"><div class="l">speed</div><div class="v '+(d.speed>=0.3&&d.speed<=1.5?'ok':'warn')+'">'+f(d.speed)+' <span class="u">m/s</span></div>'+spark(d.trace_speed,'var(--ok)')+'</div>'+
    card('yaw rate', f(d.yaw_rate, 3), 'rad/s', 'limit 0.2', d.yaw_rate <= 0.2 ? 'ok' : 'bad')+
    card('distance driven', f(d.distance, 1), 'm', 'odometry')+
    card('heading', f(d.yaw, 1), '°', 'roll '+f(d.roll,1)+'° pitch '+f(d.pitch,1)+'°')+
    card('motor RPM', d.maxrpm>0?(d.rpm/d.maxrpm*100).toFixed(0):'—', '%', f(d.rpm,0)+' rpm')+
    card('collisions', d.collision_count, '', 'Husky', d.collided ? 'bad' : '');

  document.getElementById('uav').innerHTML =
    card('AGL altitude', f(d.agl, 2), 'm', 'above ground level')+
    card('lead distance', f(d.lead, 2), 'm', d.seen ? 'Husky in nadir FOV' : 'Husky outside FOV', d.seen ? 'ok' : 'bad')+
    card('camera tilt', f(d.drone_tilt, 2), '°', 'nadir assumes 0°', d.drone_tilt < 2 ? 'ok' : 'warn')+
    card('flight state', d.landed ? 'FLYING' : 'LANDED', '', '', d.landed ? 'ok' : 'warn')+
    card('UAV collision', d.drone_collided ? 'YES' : 'NONE', '', 'Drone1', d.drone_collided ? 'bad' : '');

  document.getElementById('health').innerHTML =
    card('IMU rate', f(d.imu_hz, 1), 'Hz', 'sensor timestamp clock', d.imu_hz > 60 ? 'ok' : 'bad')+
    card('IMU jitter', f(d.imu_jitter, 4), '', 'tolerance 0.02', d.imu_jitter <= 0.02 ? 'ok' : 'warn')+
    card('GPS', d.gps ? f(d.gps.lat, 5) + ', ' + f(d.gps.lon, 5) : '—', '', d.gps ? 'alt ' + f(d.gps.alt, 1) + ' m' : 'no fix')+
    card('gear / brake', d.gear + ' / ' + (d.handbrake ? 'ON' : 'off'), '', '');
}

tick();
setInterval(tick, 200);
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        p = self.path.split("?")[0].rstrip("/")
        if p.endswith("/data"):
            with LOCK:
                body = json.dumps(S).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif p.endswith("/camera/husky.png"):
            with LOCK:
                img = CAMERA_FRAMES.get("husky", b"")
            if img:
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(img)))
                self.end_headers()
                self.wfile.write(img)
            else:
                self.send_response(404)
                self.end_headers()
        elif p.endswith("/camera/drone.png"):
            with LOCK:
                img = CAMERA_FRAMES.get("drone", b"")
            if img:
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(img)))
                self.end_headers()
                self.wfile.write(img)
            else:
                self.send_response(404)
                self.end_headers()
        elif p.endswith("/map/forest_ortho.png"):
            with LOCK:
                img = ORTHO_BYTES
            if img:
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(img)))
                self.end_headers()
                self.wfile.write(img)
            else:
                self.send_response(404)
                self.end_headers()
        elif p.endswith("/action/refresh_map"):
            success = snap_orthomap()
            res = json.dumps({"status": "ok" if success else "failed"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(res)))
            self.end_headers()
            self.wfile.write(res)
        else:
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8770)
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--vehicle", default="Husky1")
    ap.add_argument("--imu-name", default="imu")
    ap.add_argument("--state-hz", type=float, default=20.0)
    a = ap.parse_args()
    load_spawn()
    print(f"Spawn offsets: {SPAWN}")
    threading.Thread(target=imu_worker, args=(a.car_port, a.vehicle, a.imu_name), daemon=True).start()
    threading.Thread(target=state_worker, args=(a.car_port, a.state_hz), daemon=True).start()
    threading.Thread(target=camera_worker, args=(a.car_port,), daemon=True).start()
    print(f"Telemetry dashboard running: http://127.0.0.1:{a.port}")
    HTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    raise SystemExit(main())
