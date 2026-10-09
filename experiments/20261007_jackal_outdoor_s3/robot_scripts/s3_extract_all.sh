#!/bin/bash
# Session 3 extraction on the robot (read-only on the bags). Writes next to each bag: <bag>_clean_v1/{tables,light,media}
# and upload parts in ~/field_data/20261007_s3_logs/upload/.
set -e
source /etc/clearpath/setup.bash
L=~/field_data/20261007_s3_logs; U=$L/upload; mkdir -p $U; cd $L
log(){ echo "[$(date -u +%T)] $*" | tee -a $L/extract_progress.log; }
for B in ~/field_data/20261007T212358Z_j100_0751_s3 ~/field_data/20261007T220054Z_j100_0751_s3; do
  n=$(basename $B); C=${B}_clean_v1
  rm -rf "${C:?}"; mkdir -p $C/light   # partial outputs from the cancelled run
  log "$n tables"; nice -n 10 python3 extract_outdoor_session.py tables --bag $B --out $C > $C/extract_tables.log 2>&1
  log "$n light"; nice -n 10 python3 extract_session_light.py $B $C/light
  W=$(python3 -c "import pandas as p;d=p.read_csv('$C/passes.csv');print(' '.join(f'{a-5:.3f} {b+5:.3f}' for a,b in zip(d.t_start,d.t_end)))" 2>/dev/null || true)
  log "$n frames (windows: $(echo $W | wc -w) bounds)"; nice -n 10 python3 extract_color_frames.py $B $C/media $W > $C/extract_frames.log 2>&1
  log "$n tar"; ( cd $(dirname $B) && tar -cf $U/${n}_clean_v1_tables.tar --exclude=media ${n}_clean_v1 && tar -cf $U/${n}_color_frames.tar ${n}_clean_v1/media )
  log "$n bag split"; ( cd $B && sha256sum *.mcap metadata.yaml > $U/${n}_bag_original_SHA256SUMS.txt && tar -cf - metadata.yaml *.mcap | nice -n 10 split -b 1900M -d -a 1 - $U/${n}_bag.tar.part )
done
( cd $U && for f in *.tar *.part*; do [ -f "$f" ] && sha256sum "$f"; done > SHA256SUMS.txt )
log DONE
