#!/usr/bin/env bash
# L6: the 6 missions of PROTOCOL.md (SIMULATION ONLY). Log: results/20261016_online_learning/run_l6.log
cd /home/holetown/resource_aware_exploration || exit 2
run() { echo "=== $(date +%T) $*"; tools/rae explore --policy B4 --budget-kj 40 --hold-s 1 "$@" 2>&1 | grep -E "output|leg done|STUCK|home leg|learned after|run record|Traceback|Error|SUMMARY|placed"; }
for s in "east -0.1 100.0" "centre -4.8 15.8" "west -0.1 -100.0"; do
    set -- $s
    run --place-ne "$2" "$3" --tag "off$1"
    run --place-ne "$2" "$3" --learn --tag "on$1"
done
echo "=== ALL DONE $(date +%T)"
