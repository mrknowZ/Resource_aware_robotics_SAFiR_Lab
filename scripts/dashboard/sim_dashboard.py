#!/usr/bin/env python3
"""SIMULATION ONLY. Live web dashboard of the running HERCULES simulator: http://localhost:8765

Read-only: only getImuData, getCarState and simGetVehiclePose RPCs (never a control call), plus this computer's CPU,
RAM and GPU (/proc, /sys, nvidia-smi). Polls at --hz (default 10) in a background thread and keeps the last
--window-s seconds; the page (sim_dashboard.html, same folder) fetches /data once per second and draws the charts.

Shown: Husky IMU (linear acceleration, angular velocity), speed, gear/RPM, roll/pitch, position; drone height above
the Husky (spawn offset from ~/Documents/AirSim/settings.json, as scripts/drone_follow.py); CPU, RAM, GPU load,
GPU memory and temperatures. "Vertical vibration" = std of vertical acceleration over the last 1 s: a live indicator,
NOT the Mz label (that is computed per 2.5 m from the logged IMU).

Run (herculesvenv python): rae dashboard   or   python scripts/dashboard/sim_dashboard.py [--port 8765]
Stop with Ctrl-C. Nothing is written to disk.
"""
import argparse
import collections
import json
import math
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
HERE = Path(__file__).resolve().parent


def quat_rpy(q):
    w, x, y, z = q.w_val, q.x_val, q.y_val, q.z_val
    roll = math.degrees(math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x)))))
    yaw = math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
    return roll, pitch, yaw


class Host:
    """CPU from /proc/stat deltas, RAM from /proc/meminfo, CPU temp from hwmon k10temp, GPU from nvidia-smi."""
    def __init__(self):
        self.prev = self._cpu(); self.gpu = {}; self.t_gpu = 0.0
        self.temp_path = None
        for h in Path("/sys/class/hwmon").glob("hwmon*"):
            try:
                if (h / "name").read_text().strip() in ("k10temp", "coretemp"):
                    self.temp_path = h / "temp1_input"; break
            except OSError:
                pass

    @staticmethod
    def _cpu():
        v = [int(x) for x in open("/proc/stat").readline().split()[1:]]
        return sum(v), v[3] + v[4]

    def read(self):
        tot, idle = self._cpu(); dt, di = tot - self.prev[0], idle - self.prev[1]; self.prev = (tot, idle)
        cpu = 100.0 * (1 - di / dt) if dt > 0 else 0.0
        mem = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if l.split(":")[0] in ("MemTotal", "MemAvailable")}
        ram = 100.0 * (1 - mem["MemAvailable"] / mem["MemTotal"])
        temp = None
        if self.temp_path:
            try: temp = int(self.temp_path.read_text()) / 1000.0
            except OSError: pass
        if time.time() - self.t_gpu > 2.0:                 # nvidia-smi is slow: every 2 s
            self.t_gpu = time.time()
            try:
                o = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
                                    "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=2).stdout
                u, mu, mt, gt, pw = [float(x) for x in o.strip().split("\n")[0].split(",")]
                self.gpu = {"gpu_pct": u, "gpu_mem_pct": 100 * mu / mt, "gpu_temp_c": gt, "gpu_power_w": pw}
            except Exception:
                self.gpu = {}
        return {"cpu_pct": cpu, "ram_pct": ram, "cpu_temp_c": temp, **self.gpu}


class Poller(threading.Thread):
    def __init__(self, hz, window_s, imu, vehicle, drone):
        super().__init__(daemon=True)
        import hercules_cosysairsim as airsim
        self.car = airsim.CarClient(port=41452, timeout_value=2)
        try:
            self.uav = airsim.MultirotorClient(port=41451, timeout_value=2)
        except Exception:
            self.uav = None
        self.hz, self.imu, self.vehicle, self.drone = hz, imu, vehicle, drone
        self.buf = collections.deque(maxlen=int(window_s * hz))
        self.lock = threading.Lock(); self.host = Host(); self.status = "starting"; self.t0 = time.time()
        try:
            veh = json.loads((Path.home() / "Documents/AirSim/settings.json").read_text()).get("Vehicles", {})
            self.dz = float(veh.get(vehicle, {}).get("Z", 0.0)) - float(veh.get(drone, {}).get("Z", 0.0))
        except Exception:
            self.dz = 0.0
        self.last_host = {}; self.t_host = 0.0

    def run(self):
        az_hist = collections.deque(maxlen=self.hz)
        while True:
            t = time.time()
            try:
                s = self.car.getImuData(imu_name=self.imu, vehicle_name=self.vehicle)
                cs = self.car.getCarState(self.vehicle)
                p = self.car.simGetVehiclePose(vehicle_name=self.vehicle)
                roll, pitch, yaw = quat_rpy(p.orientation)
                a, g = s.linear_acceleration, s.angular_velocity
                az_hist.append(a.z_val)
                row = {"t": round(t - self.t0, 2), "ax": a.x_val, "ay": a.y_val, "az": a.z_val,
                       "gx": g.x_val, "gy": g.y_val, "gz": g.z_val, "speed": cs.speed, "gear": cs.gear, "rpm": cs.rpm,
                       "roll": roll, "pitch": pitch, "yaw": yaw, "n": p.position.x_val, "e": p.position.y_val,
                       "z": p.position.z_val, "vib": (sum((x - sum(az_hist) / len(az_hist)) ** 2 for x in az_hist) / len(az_hist)) ** 0.5}
                if self.uav is not None:
                    try:
                        d = self.uav.simGetVehiclePose(vehicle_name=self.drone).position
                        row["drone_agl"] = p.position.z_val + self.dz - d.z_val
                    except Exception:
                        pass
                if t - self.t_host > 1.0:
                    self.last_host = self.host.read(); self.t_host = t
                row.update(self.last_host)
                with self.lock:
                    self.buf.append(row); self.status = "live"
            except Exception as exc:
                with self.lock:
                    self.status = f"no simulator answer: {type(exc).__name__}"
                time.sleep(1.0)
            time.sleep(max(0.0, 1.0 / self.hz - (time.time() - t)))

    def snapshot(self, since):
        with self.lock:
            rows = [r for r in self.buf if r["t"] > since]
            return {"status": self.status, "hz": self.hz, "rows": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--hz", type=int, default=10)
    ap.add_argument("--window-s", type=float, default=60.0)
    ap.add_argument("--imu", default="imu"); ap.add_argument("--vehicle", default="Husky1"); ap.add_argument("--drone", default="Drone1")
    a = ap.parse_args()
    poller = Poller(a.hz, a.window_s, a.imu, a.vehicle, a.drone); poller.start()
    page = (HERE / "sim_dashboard.html").read_bytes()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.path.startswith("/data"):
                since = float(self.path.split("since=")[1]) if "since=" in self.path else -1.0
                body, ctype = json.dumps(poller.snapshot(since)).encode(), "application/json"
            elif self.path in ("/", "/index.html"):
                body, ctype = page, "text/html; charset=utf-8"
            else:
                self.send_response(404); self.end_headers(); return
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"SIMULATION dashboard (read-only): http://localhost:{a.port}   Ctrl-C to stop", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
