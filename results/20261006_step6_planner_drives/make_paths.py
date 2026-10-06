#!/usr/bin/env python3
"""Step 6 drive paths: four ResNet18 candidates of the existing sweep -> waypoint file for tt_capture_run (waypoints_ned).
Source: results/20261006_multiobjective_planner/sweep_raycast/sweep.json (computed before this test; not re-planned)."""
import json
from pathlib import Path
SRC = Path('results/20261006_multiobjective_planner/sweep_raycast/sweep.json')
TAGS = {'w0': 'fast', 'w10': 'balanced', 'w22': 'vibration_safe', 'w20': 'vibration_close'}
d = json.loads(SRC.read_text())
out = {'source': str(SRC), 'meta': d['meta'], 'paths': {}}
for c in d['candidates']:
    if c['model'] == 'resnet18' and c['tag'] in TAGS:
        name = TAGS[c['tag']]
        out['paths'][name] = {'tag': c['tag'], 'waypoints_en': c['waypoints_en'],
                              'waypoints_ned': [[n, e] for e, n in c['waypoints_en']],
                              'predicted': {k: c[k] for k in ('length_m', 'mz_integral', 'mz_mean', 'd_min_m', 'tilt_max_deg', 'area_m2')}}
Path('results/20261006_step6_planner_drives/drive_paths.json').write_text(json.dumps(out, indent=1))
for k, v in out['paths'].items():
    print(k, v['tag'], {a: round(b, 2) for a, b in v['predicted'].items()}, 'start', v['waypoints_en'][0], 'end', v['waypoints_en'][-1])
