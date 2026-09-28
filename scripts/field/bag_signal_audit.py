"""Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, gaps and header-vs-recording offsets; IMU stationary statistics and acc-z power by band; BatteryState fields; NavSatFix fix status. No ROS node, no replay.
Usage: source /opt/ros/humble/setup.bash; python3 scripts/field/bag_signal_audit.py <bag_dir> > out.json
Topic names are hard-coded for /j100_0751 (physical robot)."""
import sys, json, math
import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
B = sys.argv[1]
r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=B, storage_id='sqlite3'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
types = {t.name: t.type for t in r.get_all_topics_and_types()}
data = {k: [] for k in types}
for_t = {}
while r.has_next():
    topic, raw, t_rec = r.read_next()
    try:
        msg = deserialize_message(raw, get_message(types[topic]))
    except Exception as e:
        data[topic].append(('ERR', str(e), t_rec)); continue
    data[topic].append((msg, t_rec))
out = {"types": types}
def stamps(lst):
    h = [m.header.stamp.sec + m.header.stamp.nanosec * 1e-9 for m, _ in lst if hasattr(m, 'header')]
    rec = [t * 1e-9 for _, t in lst]
    return np.array(h), np.array(rec)
for topic, lst in data.items():
    lst = [x for x in lst if x[0] != 'ERR']
    if not lst: continue
    h, rec = stamps(lst)
    info = {"n": len(lst)}
    if h.size > 1:
        dh = np.diff(h)
        info.update(rate_header_hz=round(1 / np.median(dh), 3), header_dt_max_s=round(float(dh.max()), 4),
                    header_span_s=round(float(h[-1] - h[0]), 3), unique_stamps=int(np.unique(h).size),
                    rec_minus_header_s_median=round(float(np.median(rec - h)), 4),
                    rec_minus_header_s_min=round(float(np.min(rec - h)), 4), rec_minus_header_s_max=round(float(np.max(rec - h)), 4))
        info["frame_id"] = lst[0][0].header.frame_id
    if rec.size > 1:
        info["rate_record_hz"] = round(len(rec) / (rec[-1] - rec[0]), 3)
    out[topic] = info
# IMU stats
imu = [m for m, _ in data.get('/j100_0751/sensors/imu_0/data', []) if m != 'ERR']
if imu:
    a = np.array([[m.linear_acceleration.x, m.linear_acceleration.y, m.linear_acceleration.z] for m in imu])
    g = np.array([[m.angular_velocity.x, m.angular_velocity.y, m.angular_velocity.z] for m in imu])
    upd = np.r_[True, np.any(np.diff(np.c_[a, g], axis=0) != 0, axis=1)]
    out["imu_stats"] = {"n": len(imu), "genuine_updates": int(upd.sum()),
        "accel_mean": a.mean(0).round(4).tolist(), "accel_std": a.std(0).round(5).tolist(),
        "gyro_mean": g.mean(0).round(5).tolist(), "gyro_std": g.std(0).round(6).tolist(),
        "orientation_cov0": list(imu[0].orientation_covariance), "angvel_cov0": list(imu[0].angular_velocity_covariance),
        "linacc_cov0": list(imu[0].linear_acceleration_covariance),
        "orientation_q0": [imu[0].orientation.x, imu[0].orientation.y, imu[0].orientation.z, imu[0].orientation.w]}
    # spectrum of accel z (to see filtering)
    h = np.array([m.header.stamp.sec + m.header.stamp.nanosec*1e-9 for m in imu])
    fs = 1/np.median(np.diff(h)); z = a[:, 2] - a[:, 2].mean()
    P = np.abs(np.fft.rfft(z * np.hanning(len(z))))**2; f = np.fft.rfftfreq(len(z), 1/fs)
    bands = [(0, 1), (1, 5), (5, 10), (10, 15), (15, 20), (20, fs/2)]
    tot = P[1:].sum()
    out["imu_accz_power_fraction_by_band_hz"] = {f"{lo}-{hi:.0f}": round(float(P[(f >= lo) & (f < hi)].sum() / tot), 4) for lo, hi in bands}
# BMS / battery
for topic in [t for t in data if 'bms' in t or 'power' in t or 'battery' in t.lower()]:
    lst = [m for m, _ in data[topic] if m != 'ERR']
    if lst:
        m0 = lst[0]
        fields = {k: getattr(m0, k) for k in m0.get_fields_and_field_types()}
        num = {k: v for k, v in fields.items() if isinstance(v, (int, float))}
        series = {k: [getattr(m, k) for m in lst] for k in num}
        out[topic + "_fields"] = {k: {"first": series[k][0], "min": min(series[k]), "max": max(series[k])} for k in series}
        out[topic + "_all_fields"] = list(m0.get_fields_and_field_types().keys())
# GPS
gps = [m for m, _ in data.get('/j100_0751/sensors/gps_0/fix', []) if m != 'ERR']
if gps:
    st = [m.status.status for m in gps]; sv = [m.status.service for m in gps]
    out["gps"] = {"status_values": sorted(set(st)), "service_values": sorted(set(sv)),
                  "cov_type": sorted(set(m.position_covariance_type for m in gps)),
                  "cov_diag_first": [gps[0].position_covariance[i] for i in (0, 4, 8)],
                  "lat_std_m": round(float(np.std([m.latitude for m in gps]) * 111320), 3),
                  "lon_std_m": round(float(np.std([m.longitude for m in gps]) * 111320 * math.cos(math.radians(gps[0].latitude or 0))), 3),
                  "alt_std_m": round(float(np.std([m.altitude for m in gps])), 3), "nan_positions": int(sum(math.isnan(m.latitude) for m in gps))}
print(json.dumps(out, indent=1, default=str))
