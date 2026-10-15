#!/usr/bin/env python3
"""Record the screen for presentations (frames + optional MP4), and take single screenshots. 2026-10-15.

Frames are grabbed with PIL ImageGrab (X11, display :1 by default) at --fps, scaled by --scale, saved as JPEG into
OUT/frames/frame_NNNNNN.jpg with a frames.csv of Unix times. SIGINT/SIGTERM stops it; then, if `ffmpeg` is on PATH,
OUT/screen.mp4 is made from the frames (frames are kept either way). Read-only: it never controls anything.

  python3 scripts/record_screen.py --out experiments/<run>/media          # until Ctrl-C
  python3 scripts/record_screen.py --shot experiments/<run>/media/x.jpg   # one screenshot
  python3 scripts/record_screen.py --mp4 experiments/<run>/media          # (re)build screen.mp4 from frames
"""
import argparse
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from PIL import ImageGrab


def grab(display=":1", scale=0.75):
    im = ImageGrab.grab(xdisplay=display)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)))
    return im.convert("RGB")


def shot(path, display=":1", scale=0.75, quality=85):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    grab(display, scale).save(path, quality=quality)
    return path


def make_mp4(out, fps):
    out = Path(out)
    ff = shutil.which("ffmpeg")
    if not ff:
        print("ffmpeg not installed: frames kept; build the video later with --mp4 (sudo apt install ffmpeg)")
        return None
    mp4 = out / "screen.mp4"
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(out / "frames/frame_%06d.jpg"),
           "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(mp4)]
    r = subprocess.run(cmd)
    print(f"video: {mp4}" if r.returncode == 0 else f"ffmpeg failed ({r.returncode}); frames kept")
    return mp4 if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, help="media folder: record frames until stopped")
    ap.add_argument("--shot", type=Path, help="take one screenshot to this file and exit")
    ap.add_argument("--mp4", type=Path, help="build screen.mp4 from an existing media folder and exit")
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--scale", type=float, default=0.75)
    ap.add_argument("--display", default=os.environ.get("DISPLAY", ":1"))
    ap.add_argument("--max-min", type=float, default=90.0, help="safety stop after this many minutes")
    a = ap.parse_args()
    if a.shot:
        print(shot(a.shot, a.display, a.scale)); return
    if a.mp4:
        make_mp4(a.mp4, a.fps); return
    if not a.out:
        sys.exit("give --out, --shot or --mp4")
    fr = a.out / "frames"; fr.mkdir(parents=True, exist_ok=True)
    stop = {"now": False}
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, lambda *_: stop.update(now=True))
    log = (a.out / "frames.csv").open("a")
    k, t_end, nxt = len(list(fr.glob("frame_*.jpg"))), time.time() + a.max_min * 60, time.monotonic()
    while not stop["now"] and time.time() < t_end:
        k += 1
        try:
            grab(a.display, a.scale).save(fr / f"frame_{k:06d}.jpg", quality=75)
            log.write(f"{k},{time.time():.3f}\n"); log.flush()
        except OSError as exc:
            print(f"grab failed: {exc}", flush=True)
        nxt += 1.0 / a.fps
        while not stop["now"] and time.monotonic() < nxt:
            time.sleep(0.05)
    print(f"recorded {k} frames -> {fr}")
    make_mp4(a.out, a.fps)


if __name__ == "__main__":
    main()
