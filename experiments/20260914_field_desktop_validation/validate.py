"""Validate downloaded field evidence offline; never initializes a ROS node."""
import argparse
import hashlib
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('checkout', type=Path)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    name = '20260914T185302Z_j100_0751_stationary_final'
    folder = args.checkout/'rosbags'/name
    expected = {
        folder/(name+'_0.db3'): '6747fd74e630529ea1b1c7885e946bb4decc420652b84e0267a43b7ec9fe3f1a',
        folder/'metadata.yaml': '777e32e69758433bad3cc8a285aa0a64205f9cfcf44a1f154a0751338a863d82',
        args.checkout/'experiments'/name/'manifest.yaml': '23fac5f0af4e67b93a8e9a86b0dd3bb5a5bd8f5dec790f1017ed5c5130a881de',
    }
    hashes = {}
    for path, wanted in expected.items():
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != wanted:
            raise ValueError(f'Checksum mismatch: {path}')
        hashes[str(path)] = actual
    metadata = yaml.safe_load((folder/'metadata.yaml').read_text())['rosbag2_bagfile_information']
    inventory = json.loads(args.inventory.read_text())['bags'][0]
    topics = inventory['topics']
    actual_counts = {t['name']: t['storage_timing']['count'] for t in topics}
    expected_counts = {t['topic_metadata']['name']: t['message_count'] for t in metadata['topics_with_message_count']}
    assert actual_counts == expected_counts
    assert sum(actual_counts.values()) == metadata['message_count'] == 20680
    assert all(t['decoded'] and t['decode_errors'] == 0 for t in topics)
    parents = defaultdict(set)
    for t in topics:
        if t['type'] == 'tf2_msgs/msg/TFMessage':
            for parent, child in t['frame_pairs']:
                parents[child].add(parent)
    db_path = (folder/metadata['relative_file_paths'][0]).resolve()
    with sqlite3.connect(db_path.as_uri()+'?mode=ro', uri=True) as db:
        lo, hi = db.execute('SELECT min(timestamp), max(timestamp) FROM messages').fetchone()
    assert hi-lo == metadata['duration']['nanoseconds']
    report = {
        'source_commit': '06c944cc771e2b43f881f6ab7d45d13e85e0ffe8',
        'classification': 'integrity_and_decode_pass; sensor_acceptance_requires_followup',
        'sha256': hashes, 'duration_s': (hi-lo)/1e9,
        'message_counts': actual_counts,
        'tf_multiple_parent_children': {k: sorted(v) for k,v in parents.items() if len(v)>1},
        'notes': [
            'Operator physical safety/visual checks remain reported evidence.',
            'No replay, ROS node, robot connection, or source-file modification.',
            'A TF parent conflict is observed; its publisher identity and connection to RViz drops are not established.',
            'Negative storage-minus-header offsets merit clock-domain checks, not automatic timestamp correction.',
            'Recorded stationary pitch-rate offset merits bias/axis/calibration inspection; it is not corrected here.',
            'M1 paired dataset readiness and M2/M3 research acceptance remain blocked.'
        ]}
    with args.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')


if __name__ == '__main__': main()
