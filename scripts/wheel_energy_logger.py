#!/usr/bin/env python3
"""Standalone wheel-energy logger -- runs as its OWN PROCESS (SIMULATION ONLY; reads getCarState, never commands).

Why a process: the capture loop writes one row per control tick, but every drone image request blocks that loop for
~0.3 s. The power-validation gate (>= 20 genuine updates/s, no gap > 0.25 s while moving; VALIDATION_PLAN.md section 4)
then fails on every capture: 16.5/s and 0.3 s gaps measured on 2026-10-06. imu_logger.py solved the same problem for
the IMU with a separate process (threads lose ticks to the GIL), so this logger does the same: own interpreter, own
RPC connection, polling getCarState at --hz.

Rows: the same columns and row writer as drive_straight_capture.py (wheel_energy_line), t = (timestamp - t0_ns) s on
the simulator clock shared with every other stream. A row is written only when the plugin's energy_ticks advanced
(a genuinely new sample); repeated polls of an unchanged sample are skipped. Stops on SIGTERM or after --duration.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import signal
import sys
import time
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hercules_cosysairsim as airsim  # noqa: E402
from drive_straight_capture import WHEEL_ENERGY_ARRAYS, WHEEL_ENERGY_COUNTERS, wheel_energy_line  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_path", type=Path)
    ap.add_argument("--t0-ns", type=int, required=True, help="simulator-clock origin shared with the capture")
    ap.add_argument("--n-wheels", type=int, required=True)
    ap.add_argument("--hz", type=float, default=40.0, help="poll rate (default 40 Hz, twice the 20 Hz gate)")
    ap.add_argument("--duration", type=float, default=300.0)
    ap.add_argument("--port", type=int, default=41452)
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([args.out_path], overwrite=args.overwrite)

    client = airsim.CarClient(port=args.port, timeout_value=5)
    client.confirmConnection()
    stop = {"why": None}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(why="SIGTERM"))
    f = open(args.out_path, "w")
    f.write("# wheel-energy log (power model route C1; HERCULES54 plugin branch wheel-energy-counters). Written by "
            f"scripts/wheel_energy_logger.py, its own process polling getCarState at {args.hz:g} Hz; one row per NEW "
            "plugin sample (energy_ticks advanced); t = (timestamp - t0_ns) s, same simulator clock as control.txt. "
            "SIMULATION ONLY, Chaos vehicle quantities, not measured electrical power. Counters are cumulative since "
            "the last vehicle reset, integrated by the plugin once per game tick: energy per interval = difference of "
            "two rows. energy_trac_est_j is an ESTIMATE. Units: J, s, N*m, rad/s, m, N, m/s; wheel index i = Chaos "
            "wheel order. See results/20261003_power_model/IMPLEMENTATION.md\n")
    cols = ["t"] + list(WHEEL_ENERGY_COUNTERS) + [f"{k}_{i}" for k in WHEEL_ENERGY_ARRAYS for i in range(args.n_wheels)]
    f.write("# " + " ".join(cols) + "\n")
    period, t_end = 1.0 / args.hz, time.time() + args.duration
    prev_ticks, rows, error = None, 0, None
    print(f"wheel_energy_logger: simulator-clock origin t0_ns={args.t0_ns}, polling {args.hz:g} Hz", flush=True)
    next_t = time.time()
    while stop["why"] is None and time.time() < t_end:
        try:
            cs = client.getCarState("Husky1")
            ticks = int(cs.energy_ticks)
            if prev_ticks is None or ticks != prev_ticks:
                f.write(wheel_energy_line(cs, (int(cs.timestamp) - args.t0_ns) * 1e-9, args.n_wheels, prev_ticks))
                prev_ticks, rows = ticks, rows + 1
        except Exception as exc:          # a broken log must be visible, never silently patched
            error = f"{type(exc).__name__}: {exc}"
            break
        next_t += period
        time.sleep(max(0.0, next_t - time.time()))
    f.close()
    print(f"wheel_energy_logger: wrote {rows} rows to {args.out_path}" + (f"; ERROR {error}" if error else "")
          + (f"; stopped ({stop['why']})" if stop["why"] else ""), flush=True)
    sys.exit(1 if error else 0)


if __name__ == "__main__":
    main()
