#!/bin/bash
# Wait for the running D loop, then record C and A (each rebuilds its track first). Log: run_all.log
cd /home/holetown/resource_aware_exploration; G=results/20261003_gimbal_experiment
while pgrep -f "[r]un_captures.sh D" >/dev/null; do sleep 10; done
for L in C A; do $G/run_captures.sh $L > $G/run_captures_$L.log 2>&1; done
echo "ALL LOCATIONS DONE $(date -u +%T)"
