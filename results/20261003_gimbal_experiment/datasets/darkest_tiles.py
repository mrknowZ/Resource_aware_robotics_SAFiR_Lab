#!/usr/bin/env python3
"""Montage of the N darkest tiles of a darkscan_*.json (sheet.py output) at 128 px, for visual inspection (read-only).
usage: darkest_tiles.py DATASET DARKSCAN_JSON OUT_JPG [N]"""
import json, sys
from PIL import Image, ImageDraw
R = '/home/holetown/resource_aware_exploration/datasets/'
name, scan, out = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 12
top = json.load(open(scan))['top30'][:n]; t = 128
m = Image.new('RGB', (6 * t, -(-n // 6) * (t + 12)), 'white'); dr = ImageDraw.Draw(m)
for i, x in enumerate(top):
    r, c = divmod(i, 6)
    m.paste(Image.open(R + name + '/dataset/' + x['image']).convert('RGB').resize((t, t)), (c * t, r * (t + 12)))
    dr.text((c * t + 2, r * (t + 12) + t), f"{x['very_dark_lt40']:.2f}", fill='black')
m.save(out)
