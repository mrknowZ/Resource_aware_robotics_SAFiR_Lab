#!/usr/bin/env python3
"""Fresh offline Graphify AST build, with source-hash freshness verification."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from graphify.ai import Summarizer
from graphify.detect import detect
from graphify.watch import _rebuild_code

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'graphify-out'


def source_hashes():
    paths = {Path(f) for f in detect(ROOT)['files']['code']}
    paths.update(ROOT / p for p in ('AGENTS.md', '.graphifyignore'))
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if source files changed since the build')
    args = parser.parse_args()
    before = source_hashes()
    manifest = OUT / 'source_hashes.json'
    if args.check:
        previous = json.loads(manifest.read_text()) if manifest.exists() else {}
        changed = sorted(k for k in before.keys() | previous.keys()
                         if before.get(k) != previous.get(k))
        if changed or not (OUT / 'graph.json').exists():
            print('STALE: rebuild Graphify; changed sources:', ', '.join(changed[:20]))
            return 1
        print(f'CURRENT: {len(before)} source hashes match')
        return 0

    # Preserve the prior output outside the repository, avoiding Graphify's
    # default merge of potentially stale semantic nodes and inferred edges.
    backup = Path(tempfile.mkdtemp(prefix='graphify-previous-')) / 'graphify-out'
    if OUT.exists():
        shutil.move(str(OUT), str(backup))
        print(f'Previous graph preserved at {backup}', flush=True)
    Summarizer.is_available = lambda self: False
    success = _rebuild_code(ROOT, granularity='low', entry_points=['main', 'generate_launch_description'])
    if not success or not (OUT / 'graph.json').exists():
        print(f'Build failed. Previous graph remains at {backup}; no freshness stamp written.')
        return 1
    if before != source_hashes():
        print('Sources changed during build; rerun before using the graph.')
        return 1
    for report in OUT.rglob('*.md'):
        report.write_text('\n'.join(line.rstrip() for line in report.read_text().splitlines()) + '\n')
    manifest.write_text(json.dumps(before, indent=2) + '\n')
    print(f'Fresh graph built from {len(before)} hashed sources')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
