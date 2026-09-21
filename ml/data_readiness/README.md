# Read-only bag inspection

Run from repository root with a compatible ROS 2 Humble Python environment:

```bash
python3 -m ml.data_readiness.audit rosbags --output /tmp/new_bag_inventory.json
```

Use `--metadata-only` without ROS message packages. The tool opens SQLite read-only, hashes raw files, reports stored and decoded header timing, TF edges, IMU statistics, odometry displacement/rotation, invalid GNSS fixes and finite battery fields. It creates no ROS node and never replays data. An existing output file is refused. Supports SQLite `.db3`; MCAP conversion/inspection is not implemented.

Header timing and storage timing are distinct. A gap indicator cannot prove network loss or diagnose RViz queue drops without publisher/TF timing evidence. Active topics, zero odometry and finite battery values do not alone prove physical stationarity, correct calibration or energy accuracy. Multi-file bags are inspected per file; their aggregate continuity must be reviewed separately.
