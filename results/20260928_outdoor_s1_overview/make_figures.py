"""Overview figures of the first real Jackal outdoor session (2026-09-26, asphalt only), made 2026-09-28.

  camera_frames_start_end.jpg  D435 front-camera frame at the start and end of each lane pass (P1, P2 out; P3 back)
  vibration_along_passes.png   vertical-acceleration band power (1-20 Hz, 2 s windows) along each pass, against the
                               median while standing still; distance = (t - pass start) x mean pass speed
Inputs : results/20260926_jackal_outdoor_s1/{frames/P*_start|end.jpg, lane_passes.csv, vibration_windows.csv}
Run    : .venv-terrain/bin/python results/20260928_outdoor_s1_overview/make_figures.py   (from the repository root)
Saved into the repository on 2026-10-01 from the session's scratch copy (overview.py); the code is unchanged.
"""
import csv, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "results/20260926_jackal_outdoor_s1"; O = "results/20260928_outdoor_s1_overview"
# 1) camera frames
fig, ax = plt.subplots(3, 2, figsize=(10, 11))
for i, p in enumerate(["P1", "P2", "P3"]):
    for j, e in enumerate(["start", "end"]):
        ax[i, j].imshow(plt.imread(f"{R}/frames/{p}_{e}.jpg")); ax[i, j].axis("off")
        ax[i, j].set_title(f"{p} {'outbound' if p != 'P3' else 'return'} — {e}", fontsize=11)
fig.suptitle("Jackal D435 front camera, 2026-09-26 (real robot, asphalt)", fontsize=13)
fig.tight_layout(); fig.savefig(f"{O}/camera_frames_start_end.jpg", dpi=110); plt.close(fig)
# 2) vibration along each pass
passes = {r["pass"]: r for r in csv.DictReader(open(f"{R}/lane_passes.csv"))}
win = {}
for r in csv.DictReader(open(f"{R}/vibration_windows.csv")):
    win.setdefault(r["group"], []).append((float(r["t"]), float(r["az_bandpower"])))
still = sorted(v for _, v in win["still"]); med_still = still[len(still)//2]
fig, ax = plt.subplots(figsize=(10, 4.5))
for p, c in zip(["P1", "P2", "P3"], ["#2a78d6", "#e8643a", "#1aa67a"]):
    t0 = float(passes[p]["t_start"]); v = float(passes[p]["mean_speed"])
    xs = [(t - t0) * v for t, _ in win[p]]; ys = [y for _, y in win[p]]
    ax.plot(xs, ys, "-o", ms=3, lw=1.2, color=c, label=f"{p} ({passes[p]['direction']}, {passes[p]['path_m']} m)")
ax.axhline(med_still, color="gray", ls="--", lw=1.2, label=f"standing still (median {med_still:.4f})")
ax.set_yscale("log"); ax.set_xlabel("distance along pass (m, from time × mean speed)")
ax.set_ylabel("vertical accel band power\n1–20 Hz, 2 s window ((m/s²)²)")
ax.set_title("IMU vibration along each pass — real Jackal, asphalt, 0.54 m/s")
ax.grid(alpha=.3); ax.legend(fontsize=9, loc="center right"); fig.tight_layout()
fig.savefig(f"{O}/vibration_along_passes.png", dpi=130); plt.close(fig)
print("ok", {k: len(v) for k, v in win.items()})
