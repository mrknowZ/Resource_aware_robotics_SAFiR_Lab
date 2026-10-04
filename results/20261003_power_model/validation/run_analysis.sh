#!/usr/bin/env bash
# OFFLINE analysis of the power-validation captures (no simulator contact).
#   run_analysis.sh OUT_DIR MANIFEST [MANIFEST ...]
# Runs the pre-registered tests on P_mech (primary) and, when the logger provides them, on P_trac_est and P_elec.
# Self-test on fixtures (labelled synthetic data):  run_analysis.sh --selftest
set -u
cd /home/holetown/resource_aware_exploration || exit 2
V=results/20261003_power_model/validation
PY=python3          # numpy only: any interpreter with numpy works
if [ "${1:-}" = "--selftest" ]; then
    T=$(mktemp -d)
    for v in physical:physics physical:frame spin_artifact:physics no_terrain:physics controller_artifact:physics; do
        var=${v%%:*}; cm=${v##*:}
        $PY $V/make_fixture.py --out "$T/$var.$cm" --variant "$var" --counter "$cm" >/dev/null
        $PY $V/analyze_power_validation.py --manifest "$T/$var.$cm/manifest.jsonl" --out "$V/fixture_reports/${var}_$cm" \
            --allow-fixture --n-boot 2000 | grep "^\*\*Decision" | sed "s/^/$var ($cm counters): /"
    done
    rm -rf "$T"; exit 0
fi
OUT=$1; shift
$PY $V/analyze_power_validation.py --manifest "$@" --out "$OUT/P_mech" --signal P_mech
for sig in P_trac_est P_elec; do
    head -1 "$(sed -n 's/.*"capture": "\([^"]*\)".*/\1/p' "$1" | head -1)/Husky1/power.txt" 2>/dev/null | grep -qw "$sig" \
        && $PY $V/analyze_power_validation.py --manifest "$@" --out "$OUT/$sig" --signal "$sig"
done
echo "reports: $OUT/*/VALIDATION_REPORT.md"
