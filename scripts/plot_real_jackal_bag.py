#!/usr/bin/env python3
"""Create CSV and dependency-free SVG plots from a real-Jackal rosbag."""
import csv
import math
import sys
from pathlib import Path

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message


TOPICS = {
    '/j100_0751/sensors/imu_0/data': ('imu', 'sensor_msgs/msg/Imu'),
    '/j100_0751/platform/bms/state': ('battery', 'sensor_msgs/msg/BatteryState'),
    '/j100_0751/sensors/gps_0/fix': ('gps', 'sensor_msgs/msg/NavSatFix'),
}


def stamp(msg, fallback_ns):
    header = getattr(msg, 'header', None)
    if header and (header.stamp.sec or header.stamp.nanosec):
        return header.stamp.sec + header.stamp.nanosec / 1e9
    return fallback_ns / 1e9


def finite(value):
    return value is not None and math.isfinite(float(value))


def read_bag(path):
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(path), storage_id='sqlite3'),
                rosbag2_py.ConverterOptions('', ''))
    types = {x.name: x.type for x in reader.get_all_topics_and_types()}
    messages = {'imu': [], 'battery': [], 'gps': []}
    while reader.has_next():
        topic, data, bag_ns = reader.read_next()
        if topic not in TOPICS:
            continue
        key, declared_type = TOPICS[topic]
        msg_type = get_message(types.get(topic, declared_type))
        msg = deserialize_message(data, msg_type)
        t = stamp(msg, bag_ns)
        if key == 'imu':
            messages[key].append((t, msg.linear_acceleration.x,
                                  msg.linear_acceleration.y,
                                  msg.linear_acceleration.z,
                                  msg.angular_velocity.x,
                                  msg.angular_velocity.y,
                                  msg.angular_velocity.z))
        elif key == 'battery':
            messages[key].append((t, msg.voltage, msg.current,
                                  msg.percentage * 100.0))
        else:
            messages[key].append((t, msg.latitude, msg.longitude,
                                  msg.altitude, msg.status.status))
    return messages


def write_csv(out, key, rows, headers):
    path = out / f'{key}.csv'
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['time_s'] + headers)
        writer.writerows(rows)
    return path


def svg_plot(out, title, series, ylabel):
    width, height = 1100, 430
    left, top, right, bottom = 75, 45, 25, 55
    plot_w, plot_h = width - left - right, height - top - bottom
    points = [(float(x), float(y)) for values in series.values() for x, y in values
              if finite(x) and finite(y)]
    if not points:
        (out / f'{title.lower().replace(" ", "_")}.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="430">'
            '<rect width="100%" height="100%" fill="white"/>'
            f'<text x="75" y="80" font-size="18">{title}</text>'
            '<text x="75" y="130" font-size="16" fill="#b00020">'
            'No finite samples available in this recording</text></svg>')
        return
    xmin, xmax = min(x for x, _ in points), max(x for x, _ in points)
    ymin, ymax = min(y for _, y in points), max(y for _, y in points)
    if xmax == xmin: xmax += 1.0
    if ymax == ymin: ymax += 1.0
    pad = (ymax - ymin) * 0.08
    ymin, ymax = ymin - pad, ymax + pad
    colors = ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#17becf']
    def xy(x, y):
        return (left + (x - xmin) / (xmax - xmin) * plot_w,
                top + (ymax - y) / (ymax - ymin) * plot_h)
    chunks = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
              '<rect width="100%" height="100%" fill="white"/>',
              f'<text x="{left}" y="25" font-size="18">{title}</text>',
              f'<text x="15" y="{top + plot_h / 2}" transform="rotate(-90 15 {top + plot_h / 2})" font-size="13">{ylabel}</text>',
              f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="black"/>',
              f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="black"/>']
    for idx, (name, values) in enumerate(series.items()):
        valid = [(x, y) for x, y in values if finite(x) and finite(y)]
        if len(valid) < 2: continue
        path = ' '.join(f'{xy(x, y)[0]:.1f},{xy(x, y)[1]:.1f}' for x, y in valid)
        color = colors[idx % len(colors)]
        chunks.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="1.5"/>')
        chunks.append(f'<text x="{left + 10 + idx * 125}" y="{height - 15}" fill="{color}" font-size="13">{name}</text>')
    chunks.append('</svg>')
    (out / f'{title.lower().replace(" ", "_")}.svg').write_text('\n'.join(chunks))


def main():
    if len(sys.argv) != 3:
        print(f'usage: {sys.argv[0]} BAG_DIRECTORY OUTPUT_DIRECTORY', file=sys.stderr)
        return 2
    bag, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=False)
    data = read_bag(bag)
    t0 = min(row[0] for rows in data.values() for row in rows)
    rel = {key: [(row[0] - t0, *row[1:]) for row in rows] for key, rows in data.items()}
    write_csv(out, 'imu', rel['imu'], ['accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z'])
    write_csv(out, 'battery', rel['battery'], ['voltage_v', 'current_a', 'percentage'])
    write_csv(out, 'gps', rel['gps'], ['latitude', 'longitude', 'altitude_m', 'status'])
    svg_plot(out, 'IMU acceleration', {k: [(r[0], r[i]) for r in rel['imu']] for k, i in [('accel_x', 1), ('accel_y', 2), ('accel_z', 3)]}, 'm/s²')
    svg_plot(out, 'IMU angular velocity', {k: [(r[0], r[i]) for r in rel['imu']] for k, i in [('gyro_x', 4), ('gyro_y', 5), ('gyro_z', 6)]}, 'rad/s')
    svg_plot(out, 'Battery voltage and current', {'voltage (V)': [(r[0], r[1]) for r in rel['battery']], 'current (A)': [(r[0], r[2]) for r in rel['battery']]}, 'value')
    svg_plot(out, 'Battery percentage', {'percentage (%)': [(r[0], r[3]) for r in rel['battery']]}, '%')
    svg_plot(out, 'GPS latitude', {'latitude': [(r[0], r[1]) for r in rel['gps']]}, 'degrees')
    svg_plot(out, 'GPS longitude', {'longitude': [(r[0], r[2]) for r in rel['gps']]}, 'degrees')
    print(f'Wrote {sum(len(x) for x in data.values())} samples to {out}')


if __name__ == '__main__':
    raise SystemExit(main())
