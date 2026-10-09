#!/usr/bin/env python3
"""Passive outdoor field dashboard (read-only ROS subscriptions + local HTTP page).

Never publishes anything. Serves http://<laptop>:8080 with live IMU vibration, odometry
distance/speed, GNSS, battery, D435 image, robot recording status and the paper's
input/output definition. Usage (field laptop, ROS Humble sourced):
    python3 scripts/field/field_dashboard.py --ns /j100_0751 --port 8080
"""
import argparse
import json
import math
import subprocess
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np
import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import BatteryState, CompressedImage, Imu, NavSatFix
from geometry_msgs.msg import Twist

LOCK = threading.Lock()
S = {
    'imu': deque(maxlen=1500),      # (t, az, gx, gy, gz) 30 s at 50 Hz
    'vib': deque(maxlen=600),       # (t, rms_az over last 1 s)
    'odom': deque(maxlen=30000),    # (t, x, y, v) 10 min at 50 Hz
    'gps': deque(maxlen=600),       # (t, lat, lon, status)
    'battery': None, 'jpeg': None, 'img_t': None, 'rates': {}, 'rec': {}, 'counts': {},
    'odom0': None, 'path_m': 0.0, 'last_xy': None,
}
T0 = time.time()


def count(name):
    S['counts'].setdefault(name, deque(maxlen=400)).append(time.time())


class Listener(Node):
    def __init__(self, ns):
        super().__init__('field_dashboard_readonly')
        q = qos_profile_sensor_data
        self.create_subscription(Imu, f'{ns}/sensors/imu_0/data_raw', self.imu, q)
        self.create_subscription(Odometry, f'{ns}/platform/odom', self.odom, q)
        self.create_subscription(NavSatFix, f'{ns}/sensors/gps_0/fix', self.gps, q)
        self.create_subscription(BatteryState, f'{ns}/platform/bms/state', self.bat, q)
        self.create_subscription(CompressedImage, f'{ns}/sensors/camera_0/color/image_raw/compressed', self.img, q)
        self.create_subscription(Imu, f'{ns}/sensors/imu_0/data', self.att, q)
        self.create_subscription(Twist, f'{ns}/joy_teleop/cmd_vel', self.cmd, 10)
        self.last_img = 0.0

    def imu(self, m):
        t = time.time()
        with LOCK:
            S['imu'].append((t, m.linear_acceleration.z, m.angular_velocity.x,
                             m.angular_velocity.y, m.angular_velocity.z))
            recent = [a for (ti, a, *_) in S['imu'] if ti > t - 1.0]
            if len(recent) > 5:
                mu = sum(recent) / len(recent)
                S['vib'].append((t, math.sqrt(sum((a - mu) ** 2 for a in recent) / len(recent))))
        count('imu')

    def odom(self, m):
        p = m.pose.pose.position
        v = math.hypot(m.twist.twist.linear.x, m.twist.twist.linear.y)
        with LOCK:
            if S['odom0'] is None:
                S['odom0'] = (p.x, p.y)
            if S['last_xy'] is not None:
                step = math.hypot(p.x - S['last_xy'][0], p.y - S['last_xy'][1])
                if step < 0.5:  # ignore odometry resets/jumps
                    S['path_m'] += step
            S['last_xy'] = (p.x, p.y)
            S['odom'].append((time.time(), p.x, p.y, v))
        count('odom')

    def gps(self, m):
        with LOCK:
            S['gps'].append((time.time(), m.latitude, m.longitude, m.status.status))
        count('gps')

    def bat(self, m):
        with LOCK:
            S['battery'] = {'v': m.voltage, 'a': m.current,
                            'pct': m.percentage if math.isfinite(m.percentage) else None}
        count('battery')

    def img(self, m):
        count('camera')
        t = time.time()
        if t - self.last_img < 0.5:
            return
        self.last_img = t
        with LOCK:
            S['jpeg'] = bytes(m.data)
            S['img_t'] = t

    def att(self, m):
        q = m.orientation
        roll = math.degrees(math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y)))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x)))))
        w = math.hypot(m.angular_velocity.x, m.angular_velocity.y)
        with LOCK:
            S['att'] = (roll, pitch, w)
            S['att_max'] = max(S.get('att_max', 0.0), abs(roll), abs(pitch))

    def cmd(self, m):
        with LOCK:
            S['vref'] = (time.time(), m.linear.x)


def rec_status_loop(remote_cmd):
    """Poll robot recording status over SSH (read-only: tmux ls, du)."""
    while True:
        try:
            out = subprocess.run(remote_cmd + [
                'd=$(ls -td ~/field_data/*_j100_0751_s3/ 2>/dev/null | head -1); '
                'echo "$d"; pgrep -f "[r]os2 bag record" >/dev/null '
                '&& echo RECORDING || echo STOPPED; du -sh "$d" 2>/dev/null | cut -f1; df -h ~ | tail -1 | awk "{print \\$4}"'],
                capture_output=True, text=True, timeout=15).stdout.split('\n')
            with LOCK:
                S['rec'] = {'session': out[0].rstrip('/').split('/')[-1], 'state': out[1],
                            'bag_size': out[2], 'robot_free': out[3], 'checked': time.strftime('%H:%M:%S')}
        except Exception as e:
            with LOCK:
                S['rec'] = {'state': f'unknown ({e.__class__.__name__})'}
        time.sleep(10)


def snapshot():
    now = time.time()
    with LOCK:
        rates = {k: round(sum(1 for t in v if t > now - 5) / 5.0, 1) for k, v in S['counts'].items()}
        od = list(S['odom'])
        o0 = S['odom0']
        dist = S['path_m']
        gps = S['gps'][-1] if S['gps'] else None
        return {
            'uptime_s': round(now - T0), 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)),
            'rates': rates, 'battery': S['battery'], 'rec': S['rec'],
            'gps': {'lat': gps[1], 'lon': gps[2], 'status': gps[3]} if gps else None,
            'odom': {'x': od[-1][1] - o0[0], 'y': od[-1][2] - o0[1], 'v': od[-1][3],
                     'path_m': dist, 'disp_m': math.hypot(od[-1][1] - o0[0], od[-1][2] - o0[1])} if od else None,
            'track': [[round(p[1] - o0[0], 3), round(p[2] - o0[1], 3)] for p in od[::5]] if od else [],
            'vib': [[round(t - now, 2), round(r, 4)] for t, r in list(S['vib'])[::2]],
            'img_age_s': round(now - S['img_t'], 1) if S['img_t'] else None,
            'att': S.get('att'), 'att_max': S.get('att_max'),
            'vref': S['vref'][1] if S.get('vref') and now - S['vref'][0] < 1.0 else 0.0,
        }


PAGE = r"""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Jackal Field Dashboard</title><style>
:root{--bg:#111418;--card:#1b2027;--fg:#e8eaed;--mut:#9aa3ad;--ok:#3fb950;--bad:#f85149;--acc:#58a6ff}
body{margin:0;background:var(--bg);color:var(--fg);font:14px system-ui,sans-serif}
header{padding:12px 16px;border-bottom:1px solid #2b313a;display:flex;gap:16px;flex-wrap:wrap;align-items:center}
h1{font-size:18px;margin:0}.pill{padding:3px 10px;border-radius:12px;background:#2b313a}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px;padding:12px 16px}
.card{background:var(--card);border-radius:8px;padding:12px}.card h2{font-size:13px;color:var(--mut);margin:0 0 8px;text-transform:uppercase;letter-spacing:.05em}
.big{font-size:28px;font-variant-numeric:tabular-nums}.row{display:flex;justify-content:space-between;padding:2px 0}
.mut{color:var(--mut)}canvas,img{width:100%;background:#0b0d10;border-radius:6px}.ok{color:var(--ok)}.bad{color:var(--bad)}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{border-bottom:1px solid #2b313a;padding:5px;text-align:left;vertical-align:top}
</style></head><body>
<header><h1>Jackal J100 · Outdoor session 3 · gravel / grass / asphalt · drone</h1><span class=pill id=utc></span><span class=pill id=rec></span>
<span class=pill>read-only · no motion commands</span></header>
<div class=grid>
<div class=card><h2>Recording (on robot)</h2><div id=recd></div></div>
<div class=card><h2>Distance driven since dashboard start (odometry)</h2><div class=big><span id=dist>–</span> m</div>
<div class=row><span class=mut>straight-line from start</span><span id=disp></span></div><div class=row><span class=mut>speed</span><span id=spd></span></div><div class=row><span class=mut>x, y from start</span><span id=xy></span></div>
<div class=row><span class=mut>target</span><span>20–50 m taped strip</span></div></div>
<div class=card><h2>GNSS</h2><div id=gps></div></div>
<div class=card><h2>Stream rates (Hz, last 5 s)</h2><div id=rates></div></div>
<div class=card><h2>Battery</h2><div id=bat></div></div>
<div class=card><h2>Live outputs (proxies)</h2><div id=outs></div></div>
<div class=card><h2>D435 front camera</h2><img id=cam alt="no image yet"><div class=mut id=camage></div></div>
<div class=card><h2>IMU vibration (label signal): RMS of a<sub>z</sub>, 1 s window</h2><canvas id=vib width=600 height=220></canvas>
<div class=mut>Raw /sensors/imu_0/data_raw at ~50 Hz. Paper label = band power; here a live proxy only.</div></div>
<div class=card><h2>Path (odom, top view)</h2><canvas id=trk width=600 height=300></canvas></div>
<div class=card style="grid-column:1/-1"><h2>Paper inputs → model f → outputs (supervisor list; docs/field/PAPER_INPUTS_OUTPUTS.md)</h2><table>
<tr><th>Item</th><th>Measured as</th><th>Recorded from</th></tr>
<tr><td>IN 1 UAV aerial view</td><td>drone nadir, fixed altitude, cones visible; clean still per strip</td><td>drone files + UTC sync shot</td></tr>
<tr><td>IN 2 reference trajectory</td><td>v_ref = cmd_vel; x_ref = taped lane, cones every 5 m</td><td>joy_teleop/cmd_vel, cmd_vel_unstamped; pass log</td></tr>
<tr><td>IN 3/4 robot + sensors</td><td>Jackal j100_0751; IMU 50 Hz, VLP-16, D435, GNSS, battery</td><td>robot geometry in notes</td></tr>
<tr><td>OUT time T</td><td>end − start per pass / segment</td><td>stamps + passes_log.csv</td></tr>
<tr><td>OUT energy E</td><td>∫ V·I dt (battery) = idle·T + driving; motor V·(I_L+I_R)</td><td>mcu/status/power, bms/state (1 Hz), motors/feedback (50 Hz)</td></tr>
<tr><td>OUT vibration Mz, bumpiness Mω</td><td>az band power 1–20 Hz; roll/pitch-rate norm</td><td>imu_0/data_raw</td></tr>
<tr><td>OUT speed loss dV</td><td>v_ref − TRUE ground speed (wheels can't see slip)</td><td>cmd_vel + drone cone track + gps_0/fix</td></tr>
<tr><td>OUT discovered area A</td><td>ground cells first seen by LiDAR within R</td><td>lidar3d_0/velodyne_packets</td></tr>
<tr><td>OUT risk d_min, tip-over</td><td>closest LiDAR return; max roll/pitch vs static tip angle, peak gyro</td><td>velodyne_packets; imu_0/data</td></tr>
</table></div>
</div>
<script>
const $=id=>document.getElementById(id);
function line(cv,pts,xl,col){const c=cv.getContext('2d'),W=cv.width,H=cv.height;c.clearRect(0,0,W,H);if(!pts.length)return;
 const ys=pts.map(p=>p[1]),mx=Math.max(...ys,1e-3);c.strokeStyle='#2b313a';for(let i=1;i<4;i++){c.beginPath();c.moveTo(0,H*i/4);c.lineTo(W,H*i/4);c.stroke()}
 c.strokeStyle=col;c.lineWidth=2;c.beginPath();pts.forEach((p,i)=>{const x=W*(1+p[0]/xl),y=H-6-(H-12)*p[1]/mx;i?c.lineTo(x,y):c.moveTo(x,y)});c.stroke();
 c.fillStyle='#9aa3ad';c.font='12px system-ui';c.fillText('max '+mx.toFixed(3)+' m/s²',6,14);c.fillText('-'+xl+' s',6,H-4);c.fillText('now',W-28,H-4)}
function track(cv,pts){const c=cv.getContext('2d'),W=cv.width,H=cv.height;c.clearRect(0,0,W,H);if(!pts.length)return;
 const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);const r=Math.max(22,...xs.map(Math.abs),...ys.map(Math.abs));const s=Math.min(W,H)/(2.2*r);
 c.strokeStyle='#2b313a';c.beginPath();c.moveTo(W/2,0);c.lineTo(W/2,H);c.moveTo(0,H/2);c.lineTo(W,H/2);c.stroke();
 c.strokeStyle='#58a6ff';c.lineWidth=2;c.beginPath();pts.forEach((p,i)=>{const x=W/2+p[0]*s,y=H/2-p[1]*s;i?c.lineTo(x,y):c.moveTo(x,y)});c.stroke();
 const l=pts[pts.length-1];c.fillStyle='#f0883e';c.beginPath();c.arc(W/2+l[0]*s,H/2-l[1]*s,5,0,7);c.fill();c.fillStyle='#3fb950';c.beginPath();c.arc(W/2,H/2,5,0,7);c.fill();
 c.fillStyle='#9aa3ad';c.font='12px system-ui';c.fillText('green = start, orange = now, grid ±'+r.toFixed(0)+' m',6,14)}
async function tick(){try{const d=await (await fetch('/api')).json();$('utc').textContent=d.utc;
 const r=d.rec||{};$('rec').innerHTML=r.state==='RECORDING'?'<span class=ok>● REC</span>':'<span class=bad>■ '+(r.state||'?')+'</span>';
 $('recd').innerHTML=`<div class=row><span class=mut>session</span><span>${r.session||'–'}</span></div><div class=row><span class=mut>bag size</span><span>${r.bag_size||'–'}</span></div><div class=row><span class=mut>robot disk free</span><span>${r.robot_free||'–'}</span></div><div class=row><span class=mut>checked</span><span>${r.checked||'–'}</span></div>`;
 if(d.odom){$('dist').textContent=d.odom.path_m.toFixed(2);$('disp').textContent=d.odom.disp_m.toFixed(2)+' m';$('spd').textContent=d.odom.v.toFixed(2)+' m/s';$('xy').textContent=d.odom.x.toFixed(2)+', '+d.odom.y.toFixed(2)+' m'}
 $('gps').innerHTML=d.gps?`<div class=row><span class=mut>lat</span><span>${d.gps.lat.toFixed(7)}</span></div><div class=row><span class=mut>lon</span><span>${d.gps.lon.toFixed(7)}</span></div><div class=row><span class=mut>status</span><span>${d.gps.status>=0?'<span class=ok>fix</span>':'<span class=bad>no fix</span>'} (standalone, ±few m)</span></div>`:'waiting';
 const exp={imu:50,odom:50,camera:30,gps:1,battery:1};$('rates').innerHTML=Object.keys(exp).map(k=>{const v=(d.rates[k]||0);return `<div class=row><span>${k}</span><span class=${v>=0.7*exp[k]?'ok':'bad'}>${v} / ~${exp[k]}</span></div>`}).join('');
 $('bat').innerHTML=d.battery?`<div class=big>${d.battery.v.toFixed(2)} V</div><div class=row><span class=mut>current</span><span>${d.battery.a.toFixed(2)} A</span></div>`:'waiting';
 const o=d.att;$('outs').innerHTML=`<div class=row><span class=mut>v_ref (cmd_vel)</span><span>${d.vref.toFixed(2)} m/s</span></div><div class=row><span class=mut>dV = v_ref − v_wheel</span><span>${d.odom?(d.vref-d.odom.v).toFixed(2):'–'} m/s (true dV offline: drone/GNSS)</span></div><div class=row><span class=mut>roll / pitch</span><span>${o?o[0].toFixed(1)+'° / '+o[1].toFixed(1)+'°':'–'}</span></div><div class=row><span class=mut>max |tilt| this run</span><span>${d.att_max!=null?d.att_max.toFixed(1)+'°':'–'}</span></div><div class=row><span class=mut>roll/pitch rate (Mω)</span><span>${o?o[2].toFixed(3)+' rad/s':'–'}</span></div><div class=row><span class=mut>energy E, area A, d_min</span><span>offline from bag (power 1 Hz, LiDAR packets)</span></div>`;
 $('camage').textContent=d.img_age_s==null?'':'frame age '+d.img_age_s+' s (dashboard shows 2 fps)';
 line($('vib'),d.vib,30,'#f0883e');track($('trk'),d.track)}catch(e){$('rec').textContent='dashboard offline'}}
setInterval(tick,1000);tick();setInterval(()=>{$('cam').src='/cam.jpg?'+Date.now()},700);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/api'):
            body, ctype = json.dumps(snapshot()).encode(), 'application/json'
        elif self.path.startswith('/cam.jpg'):
            with LOCK:
                body = S['jpeg'] or b''
            ctype = 'image/jpeg'
        else:
            body, ctype = PAGE.encode(), 'text/html; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ns', default='/j100_0751')
    ap.add_argument('--port', type=int, default=8080)
    ap.add_argument('--bind', default='0.0.0.0')
    ap.add_argument('--remote', default='', help='command prefix for robot status, e.g. path to an ssh wrapper')
    a = ap.parse_args()
    rclpy.init()
    node = Listener(a.ns)
    threading.Thread(target=rclpy.spin, args=(node,), daemon=True).start()
    if a.remote:
        threading.Thread(target=rec_status_loop, args=([a.remote],), daemon=True).start()
    print(f'dashboard on http://localhost:{a.port}', flush=True)
    ThreadingHTTPServer((a.bind, a.port), Handler).serve_forever()


if __name__ == '__main__':
    main()
