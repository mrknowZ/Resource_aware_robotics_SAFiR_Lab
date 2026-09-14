#!/usr/bin/env python3
"""Passive live Jackal dashboard: ROS subscriptions plus a local HTTP page."""
import json
import math
import threading
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from sensor_msgs.msg import BatteryState, Imu, NavSatFix


PORT = 8765
MAX_POINTS = 300
DATA = {'imu': deque(maxlen=MAX_POINTS), 'battery': deque(maxlen=MAX_POINTS), 'gps': deque(maxlen=MAX_POINTS)}
LOCK = threading.Lock()


def json_safe(value):
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_safe(item) for item in value]
    return value


class SensorNode(Node):
    def __init__(self):
        super().__init__('real_jackal_live_dashboard')
        qos = QoSProfile(depth=20, reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.VOLATILE)
        self.create_subscription(Imu, '/j100_0751/sensors/imu_0/data', self.imu, qos)
        self.create_subscription(BatteryState, '/j100_0751/platform/bms/state', self.battery, qos)
        self.create_subscription(NavSatFix, '/j100_0751/sensors/gps_0/fix', self.gps, qos)
    def now(self):
        return self.get_clock().now().nanoseconds / 1e9
    def imu(self, msg):
        with LOCK: DATA['imu'].append({'t': self.now(), 'ax': msg.linear_acceleration.x, 'ay': msg.linear_acceleration.y, 'az': msg.linear_acceleration.z, 'gx': msg.angular_velocity.x, 'gy': msg.angular_velocity.y, 'gz': msg.angular_velocity.z})
    def battery(self, msg):
        with LOCK: DATA['battery'].append({'t': self.now(), 'v': msg.voltage, 'a': msg.current, 'p': msg.percentage * 100.0})
    def gps(self, msg):
        with LOCK: DATA['gps'].append({'t': self.now(), 'lat': msg.latitude, 'lon': msg.longitude, 'alt': msg.altitude, 'status': msg.status.status})


HTML = '''<!doctype html><meta charset="utf-8"><title>Jackal live sensors</title>
<style>
body{margin:0;font:15px Arial,sans-serif;background:#f1f3f4;color:#202124}main{max-width:1200px;margin:auto;padding:22px}h1{margin:0 0 6px;font-size:26px}.sub{color:#5f6368;margin-bottom:18px}.status{padding:10px 14px;background:#d9ead3;border-radius:8px;margin-bottom:16px}.cards{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:16px}.card,.panel{background:white;border-radius:10px;padding:14px;box-shadow:0 1px 4px #0002}.label{color:#5f6368;font-size:13px}.value{font-size:22px;font-weight:bold;margin-top:5px}.unit{font-size:14px;font-weight:normal}.scale{font-size:13px;font-weight:bold;margin-top:8px;padding:4px 7px;border-radius:5px;display:inline-block}.good{background:#d9ead3;color:#137333}.warn{background:#fce8b2;color:#8a4b00}.bad{background:#fce8e6;color:#b31412}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}canvas{width:100%;height:270px}@media(max-width:900px){.cards,.grid{grid-template-columns:1fr 1fr}}@media(max-width:600px){.cards,.grid{grid-template-columns:1fr}}
</style><main><h1>Clearpath Jackal live sensors</h1><div class="sub">/j100_0751 · passive monitoring · refreshes every second</div>
<div id="status" class="status">Connecting…</div><div class="cards">
<div class="card"><div class="label">Battery</div><div id="battery" class="value">—</div></div>
<div class="card"><div class="label">Current</div><div id="current" class="value">—</div></div>
<div class="card"><div class="label">IMU acceleration Z</div><div id="accel" class="value">—</div></div>
<div class="card"><div class="label">Battery scale</div><div id="battclass" class="value">—</div></div>
<div class="card"><div class="label">Motion scale</div><div id="motionclass" class="value">—</div></div>
<div class="card"><div class="label">GPS fix</div><div id="gpsfix" class="value">—</div><div id="gpsclass" class="scale">—</div></div></div>
<div class="grid"><div class="panel"><b>IMU acceleration (m/s²)</b><canvas id="imu" width="560" height="270"></canvas></div>
<div class="panel"><b>IMU angular velocity (rad/s)</b><canvas id="gyro" width="560" height="270"></canvas></div>
<div class="panel"><b>Battery voltage, current, percentage</b><canvas id="batteryplot" width="560" height="270"></canvas></div>
<div class="panel"><b>GPS latitude / longitude</b><canvas id="gpsplot" width="560" height="270"></canvas></div></div></main>
<script>
const colors=['#1967d2','#d93025','#188038','#9334e6','#e8710a','#00838f'];
function draw(id,rows,keys){let c=document.getElementById(id),x=c.getContext('2d'),w=c.width,h=c.height;x.clearRect(0,0,w,h);x.fillStyle='#fff';x.fillRect(0,0,w,h);if(!rows.length)return;let t0=rows[0].t,t1=rows[rows.length-1].t||t0+1,vals=keys.flatMap(k=>rows.map(r=>+r[k]).filter(Number.isFinite)),lo=Math.min(...vals),hi=Math.max(...vals);if(!vals.length)return;if(lo===hi){lo-=1;hi+=1}let X=t=>35+(t-t0)/(t1-t0||1)*(w-50),Y=v=>h-25-(v-lo)/(hi-lo)*(h-50);x.strokeStyle='#aaa';x.strokeRect(35,15,w-50,h-40);keys.forEach((k,i)=>{x.strokeStyle=colors[i];x.beginPath();let started=false;rows.forEach(r=>{let v=+r[k];if(!Number.isFinite(v)){started=false;return}started?(x.lineTo(X(r.t),Y(v))):(x.moveTo(X(r.t),Y(v)),started=true)});x.stroke();x.fillStyle=colors[i];x.fillText(k,45+i*72,h-8)})}
function classifyBattery(p){return p>50?['GOOD','good']:p>20?['CAUTION','warn']:['CRITICAL','bad']}
function classifyMotion(rows){let a=rows.slice(-60).map(r=>Math.abs(Math.hypot(+r.ax,+r.ay,+r.az)-9.81)).filter(Number.isFinite),v=a.length?a.reduce((x,y)=>x+y,0)/a.length:NaN;return !Number.isFinite(v)?['NO DATA','bad']:v<.3?['SMOOTH','good']:v<1?['MODERATE','warn']:['ROUGH','bad']}
async function refresh(){try{let d=await fetch('/data',{cache:'no-store'}).then(r=>r.json()),b=d.battery.at(-1),i=d.imu.at(-1),g=d.gps.at(-1);document.getElementById('battery').innerHTML=b?b.v.toFixed(2)+' <span class="unit">V · '+b.p.toFixed(1)+'%</span>':'—';document.getElementById('current').innerHTML=b?b.a.toFixed(2)+' <span class="unit">A</span>':'—';document.getElementById('accel').innerHTML=i?i.az.toFixed(2)+' <span class="unit">m/s²</span>':'—';if(b){let c=classifyBattery(b.p),e=document.getElementById('battclass');e.textContent=c[0];e.className='value '+c[1]}let m=classifyMotion(d.imu),me=document.getElementById('motionclass');me.textContent=m[0];me.className='value '+m[1];let valid=g&&Number.isFinite(g.lat)&&Number.isFinite(g.lon)&&g.status>=0;document.getElementById('gpsfix').textContent=valid?g.lat.toFixed(6)+'°, '+g.lon.toFixed(6)+'°':'NO FIX';let ge=document.getElementById('gpsclass');ge.textContent=valid?'VALID':'NO FIX';ge.className='scale '+(valid?'good':'bad');document.getElementById('status').textContent='LIVE · '+d.imu.length+' IMU · '+d.battery.length+' battery · '+d.gps.length+' GPS samples';document.getElementById('status').className='status '+(valid?'':'bad');draw('imu',d.imu,['ax','ay','az']);draw('gyro',d.imu,['gx','gy','gz']);draw('batteryplot',d.battery,['v','a','p']);draw('gpsplot',d.gps,['lat','lon'])}catch(e){document.getElementById('status').textContent='Disconnected: '+e;document.getElementById('status').className='status bad'}}setInterval(refresh,1000);refresh();</script>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/data':
            with LOCK: body = json.dumps(json_safe({k: list(v) for k, v in DATA.items()})).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body); return
        body = HTML.encode(); self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(body)
    def log_message(self, *_): pass


def main():
    rclpy.init(); node = SensorNode()
    server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f'Open http://127.0.0.1:{PORT}  (Ctrl-C to stop; subscriber-only)', flush=True)
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    server.shutdown(); node.destroy_node(); rclpy.shutdown()


if __name__ == '__main__': main()
