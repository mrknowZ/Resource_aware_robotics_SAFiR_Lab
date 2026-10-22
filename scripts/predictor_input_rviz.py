#!/usr/bin/env python3
"""Show the predictor's UAV input (survey image + height map) in RViz. Offline and read-only (2026-10-20, SIMULATION data).

No simulator and no vehicle: it only reads files and publishes visualisation topics.
RViz (frame `lake_map`, x = north, y = west; `rae predictor rviz`):
  /pred/terrain   survey-depth DEM (results/20261015_explorer/world.npz, every 2nd 0.25 m cell) as a 3-D point cloud,
                  coloured by the 80 m survey photo (field rgb); the second RViz display colours the same cloud by height
  /pred/lanes     the 8 driven lanes L1-L8 with labels
  /pred/segment   the current 2.5 m segment: its 4 m x 4 m input footprint (white outline), travel arrow, the 16 x 16
                  height-map patch as raised cells coloured by relative height, and text with the inputs and the
                  5 measured outputs of D-018 (time, energy + SoC, new area, traversability, risk)
  /pred/terrain_photo  the height map estimated from the survey PHOTO ALONE (Depth Anything V2, oracle scale A;
                  results/20261020_photo_heightmap/photo_dem.npz), same colours; compare it with /pred/terrain
  /pred/inputs    image: UAV image patch | height map from the photo alone | true height map (what the model
                  receives), with the numbers
  TF lake_map -> pred_segment follows the current segment (the RViz camera targets it).
Inputs: results/20261020_predictor_dem/dem_features.npz (+ .csv), results/20261015_predictor/patches/*.png,
results/20261014_sim_readings/lake/{readings_segments.csv,lanes.json}, experiments/20261014_lake_survey/{C,E,W}.
The survey photo is brightened for display only (--gain); --zscale exaggerates heights for display only.

Usage (ROS 2 sourced; `rae predictor` does this):
  python3 scripts/predictor_input_rviz.py                         # cycle one segment per lane (drives *_v070_r101)
  python3 scripts/predictor_input_rviz.py --drives ls_L1 --period 1.5
  python3 scripts/predictor_input_rviz.py --seg ls_L2_v070_r101_k04 --zscale 3
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.qos import DurabilityPolicy, QoSProfile
from geometry_msgs.msg import Point, TransformStamped
from sensor_msgs.msg import Image as RosImage, PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import ColorRGBA, Header
from tf2_ros import TransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray

REPO = Path(__file__).resolve().parent.parent
WORLD = REPO / "results/20261015_explorer/world.npz"
DEM = REPO / "results/20261020_predictor_dem"
PATCHES = REPO / "results/20261015_predictor/patches"
LAKE = REPO / "results/20261014_sim_readings/lake"
SURV = REPO / "experiments/20261014_lake_survey"
PHOTO = REPO / "results/20261020_photo_heightmap"
FRAME = "lake_map"
PATCH_M, N = 4.0, 16
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
# height colours (relative m): blue low -> green -> yellow -> brown -> white high
STOPS = [(-0.6, (0.10, 0.30, 0.90)), (-0.2, (0.15, 0.75, 0.35)), (0.0, (0.95, 0.90, 0.45)),
         (0.3, (0.60, 0.40, 0.25)), (0.6, (1.0, 1.0, 1.0))]


def height_rgb(z):
    z = np.clip(np.asarray(z, float), STOPS[0][0], STOPS[-1][0])
    xs = [s[0] for s in STOPS]
    return np.stack([np.interp(z, xs, [s[1][k] for s in STOPS]) for k in range(3)], -1)


def survey_rgb(north, east, gain):
    """Colour of every (north, east) cell from the survey photo whose centre is nearest (as build_inputs.py)."""
    NN, EE = np.meshgrid(north, east, indexing="ij")
    rgb = np.full(NN.shape + (3,), np.nan); best = np.full(NN.shape, np.inf)
    for p in "CEW":
        m = json.loads((SURV / p / "top_meta.json").read_text())
        img = np.asarray(Image.open(SURV / p / "top_scene.png").convert("RGB"), float) / 255.0
        w = m["scene_wh"][0]
        mpp = 2 * m["alt_above_husky"] * math.tan(math.radians(m.get("fov_deg", 60)) / 2) / w
        c = w / 2 + (EE - m["drone_global"][1]) / mpp
        r = w / 2 - (NN - m["drone_global"][0]) / mpp
        inside = (c >= 0) & (c < w) & (r >= 0) & (r < w)
        d = np.hypot(c - w / 2, r - w / 2)
        take = inside & (d < best)
        rgb[take] = img[r[take].astype(int), c[take].astype(int)]
        best[take] = d[take]
    return np.clip(rgb * gain, 0, 1)


def load_segments():
    lanes = {l["lane"]: l for l in json.loads((LAKE / "lanes.json").read_text())["lanes"]}
    meas = {f"{s['drive']}_k{int(s['k']):02d}": s for s in csv.DictReader((LAKE / "readings_segments.csv").open())}
    f = np.load(DEM / "dem_features.npz")
    fp = PHOTO / "dem_features_A/dem_features.npz"
    ph = dict(zip(np.load(fp)["seg_id"], zip(np.load(fp)["dem4"], np.load(fp)["patches"]))) if fp.exists() else {}
    segs = []
    for i, sid in enumerate(f["seg_id"]):
        s = meas[str(sid)]
        l = lanes[s["lane"]]
        segs.append({"sid": str(sid), "lane": s["lane"], "phase": s["phase"], "n": float(s["in_n_mid"]),
                     "e": float(s["in_e_mid"]), "v": float(s["in_v_ref"]),
                     "yaw": math.atan2(l["end"][1] - l["start"][1], l["end"][0] - l["start"][0]),
                     "dem4": f["dem4"][i], "patch": f["patches"][i], "meas": s,
                     "photo": ph.get(sid)})
    return segs, lanes


class Viewer:
    def __init__(self, a):
        self.a = a
        self.w = dict(np.load(WORLD))
        self.res = float(self.w["north"][1] - self.w["north"][0])
        self.segs, self.lanes = load_segments()
        sel = [s for s in self.segs if s["phase"] == "cruise"]
        if a.seg:
            sel = [s for s in self.segs if s["sid"] == a.seg]
            if not sel:
                sys.exit(f"segment {a.seg} not found in {DEM / 'dem_features.npz'}")
        else:
            sel = [s for s in sel if any(d in s["sid"] for d in a.drives)]
            if a.one_per_lane:
                by = {}
                for s in sel:
                    by.setdefault(s["lane"], []).append(s)
                sel = [v[len(v) // 2] for _, v in sorted(by.items())]
        if not sel:
            sys.exit("no segments match the selection")
        self.sel, self.k = sel, 0
        rclpy.init()
        self.node = rclpy.create_node("predictor_input_viz")
        q = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.p_ter = self.node.create_publisher(PointCloud2, "/pred/terrain", q)
        self.p_ter_photo = self.node.create_publisher(PointCloud2, "/pred/terrain_photo", q)
        self.p_lanes = self.node.create_publisher(MarkerArray, "/pred/lanes", q)
        self.p_seg = self.node.create_publisher(MarkerArray, "/pred/segment", q)
        self.p_img = self.node.create_publisher(RosImage, "/pred/inputs", q)
        self.tf = TransformBroadcaster(self.node)
        print(f"{len(sel)} segment(s) selected; terrain cloud building ...")
        self.publish_terrain(self.w["elev"], self.p_ter, "true (depth image)")
        if (PHOTO / "photo_dem.npz").exists():
            self.publish_terrain(np.load(PHOTO / "photo_dem.npz")["elev_A"], self.p_ter_photo, "from the photo alone")
        self.publish_lanes()
        self.show(self.sel[0])
        if len(sel) > 1:
            self.node.create_timer(a.period, self.next)
        self.node.create_timer(0.2, self.send_tf)

    def z(self, n, e):
        i = int(round((n - self.w["north"][0]) / self.res)); j = int(round((e - self.w["east"][0]) / self.res))
        i = min(max(i, 0), self.w["elev"].shape[0] - 1); j = min(max(j, 0), self.w["elev"].shape[1] - 1)
        v = self.w["elev"][i, j]
        return float(v) * self.a.zscale if np.isfinite(v) else 0.0

    def P(self, n, e, z):
        return Point(x=float(n), y=float(-e), z=float(z))                     # NED north/east -> NWU x/y

    def hdr(self):
        return Header(frame_id=FRAME, stamp=self.node.get_clock().now().to_msg())

    def publish_terrain(self, elev, pub, label):
        st = self.a.step
        north, east = self.w["north"][::st], self.w["east"][::st]
        elev = elev[::st, ::st]
        rgb = survey_rgb(north, east, self.a.gain)
        NN, EE = np.meshgrid(north, east, indexing="ij")
        ok = np.isfinite(elev) & np.isfinite(rgb).all(-1)
        c = (rgb[ok] * 255).astype(np.uint32)
        packed = ((c[:, 0] << 16) | (c[:, 1] << 8) | c[:, 2]).view(np.float32)
        pts = np.zeros(ok.sum(), dtype=[("x", "f4"), ("y", "f4"), ("z", "f4"), ("rgb", "f4")])
        pts["x"], pts["y"], pts["z"], pts["rgb"] = NN[ok], -EE[ok], elev[ok] * self.a.zscale, packed
        fields = [PointField(name=n, offset=4 * k, datatype=PointField.FLOAT32, count=1)
                  for k, n in enumerate(("x", "y", "z", "rgb"))]
        pub.publish(point_cloud2.create_cloud(self.hdr(), fields, pts.tolist()))
        print(f"terrain {label}: {ok.sum()} points ({st * self.res:.2f} m), height x{self.a.zscale:g}")

    def marker(self, ns, mid, typ, scale, rgba):
        m = Marker(); m.header = self.hdr(); m.ns, m.id, m.type, m.action = ns, mid, typ, Marker.ADD
        m.pose.orientation.w = 1.0
        m.scale.x, m.scale.y, m.scale.z = (float(v) for v in scale)
        m.color = ColorRGBA(r=float(rgba[0]), g=float(rgba[1]), b=float(rgba[2]), a=float(rgba[3]))
        return m

    def publish_lanes(self):
        arr = MarkerArray()
        for k, (name, l) in enumerate(sorted(self.lanes.items())):
            m = self.marker("lanes", k, Marker.LINE_STRIP, (0.25, 0, 0), (0.2, 0.9, 1.0, 0.9))
            for t in np.linspace(0, 1, 30):
                n = l["start"][0] + t * (l["end"][0] - l["start"][0]); e = l["start"][1] + t * (l["end"][1] - l["start"][1])
                m.points.append(self.P(n, e, self.z(n, e) + 0.3))
            arr.markers.append(m)
            t = self.marker("lane_labels", k, Marker.TEXT_VIEW_FACING, (0, 0, 2.0), (0.2, 0.9, 1.0, 1.0))
            n, e = l["start"]
            t.pose.position = self.P(n, e, self.z(n, e) + 2.5); t.text = name
            arr.markers.append(t)
        self.p_lanes.publish(arr)

    def corner(self, s, f, r):
        dn, de = math.cos(s["yaw"]), math.sin(s["yaw"])
        return s["n"] + f * dn - r * de, s["e"] + f * de + r * dn

    def show(self, s):
        self.cur = s
        arr = MarkerArray()
        d = Marker(); d.header = self.hdr(); d.action = Marker.DELETEALL; arr.markers.append(d)
        h = PATCH_M / 2
        o = self.marker("footprint", 0, Marker.LINE_STRIP, (0.08, 0, 0), (1, 1, 1, 1))
        for f, r in [(h, -h), (h, h), (-h, h), (-h, -h), (h, -h)]:
            n, e = self.corner(s, f, r); o.points.append(self.P(n, e, self.z(n, e) + 0.2))
        arr.markers.append(o)
        ar = self.marker("travel", 0, Marker.ARROW, (0.15, 0.35, 0.5), (1, 0.85, 0.2, 1))
        for f in (-1.5, 1.8):
            n, e = self.corner(s, f, 0); ar.points.append(self.P(n, e, self.z(n, e) + 0.6))
        arr.markers.append(ar)
        cell = PATCH_M / N
        c = self.marker("height_patch", 0, Marker.CUBE_LIST, (cell * 0.95, cell * 0.95, 0.05), (1, 1, 1, 1))
        lift = self.z(s["n"], s["e"]) + self.a.lift
        cols = height_rgb(s["patch"])
        sv = (np.arange(N) + 0.5) * cell - h
        for i in range(N):                                  # row 0 = front (travel direction)
            for j in range(N):
                n, e = self.corner(s, sv[::-1][i], sv[j])
                c.points.append(self.P(n, e, lift + float(s["patch"][i, j]) * self.a.zscale))
                c.colors.append(ColorRGBA(r=float(cols[i, j, 0]), g=float(cols[i, j, 1]), b=float(cols[i, j, 2]), a=1.0))
        arr.markers.append(c)
        g, x, rough, relief = (float(v) for v in s["dem4"])
        mm = s["meas"]
        soc = mm.get("soc_drop") or ""
        soc_txt = f", SoC −{float(soc) * 100:.2f} %" if soc not in ("", None) else ""
        txt = (f"{s['sid']}  inputs: UAV view (height map grade {g:+.1f}°, cross {x:.1f}°), x = lane {s['lane']}, "
               f"x-dot = v_ref {s['v']:.2f} m/s\n"
               f"measured outputs: 1 time {float(mm['out_T_s']):.2f} s | 2 energy {float(mm['E_model_J']):.0f} J (modelled)"
               f"{soc_txt} | 3 new area {float(mm['out_area_new_m2']):.0f} m²\n"
               f"4 traversability: IMU vibration Mz {float(mm['out_Mz']):.4f}, Δv {float(mm['out_dv']):+.3f} m/s | "
               f"5 risk: d_min {float(mm['out_d_min_m']):.1f} m, tip-over gyro Mω {float(mm['out_Momega']):.4f}, "
               f"tilt {float(mm['out_tilt_max_deg']):.1f}°")
        t = self.marker("info", 0, Marker.TEXT_VIEW_FACING, (0, 0, 0.45), (1, 1, 1, 1))
        t.pose.position = self.P(s["n"], s["e"], lift + 2.2); t.text = txt
        arr.markers.append(t)
        self.p_seg.publish(arr)
        self.publish_image(s, txt)
        print(txt.replace("\n", " | "))

    def publish_image(self, s, txt):
        px = 224
        img = Image.open(PATCHES / f"{s['sid']}.png").convert("RGB").resize((px, px))
        hm = Image.fromarray((height_rgb(s["patch"]) * 255).astype(np.uint8)).resize((px, px), Image.NEAREST)
        canvas = Image.new("RGB", (3 * px + 40, px + 190), (32, 34, 38))
        canvas.paste(img, (10, 28)); canvas.paste(hm, (2 * px + 30, 28))
        if s["photo"] is not None and np.isfinite(s["photo"][1]).all():
            pp = Image.fromarray((height_rgb(s["photo"][1]) * 255).astype(np.uint8)).resize((px, px), Image.NEAREST)
            canvas.paste(pp, (px + 20, 28))
        d = ImageDraw.Draw(canvas)
        try:
            fnt = ImageFont.truetype(FONT, 13)
        except OSError:
            fnt = ImageFont.load_default()
        d.text((10, 6), "1 UAV photo (4 m, travel up)", font=fnt, fill=(235, 235, 235))
        d.text((px + 20, 6), "2 height from the PHOTO alone", font=fnt, fill=(235, 235, 235))
        d.text((2 * px + 30, 6), "3 TRUE height (depth image)", font=fnt, fill=(235, 235, 235))
        if s["photo"] is not None:
            d.text((px + 20, px + 30), f"photo grade {float(s['photo'][0][0]):+.1f}°", font=fnt, fill=(150, 200, 255))
        d.multiline_text((10, px + 50), txt.replace(" | ", "\n").replace(", x = lane", "\nx = lane"), font=fnt,
                         fill=(235, 220, 60), spacing=3)
        a = np.asarray(canvas)
        m = RosImage(); m.header = self.hdr()
        m.height, m.width = a.shape[0], a.shape[1]; m.encoding = "rgb8"; m.step = a.shape[1] * 3
        m.data = a.tobytes()
        self.p_img.publish(m)

    def send_tf(self):
        s = self.cur
        t = TransformStamped(); t.header = self.hdr(); t.child_frame_id = "pred_segment"
        t.transform.translation.x, t.transform.translation.y = s["n"], -s["e"]
        t.transform.translation.z = self.z(s["n"], s["e"])
        yaw = -s["yaw"]                                     # NED yaw -> NWU
        t.transform.rotation.z, t.transform.rotation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        self.tf.sendTransform(t)

    def next(self):
        self.k = (self.k + 1) % len(self.sel)
        self.show(self.sel[self.k])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seg", help="show only this segment id, e.g. ls_L2_v070_r101_k04")
    ap.add_argument("--drives", nargs="+", default=["_v070_r101"], help="substrings of drive names to cycle through")
    ap.add_argument("--all", dest="one_per_lane", action="store_false", help="every matching segment, not one per lane")
    ap.add_argument("--period", type=float, default=3.0, help="seconds per segment")
    ap.add_argument("--zscale", type=float, default=1.0, help="height exaggeration (display only)")
    ap.add_argument("--gain", type=float, default=1.8, help="survey photo brightness (display only)")
    ap.add_argument("--step", type=int, default=2, help="terrain cloud decimation (cells of 0.25 m)")
    ap.add_argument("--lift", type=float, default=1.0, help="height of the raised height-map patch above ground (m)")
    v = Viewer(ap.parse_args())
    try:
        rclpy.spin(v.node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        v.node.destroy_node(); rclpy.try_shutdown()


if __name__ == "__main__":
    main()
