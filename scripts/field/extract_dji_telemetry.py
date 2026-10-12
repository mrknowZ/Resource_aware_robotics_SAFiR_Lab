#!/usr/bin/env python3
"""Per-frame telemetry of a DJI MP4 (Mini 5 Pro, `djmd` track, dvtm_Mini5Pro.proto) → CSV. REAL data, offline, numpy only.

The MP4 has a video track and a `djmd` metadata track with one protobuf record per video frame. No .proto schema is
published; fields were identified on DJI_20261007172955_0016_D.MP4 (knowledge base data_pipeline.md, 2026-10-08):
  3.1.2        drone clock (µs, monotonic; 20 867 µs per frame at 47.95 fps)
  3.3.4.1.2/3  GPS latitude / longitude (deg, double)
  3.3.4.2      altitude (mm; absolute/baro — subtract the take-off value for height; scale NOT verified)
  3.3.3.1/2/3  aircraft roll / pitch / yaw (0.1 deg, signed varint; meaning inferred from range ±1800)
  3.4.4.1..4   gimbal attitude quaternion w, x, y, z
Gimbal Euler angles (ZYX) are derived from the quaternion; pitch −90 = camera straight down.

Usage: extract_dji_telemetry.py VIDEO.MP4 OUT.csv
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import math
import struct
import sys


class Mp4:
    def __init__(self, path):
        self.f = open(path, 'rb')
        self.f.seek(0, 2)
        self.size = self.f.tell()

    def boxes(self, off, end):
        out = []
        while off < end:
            self.f.seek(off)
            h = self.f.read(16)
            s, t, hl = int.from_bytes(h[:4], 'big'), h[4:8], 8
            if s == 1:
                s, hl = int.from_bytes(h[8:16], 'big'), 16
            if s == 0:
                s = end - off
            out.append((t, off, s, hl))
            off += s
        return out

    def child(self, box, *path):
        for p in path:
            box = next(b for b in self.boxes(box[1] + box[3], box[1] + box[2]) if b[0] == p)
        return box

    def tracks(self):
        moov = next(b for b in self.boxes(0, self.size) if b[0] == b'moov')
        return [b for b in self.boxes(moov[1] + 8, moov[1] + moov[2]) if b[0] == b'trak']

    def samples(self, trak):
        """(offset, size) of every sample; assumes one sample per chunk (true for DJI files, checked)."""
        stbl = self.child(trak, b'mdia', b'minf', b'stbl')
        ch = {b[0]: b for b in self.boxes(stbl[1] + 8, stbl[1] + stbl[2])}
        self.f.seek(ch[b'stsz'][1] + 12)
        ss, n = struct.unpack('>II', self.f.read(8))
        sizes = [ss] * n if ss else list(struct.unpack(f'>{n}I', self.f.read(4 * n)))
        co = ch.get(b'co64') or ch[b'stco']
        self.f.seek(co[1] + 12)
        m = struct.unpack('>I', self.f.read(4))[0]
        offs = struct.unpack(f'>{m}Q', self.f.read(8 * m)) if co[0] == b'co64' else struct.unpack(f'>{m}I', self.f.read(4 * m))
        if m != n:
            raise SystemExit(f'chunks ({m}) != samples ({n}); multi-sample chunks not supported')
        return list(zip(offs, sizes))

    def handler(self, trak):
        h = self.child(trak, b'mdia', b'hdlr')
        self.f.seek(h[1] + 16)
        return self.f.read(4)

    def stsd_format(self, trak):
        s = self.child(trak, b'mdia', b'minf', b'stbl', b'stsd')
        self.f.seek(s[1] + 20)
        return self.f.read(4)


def varint(b, i):
    r = s = 0
    while True:
        c = b[i]
        i += 1
        r |= (c & 127) << s
        s += 7
        if c < 128:
            return r, i


def parse(b, path='', out=None):
    """Generic protobuf walk → {dotted field path: first value}; nested messages are recursed when they parse."""
    out = {} if out is None else out
    i = 0
    while i < len(b):
        key, i = varint(b, i)
        fn, wt = key >> 3, key & 7
        p = f'{path}.{fn}'
        if wt == 0:
            v, i = varint(b, i)
        elif wt == 1:
            v = struct.unpack('<d', b[i:i + 8])[0]; i += 8
        elif wt == 5:
            v = struct.unpack('<f', b[i:i + 4])[0]; i += 4
        elif wt == 2:
            L, i = varint(b, i)
            sub, i = b[i:i + L], i + L
            try:
                parse(sub, p, out)
                continue
            except (IndexError, ValueError, struct.error):
                v = sub
        else:
            raise ValueError('wire type')
        out.setdefault(p, v)
    return out


def s64(v):
    return v - (1 << 64) if v >= 1 << 63 else v


def quat_euler(w, x, y, z):
    roll = math.degrees(math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x)))))
    yaw = math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
    return roll, pitch, yaw


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([sys.argv[2]], overwrite=overwrite)
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    mp4 = Mp4(sys.argv[1])
    traks = mp4.tracks()
    meta = [t for t in traks if mp4.stsd_format(t) == b'djmd']
    if not meta:
        raise SystemExit('no djmd telemetry track')
    rows = []
    for k, (off, size) in enumerate(mp4.samples(meta[0])):
        mp4.f.seek(off)
        d = parse(mp4.f.read(size))
        if '.3.1.2' not in d:
            raise SystemExit(f'frame {k}: no clock field')
        w, x, y, z = (d.get(f'.3.4.4.{i}', float('nan')) for i in (1, 2, 3, 4))
        gr, gp, gy = quat_euler(w, x, y, z)
        rows.append(dict(frame=k, t_drone_s=d['.3.1.2'] / 1e6, lat=d.get('.3.3.4.1.2'), lon=d.get('.3.3.4.1.3'),
                         alt_m=d.get('.3.3.4.2', 0) / 1000.0, ac_roll_deg=s64(d.get('.3.3.3.1', 0)) / 10,
                         ac_pitch_deg=s64(d.get('.3.3.3.2', 0)) / 10, ac_yaw_deg=s64(d.get('.3.3.3.3', 0)) / 10,
                         gimbal_qw=w, gimbal_qx=x, gimbal_qy=y, gimbal_qz=z,
                         gimbal_roll_deg=round(gr, 3), gimbal_pitch_deg=round(gp, 3), gimbal_yaw_deg=round(gy, 3)))
    with open(sys.argv[2], 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'{len(rows)} frames → {sys.argv[2]}')


if __name__ == '__main__':
    main()
