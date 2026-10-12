#!/usr/bin/env python3
"""Offline: summarise the positive-control test-track captures (workstream S, 2026-09-26).

Reads every ``experiments/*_tt_run*_capture/`` folder (or those given): route.json (written by
scripts/tt_capture_run.py), check.json (session gates, written by ``rae capture``) and the newest check_*.json that has
per-strip segments (``rae check --segments``). Writes
  results/20260926_test_track/captures.md   -- one row per run: valid/invalid and why, lane, direction, strips, Mz
  results/20260926_test_track/h2_runs.json  -- per-run Mz per surface and ratios to smooth
H2 criterion (docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md): in EVERY run Mz(rough)/Mz(smooth) >= 3 for each
rough strip, and the Husky never stuck. A run is VALID for the dataset when all session gates pass, it was not stuck,
it crossed all three strips, and its folder name does not carry ``_INVALID``.
Numbers are copied from the check files; nothing is recomputed or edited here.
Interpreter: any python3 with the standard library.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "results/20260926_test_track"


def newest_segment_check(cap):
    best = None
    for f in sorted(cap.glob("check*.json")):
        try:
            c = json.loads(f.read_text())
        except Exception:
            continue
        if c.get("segments"):
            best = (f, c)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captures", nargs="*", type=Path)
    ap.add_argument("--out", type=Path, default=OUT, help="folder for captures.md / h2_runs.json (default: "
                    "results/20260926_test_track, the seed-0 track)")
    ap.add_argument("--glob", default="*_tt_run*_capture*",
                    help="default glob for auto-discovering capture folders when none are given on the command "
                         "line (e.g. '*_tth_run*_capture*' for the H6 held-out runs)")
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out / 'h2_runs.json', a.out / 'captures.md'], overwrite=a.overwrite)
    out_dir = a.out
    caps = a.captures or sorted(p for p in (REPO / "experiments").glob(a.glob) if p.is_dir())
    rows, runs = [], []
    for cap in caps:
        cap = cap if cap.is_absolute() else REPO / cap
        route = json.loads((cap / "route.json").read_text()) if (cap / "route.json").exists() else {}
        gate = json.loads((cap / "check.json").read_text()) if (cap / "check.json").exists() else {}
        seg = newest_segment_check(cap)
        mz, reasons = {}, []
        if seg:
            for name, s in seg[1]["segments"].items():
                surf = name.rsplit("_", 2)[0]
                mz[surf] = {"Mz": s.get("Mz"), "acc_z_std": s.get("acc_z_std"), "roll_rate_std": s.get("roll_rate_std"),
                            "n_imu": s.get("n"), "m": [s.get("start_m"), s.get("end_m")],
                            "speed": s.get("mean_speed_m_s")}
        if "_INVALID" in cap.name:
            reasons.append("folder marked " + cap.name.split("_INVALID", 1)[1].strip("_"))
        if not gate:
            reasons.append("no check.json")
        if gate.get("gate_failures"):
            reasons.append("gates failed: " + "; ".join(map(str, gate["gate_failures"])))
        if gate.get("stuck"):
            reasons.append(f"stuck: {gate['stuck']}")
        crossed = [c["name"] for c in route.get("strips_crossed", [])]
        if len(crossed) < 3:
            reasons.append(f"crossed {crossed}")
        sm = (mz.get("smooth") or {}).get("Mz")
        ratios = {k: (v["Mz"] / sm if sm and v.get("Mz") is not None else None) for k, v in mz.items() if k != "smooth"}
        h2_ok = bool(sm) and all(r is not None and r >= 3 for r in ratios.values()) and len(ratios) == 2 \
            and not gate.get("stuck")
        valid = not reasons
        runs.append({"capture": str(cap.relative_to(REPO)), "run": route.get("run"), "direction": route.get("direction"),
                     "lane_e_m": route.get("lane_e_m"), "start_ne_actual": route.get("start_ne_actual"),
                     "end_ne_actual": route.get("end_ne_actual"), "strips_crossed": crossed,
                     "gates": {k: gate.get(k) for k in ("in_frame", "tilt_p95", "drone_agl_in_band", "ground_speed",
                                                         "reported_speed", "imu_updates_per_s", "travel_m", "stuck",
                                                         "gate_failures")},
                     "segment_check": str(seg[0].relative_to(REPO)) if seg else None, "surfaces": mz,
                     "ratio_to_smooth": ratios, "h2_pass": h2_ok, "valid": valid, "invalid_reasons": reasons})
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "h2_runs.json").write_text(json.dumps(runs, indent=1))
    is_default = out_dir.resolve() == OUT.resolve()
    title = ("# Test-track captures (simulation positive control, RA01, v3 track)" if is_default else
             f"# Test-track captures (simulation positive control, RA01, {out_dir.name})")
    L = [title, "",
         "Generated by `scripts/tt_summarize_runs.py` from each capture's `route.json`, `check.json` (session gates) and",
         "the newest `check_*.json` with per-strip segments (`rae check --segments`, segments = path inside each strip",
         "shrunk 1 m at both ends; Mz = ln(1 + 1-15 Hz band power of az), label-default Welch). Simulation props, not",
         "real terrain. Valid = all gates pass, not stuck, crossed S1-S3.", "",
         "| run | capture folder | dir | lane E | end E | gates | Mz fine | Mz smooth | Mz coarse | fine/smooth | coarse/smooth | H2 | valid |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        g = "PASS" if not r["gates"]["gate_failures"] and r["gates"]["gate_failures"] is not None else "FAIL"
        f = lambda s: (f"{r['surfaces'][s]['Mz']:.3f}" if s in r["surfaces"] and r["surfaces"][s]["Mz"] is not None else "-")  # noqa
        q = lambda s: (f"{r['ratio_to_smooth'][s]:.1f}" if r["ratio_to_smooth"].get(s) is not None else "-")  # noqa
        e_end = r["end_ne_actual"][1] if r["end_ne_actual"] else None
        L.append(f"| {r['run']} | `{r['capture']}` | {r['direction']} | {r['lane_e_m']} | "
                 f"{e_end if e_end is None else round(e_end, 2)} | {g} | {f('fine_gravel')} | {f('smooth')} | "
                 f"{f('coarse_rock')} | {q('fine_gravel')} | {q('coarse_rock')} | {'pass' if r['h2_pass'] else 'FAIL'} | "
                 f"{'VALID' if r['valid'] else 'INVALID: ' + '; '.join(r['invalid_reasons'])} |")
    nv = sum(r["valid"] for r in runs)
    L += ["", f"Runs: {len(runs)}; valid: {nv}; H2 pass in {sum(r['h2_pass'] for r in runs)} of {len(runs)}.", ""]
    if is_default:
        L += ["Not dataset captures (probe drives for H1/track tuning, no images): "
              "`experiments/20260926_tt_h1/drive01-10`",
              "(drive01 kept as `drive01_rockB_INVALID_blocked_by_fence`; drive02-09 on earlier or partial layouts)."]
    (out_dir / "captures.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
