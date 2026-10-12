#!/usr/bin/env python3
"""Data audit, part A: timing of every recorded stream, per recording. REAL Jackal data; read-only.

For each stream with a header stamp (t) and a recording stamp (t_bag):
  n, duration, median period / rate, gaps (> 3 x median period; count, longest), stamps that go backwards or repeat,
  latency = t_bag − t (median, p1, p99) and its drift (slope of a straight-line fit over the recording, ms per hour,
  plus the largest jump between 60 s medians). A drifting latency means the sensor clock is not the robot clock.
Also the overlap of all streams (latest start, earliest end).
Writes results/20261011_data_audit/stream_timing.{json,md}.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import gzip
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/20261011_data_audit'
F = ROOT / 'datasets/field'
REC = {
    's1': (F / '20260926_jackal_outdoor_s1/clean_v1/tables', F / '20260926_jackal_outdoor_s1/clean_v1/media',
           F / '20260926_jackal_outdoor_s1/clean_v1/media/lidar_index.csv'),
    's2': (F / '20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables',
           F / '20261004_jackal_outdoor_s2/media', F / '20261004_jackal_outdoor_s2/lidar/lidar_index.csv'),
    's3r1': (F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables',
             F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/media',
             F / '20261007_jackal_outdoor_s3/lidar_r1/lidar_index.csv'),
    's3r2': (F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables',
             F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/media',
             F / '20261007_jackal_outdoor_s3/lidar_r2/lidar_index.csv'),
}
STREAMS = {'odom': 'platform__odom', 'imu': 'sensors__imu_0__data', 'power': 'platform__mcu__status__power',
           'motors': 'platform__motors__feedback', 'gps': 'sensors__gps_0__fix', 'cmd_vel': 'joy_teleop__cmd_vel'}


def cols(path, names):
    op = gzip.open if str(path).endswith('.gz') else open
    with op(path, 'rt') as f:
        r = csv.reader(f); h = next(r); ix = [h.index(n) if n in h else None for n in names]
        out = [[] for _ in names]
        for row in r:
            for k, i in enumerate(ix):
                out[k].append(float(row[i]) if i is not None and i < len(row) and row[i] != '' else np.nan)
    return [np.array(o) for o in out]


def stats(t, tb):
    keep = np.isfinite(t) if tb is None else np.isfinite(t) & np.isfinite(tb)
    bad = int((~keep).sum()); t = t[keep]; tb = None if tb is None else tb[keep]
    d = np.diff(t); med = float(np.median(d[d > 0])) if (d > 0).any() else float('nan')
    g = d > 3 * med
    s = dict(n=int(len(t)), duration_s=round(float(t[-1] - t[0]), 1), period_ms=round(med * 1e3, 2),
             rate_hz=round(1 / med, 2), gaps=int(g.sum()), longest_gap_s=round(float(d.max()), 3),
             backwards=int((d < 0).sum()), repeats=int((d == 0).sum()), unstamped_rows=bad, start=float(t[0]), end=float(t[-1]))
    if tb is not None:
        lat = tb - t; tt = (t - t[0]) / 3600
        p = np.polyfit(tt, lat, 1) if tt[-1] > 0 else [np.nan, np.nan]
        mins = [np.median(lat[(t >= a) & (t < a + 60)]) for a in np.arange(t[0], t[-1], 60) if ((t >= a) & (t < a + 60)).sum() > 3]
        s.update(latency_ms=dict(median=round(float(np.median(lat)) * 1e3, 1), p1=round(float(np.percentile(lat, 1)) * 1e3, 1),
                                 p99=round(float(np.percentile(lat, 99)) * 1e3, 1), min=round(float(lat.min()) * 1e3, 1)),
                 latency_drift_ms_per_h=round(float(p[0]) * 1e3, 2),
                 latency_minute_medians_range_ms=round(float(np.ptp(mins)) * 1e3, 1) if mins else None)
    return s


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT / 'stream_timing.json', OUT / 'stream_timing.md'], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True); res = {}
    for rec, (tab, med, lid) in REC.items():
        R = {}
        for name, stem in STREAMS.items():
            p = tab / f'{stem}.csv.gz'
            if not p.exists():
                R[name] = 'missing'; continue
            t, tb = cols(p, ['t', 't_bag'])
            R[name] = stats(tb, None) if not np.isfinite(t).any() else stats(t, tb if np.isfinite(tb).any() else None)   # no header: recording stamp only
        t, tb = cols(med / 'd435_color_frames.csv.gz', ['t', 't_bag']); R['d435_color'] = stats(t, tb)
        if lid.exists():
            t, tb, n = cols(lid, ['t', 't_bag', 'n_points']); R['lidar_decoded'] = stats(t, tb)
            R['lidar_decoded']['points_per_scan'] = [int(np.percentile(n, q)) for q in (1, 50, 99)]
        ok = {k: v for k, v in R.items() if isinstance(v, dict) and k not in ('gps', 'cmd_vel')}
        R['_overlap'] = dict(latest_start=max(v['start'] for v in ok.values()), earliest_end=min(v['end'] for v in ok.values()),
                             start_spread_s=round(max(v['start'] for v in ok.values()) - min(v['start'] for v in ok.values()), 1),
                             end_spread_s=round(max(v['end'] for v in ok.values()) - min(v['end'] for v in ok.values()), 1))
        res[rec] = R; print(rec, 'done')
    json.dump(res, open(OUT / 'stream_timing.json', 'w'), indent=1)
    L = ['# Stream timing audit — REAL Jackal recordings (part A)', '', 'Latency = recording stamp − header stamp. '
         'Drift = straight-line slope of latency over the recording. Gaps = intervals > 3× the median period.', '']
    for rec, R in res.items():
        L += [f'## {rec}', '', '| stream | n | rate Hz | gaps (longest s) | back / repeat | latency median [p1, p99] ms | drift ms/h | minute-median range ms |', '|---|---|---|---|---|---|---|---|']
        for k, v in R.items():
            if k.startswith('_') or not isinstance(v, dict):
                if not k.startswith('_'):
                    L.append(f'| {k} | missing | | | | | | |')
                continue
            la = v.get('latency_ms'); L.append(f"| {k} | {v['n']} | {v['rate_hz']} | {v['gaps']} ({v['longest_gap_s']}) | {v['backwards']} / {v['repeats']} | "
                                               + (f"{la['median']} [{la['p1']}, {la['p99']}] | {v['latency_drift_ms_per_h']} | {v['latency_minute_medians_range_ms']} |" if la else '– | – | – |'))
        L += ['', f"Stream overlap: start spread {R['_overlap']['start_spread_s']} s, end spread {R['_overlap']['end_spread_s']} s.", '']
    (OUT / 'stream_timing.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
