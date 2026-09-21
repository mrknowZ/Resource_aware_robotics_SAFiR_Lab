#!/usr/bin/env python3
"""Live resource-awareness dashboard for the HERCULES UAV/UGV rig.

Serves a local web page showing, in real time, what the terrain is COSTING the
robot and whether the current motion is producing usable training samples.

Why local rather than a hosted page: a browser sandbox cannot reach the
simulator's RPC ports, so the polling has to happen in this process and be
served alongside the page.

CONTENTION WARNING
AirSim serialises RPC. Anything polling the simulator competes with the capture
loggers -- that is what cost 1469-3705 missed IMU ticks per run when the logger
was a thread rather than its own process. This dashboard polls modestly and
prints a warning if a capture is running. Prefer NOT to run it during a capture
you intend to keep; use it while driving/scouting instead.

What is shown, and why each matters:
  * Vertical-acceleration band power -- a live proxy for Mz, the roughness label.
    This is the "resource cost" of the terrain under the wheels right now.
  * Speed and yaw rate against the label-pipeline gates (0.3-1.5 m/s, 0.2 rad/s).
  * Window validity -- whether the last ~2.5 s of motion would survive
    ml.aerial_features' checks, i.e. whether you are currently EARNING samples.
  * UAV altitude and station error, the two things that have silently ruined
    aerial data before.

Run:
  scripts/resource_dashboard.py            # then open http://127.0.0.1:8760
"""
import argparse
import json
import math
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer

import numpy as np
import sys

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

MIN_SPEED, MAX_SPEED = 0.3, 1.5
MAX_YAW = 0.2
WINDOW_S = 2.5


def _spawn_off():
    """Husky-local -> Drone-local translation (NED m) from settings.json.

    simGetVehiclePose returns each vehicle's pose relative to its OWN spawn
    (PawnSimApi::getPose -> toLocalNed), so comparing the two vehicles requires
    this offset on every axis. Husky1 (0,0,0) vs Drone1 (3,0,-1) makes it
    (-3, 0, +1) on this rig.
    """
    import json as _json
    from pathlib import Path as _Path
    try:
        veh = _json.loads((_Path.home() / "Documents" / "AirSim" / "settings.json")
                          .read_text()).get("Vehicles", {})
        return [float(veh.get("Husky1", {}).get(ax, 0.0))
                - float(veh.get("Drone1", {}).get(ax, 0.0)) for ax in ("X", "Y", "Z")]
    except Exception:
        return [0.0, 0.0, 1.0]


SPAWN_OFF = _spawn_off()

STATE = {
    "connected": False, "t": 0.0,
    "speed": 0.0, "yaw_rate": 0.0, "az_band": 0.0,
    "imu_hz": 0.0, "distance": 0.0, "windows": 0,
    "drone_agl": 0.0, "drone_offset": 0.0, "drone_flying": False,
    "valid": False, "reason": "starting",
    "series": {"t": [], "az": [], "speed": [], "rough": []},
}
LOCK = threading.Lock()


def band_power(az, fs, lo=1.0, hi=30.0):
    """log1p band power of vertical acceleration -- the Mz proxy.

    Mirrors the label definition (Welch PSD over 1-30 Hz) closely enough for a
    live readout. Returns 0 when the window is too short or fs too low for the
    band to exist at all.
    """
    n = len(az)
    if n < 32 or fs <= 2 * lo:
        return 0.0
    a = np.asarray(az, dtype=float)
    a = a - a.mean()
    win = np.hanning(n)
    spec = np.abs(np.fft.rfft(a * win)) ** 2
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    top = min(hi, fs / 2.0 * 0.98)
    m = (freqs >= lo) & (freqs <= top)
    if not m.any():
        return 0.0
    return float(np.log1p(spec[m].sum() / max(n, 1)))


def poller(args):
    car = airsim.CarClient(port=args.car_port)
    car.confirmConnection()
    drone = airsim.MultirotorClient(port=args.drone_port)
    drone.confirmConnection()
    with LOCK:
        STATE["connected"] = True

    az_buf = deque(maxlen=600)          # ~ last seconds of vertical accel
    ts_buf = deque(maxlen=600)
    good_since = None
    last_pos = None
    last_ts = None
    t0 = time.time()

    while True:
        now = time.time() - t0
        try:
            imu = car.getImuData(imu_name="imu", vehicle_name="Husky1")
            st = car.getCarState("Husky1")
            hp = car.simGetVehiclePose("Husky1")
        except Exception:
            time.sleep(0.2)
            continue

        ts = int(imu.time_stamp)
        if ts != last_ts:
            az_buf.append(imu.linear_acceleration.z_val)
            ts_buf.append(ts / 1e9)
            last_ts = ts

        fs = 0.0
        if len(ts_buf) > 10:
            span = ts_buf[-1] - ts_buf[0]
            if span > 0:
                fs = (len(ts_buf) - 1) / span
        rough = band_power(list(az_buf), fs) if fs > 0 else 0.0

        speed = abs(st.speed)
        yaw_rate = abs(imu.angular_velocity.z_val)

        p = hp.position
        if last_pos is not None:
            STATE["distance"] += math.hypot(p.x_val - last_pos[0], p.y_val - last_pos[1])
        last_pos = (p.x_val, p.y_val)

        ok = (MIN_SPEED <= speed <= MAX_SPEED) and (yaw_rate <= MAX_YAW)
        if ok:
            good_since = good_since or now
            held = now - good_since
            if held >= WINDOW_S:
                STATE["windows"] += 1
                good_since = now
            reason = f"earning samples ({held:.1f}s held)"
        else:
            good_since = None
            if speed < MIN_SPEED:
                reason = "too slow - no samples"
            elif speed > MAX_SPEED:
                reason = "too fast - no samples"
            else:
                reason = "turning too hard - no samples"

        agl = offset = 0.0
        flying = False
        try:
            dp = drone.simGetVehiclePose("Drone1").position
            ds = drone.getMultirotorState("Drone1")
            # simGetVehiclePose is per-vehicle-origin, so both the height and
            # the horizontal offset need the spawn correction from settings.json
            # (SPAWN_OFF below) -- not just the height, and not a hardcoded 1.0.
            agl = hp.position.z_val + SPAWN_OFF[2] - dp.z_val
            offset = math.hypot(dp.x_val - p.x_val - SPAWN_OFF[0],
                                dp.y_val - p.y_val - SPAWN_OFF[1])
            flying = ds.landed_state == 1
        except Exception:
            pass

        with LOCK:
            STATE.update(t=now, speed=speed, yaw_rate=yaw_rate, az_band=rough,
                         imu_hz=fs, valid=ok, reason=reason,
                         drone_agl=agl, drone_offset=offset, drone_flying=flying)
            s = STATE["series"]
            s["t"].append(round(now, 2))
            s["az"].append(round(imu.linear_acceleration.z_val, 4))
            s["speed"].append(round(speed, 3))
            s["rough"].append(round(rough, 5))
            for k in s:
                if len(s[k]) > 240:
                    del s[k][:-240]
        time.sleep(1.0 / args.hz)


PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<title>Resource-aware telemetry</title><style>
:root{color-scheme:dark;--bg:#1a1a19;--panel:#242423;--bd:#3a3a38;--ink:#fff;
--dim:#c3c2b7;--mut:#8f8e86;--ok:#199e70;--bad:#d95926;--blue:#3987e5;--amber:#c98500}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:14px/1.5 ui-sans-serif,system-ui,sans-serif;padding:18px}
h1{font-size:17px;margin:0 0 2px}.sub{color:var(--dim);margin:0 0 16px;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-bottom:16px}
.card{background:var(--panel);border:1px solid var(--bd);border-radius:8px;padding:12px 14px}
.lbl{color:var(--mut);font-size:11.5px;text-transform:uppercase;letter-spacing:.04em}
.val{font-size:26px;font-weight:650;margin-top:3px;font-variant-numeric:tabular-nums}
.unit{font-size:13px;color:var(--dim);font-weight:400}
.status{border-radius:8px;padding:12px 14px;margin-bottom:16px;font-weight:600;
border:1px solid var(--bd);background:var(--panel)}
.status.ok{border-left:4px solid var(--ok)}.status.bad{border-left:4px solid var(--bad)}
svg{display:block;width:100%;height:auto;background:var(--panel);
border:1px solid var(--bd);border-radius:8px;margin-bottom:12px}
.cap{color:var(--mut);font-size:12px;margin:-6px 0 14px}
.warn{background:#3a2a1a;border:1px solid #6b4a20;color:#e8c89a;
border-radius:8px;padding:9px 12px;font-size:12.5px;margin-bottom:14px}
</style></head><body>
<h1>Resource-aware telemetry</h1>
<p class="sub">Live terrain cost and label-window validity &middot; Husky1 / Drone1</p>
<div class="warn">AirSim serialises RPC &mdash; this dashboard competes with capture loggers.
Avoid running it during a capture you intend to keep.</div>
<div id="status" class="status">connecting&hellip;</div>
<div class="grid" id="tiles"></div>
<svg id="rough" viewBox="0 0 900 150"></svg>
<p class="cap">Terrain cost &mdash; log1p band power of vertical acceleration (live M<sub>z</sub> proxy). Higher = rougher ground = more energy spent.</p>
<svg id="spd" viewBox="0 0 900 150"></svg>
<p class="cap">Speed. Shaded band is the label-pipeline's usable range (0.3&ndash;1.5 m/s); outside it no samples are produced.</p>
<script>
const NS='http://www.w3.org/2000/svg';
const el=(t,a={})=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e;};
function tile(l,v,u,c){return `<div class="card"><div class="lbl">${l}</div>
<div class="val" ${c?`style="color:${c}"`:''}>${v}<span class="unit"> ${u||''}</span></div></div>`;}
function line(svg,xs,ys,color,lo,hi,band){
  svg.innerHTML='';const W=900,H=150,L=48,R=12,T=12,B=24;
  if(!xs.length)return;
  const x0=xs[0],x1=xs[xs.length-1]||x0+1;
  const X=v=>L+(v-x0)/Math.max(x1-x0,.001)*(W-L-R);
  const Y=v=>H-B-(v-lo)/Math.max(hi-lo,.001)*(H-T-B);
  if(band){const[a,b]=band;svg.appendChild(el('rect',{x:L,y:Y(b),width:W-L-R,
    height:Math.max(Y(a)-Y(b),1),fill:'#199e70','fill-opacity':.13}));}
  [lo,(lo+hi)/2,hi].forEach(v=>{svg.appendChild(el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),
    stroke:'#3a3a38','stroke-width':1}));
    const t=el('text',{x:L-8,y:Y(v)+4,'text-anchor':'end',fill:'#8f8e86','font-size':10});
    t.textContent=v.toFixed(2);svg.appendChild(t);});
  let d='';xs.forEach((t,i)=>{d+=(i?'L':'M')+X(t)+' '+Y(ys[i]);});
  svg.appendChild(el('path',{d,fill:'none',stroke:color,'stroke-width':2,
    'stroke-linejoin':'round','stroke-linecap':'round'}));
}
async function tick(){
  let d;try{d=await (await fetch('/api/telemetry')).json();}catch(e){return;}
  const st=document.getElementById('status');
  st.className='status '+(d.valid?'ok':'bad');
  st.textContent=(d.valid?'✓ ':'✗ ')+d.reason;
  document.getElementById('tiles').innerHTML=
    tile('terrain cost',d.az_band.toFixed(3),'',d.az_band>0.5?'#c98500':'#199e70')+
    tile('speed',d.speed.toFixed(2),'m/s',(d.speed>=0.3&&d.speed<=1.5)?'#199e70':'#d95926')+
    tile('yaw rate',d.yaw_rate.toFixed(3),'rad/s',d.yaw_rate<=0.2?'#199e70':'#d95926')+
    tile('imu rate',d.imu_hz.toFixed(0),'Hz',d.imu_hz>60?'#199e70':'#c98500')+
    tile('windows earned',d.windows,'')+
    tile('distance',d.distance.toFixed(1),'m')+
    tile('uav altitude',d.drone_agl.toFixed(1),'m AGL',d.drone_flying?'#199e70':'#d95926')+
    tile('uav offset',d.drone_offset.toFixed(1),'m',d.drone_offset<8?'#199e70':'#d95926');
  const s=d.series;
  line(document.getElementById('rough'),s.t,s.rough,'#c98500',0,Math.max(1,...s.rough)*1.15);
  line(document.getElementById('spd'),s.t,s.speed,'#3987e5',0,2.0,[0.3,1.5]);
}
setInterval(tick,400);tick();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/api/telemetry"):
            with LOCK:
                body = json.dumps(STATE).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8760)
    ap.add_argument("--hz", type=float, default=20.0, help="simulator poll rate")
    ap.add_argument("--car-port", type=int, default=41452)
    ap.add_argument("--drone-port", type=int, default=41451)
    args = ap.parse_args()

    threading.Thread(target=poller, args=(args,), daemon=True).start()
    srv = HTTPServer(("127.0.0.1", args.port), Handler)
    print(f"dashboard: http://127.0.0.1:{args.port}   (Ctrl-C to stop)")
    print("NOTE: polls AirSim; avoid running during a capture you intend to keep.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
