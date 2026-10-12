#!/usr/bin/env python3
"""Find the Jackal in a drone video and track the ground between frames. REAL data, offline (OpenCV + numpy).

Robot signature (Jackal j100_0751 seen from above): two parallel yellow side bars with the dark deck between them.
Road paint is also yellow, so a detection needs a PAIR of elongated yellow blobs of similar length, parallel,
side by side (the line between them roughly perpendicular to the bars) with dark pixels between them; ties are
broken by distance to the previous detection.

Every --step-th frame is processed at --width px (aspect kept). Per processed frame:
  robot: found, cx, cy (px at --width), bar_len_px (longer bar; occlusion shortens bars), bar_sep_px (bar-to-bar
         distance: the robust size measure), axis_deg (bar direction, image x→right, y→down,
         0–180, 180° ambiguous), score
  ground: homography to the previous processed frame (ORB, robot masked, RANSAC), inliers
Output: NPZ (arrays) + CSV (robot columns). Coordinates are at --width; scale = full_width / width.

Usage: track_robot_in_drone_video.py VIDEO OUT_PREFIX [--step 4] [--width 960] [--start F] [--end F] [--yellow-lo H S V]
(video 0016: defaults; video 0022, flown higher over grass: --width 1920 --yellow-lo 12 70 120)
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv

import cv2
import numpy as np

YELLOW_LO, YELLOW_HI = (10, 110, 110), (35, 255, 255)


def bars(hsv, lo=YELLOW_LO):
    m = cv2.inRange(hsv, lo, YELLOW_HI)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        if not 15 <= st[i, 4] <= 1500:
            continue
        ys, xs = np.nonzero(lab[st[i, 1]:st[i, 1] + st[i, 3], st[i, 0]:st[i, 0] + st[i, 2]] == i)
        pts = np.c_[xs + st[i, 0], ys + st[i, 1]].astype(np.float32)
        (cx, cy), (w, h), ang = cv2.minAreaRect(pts)
        L, W = max(w, h), max(min(w, h), 1.0)
        if L < 10 or L > 140 or L / W < 2.5:
            continue
        a = ang if w >= h else ang + 90.0   # direction of the long side, degrees
        out.append((cx, cy, L, W, a % 180.0, st[i, 4]))
    return out, m


def pair_robot(cands, gray, prev):
    best = None
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            a, b = cands[i], cands[j]
            dang = abs(a[4] - b[4]); dang = min(dang, 180 - dang)
            if dang > 15 or not 0.4 <= a[2] / b[2] <= 2.5:   # a laptop on the deck can hide part of one bar
                continue
            L = max(a[2], b[2])
            v = np.array([b[0] - a[0], b[1] - a[1]]); d = np.linalg.norm(v)
            if not 0.45 * L <= d <= 1.6 * L:
                continue
            ax = np.radians((a[4] + b[4]) / 2) if dang < 90 else np.radians(a[4])
            u = np.array([np.cos(ax), np.sin(ax)])
            if abs(v @ u) / d > 0.45:          # side by side, not end to end
                continue
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            r = max(2, int(d * 0.25))
            y0, x0 = int(mid[1]), int(mid[0])
            patch = gray[max(0, y0 - r):y0 + r + 1, max(0, x0 - r):x0 + r + 1]
            if patch.size == 0 or np.percentile(patch, 30) > 110:   # deck between the bars is dark
                continue
            score = dang / 15 + 0.3 * abs(np.log(a[2] / b[2])) + abs(d / L - 0.85)
            if prev is not None:
                score += np.hypot(mid[0] - prev[0], mid[1] - prev[1]) / 60.0
            if best is None or score < best[0]:
                axis = np.degrees(np.arctan2(u[1], u[0])) % 180
                best = (score, mid[0], mid[1], L, d, axis)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('out')
    ap.add_argument('--step', type=int, default=4); ap.add_argument('--width', type=int, default=960)
    ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=-1)
    ap.add_argument('--yellow-lo', type=int, nargs=3, default=list(YELLOW_LO), metavar=('H', 'S', 'V'),
                    help='lower HSV bound of the bumper yellow (video 0022, higher flight over grass: 12 70 120)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out + '.npz', a.out + '.csv'], overwrite=a.overwrite)
    lo = tuple(a.yellow_lo)
    cap = cv2.VideoCapture(a.video)
    N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); end = N if a.end < 0 else min(a.end, N)
    W0, H0 = cap.get(3), cap.get(4); h = int(round(a.width * H0 / W0))
    orb = cv2.ORB_create(2000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    if a.start:
        cap.set(cv2.CAP_PROP_POS_FRAMES, a.start)
    rec = {k: [] for k in ('frame', 'found', 'cx', 'cy', 'bar_len_px', 'bar_sep_px', 'axis_deg', 'score', 'n_inliers')}
    Hs = []
    prev_kp = prev_des = None; prev = None
    for fr in range(a.start, end):
        if (fr - a.start) % a.step:
            if not cap.grab():
                break
            continue
        ok, img = cap.read()
        if not ok:
            break
        im = cv2.resize(img, (a.width, h), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        cands, _ = bars(hsv, lo)
        best = pair_robot(cands, gray, prev)
        mask = np.full(gray.shape, 255, np.uint8)
        if best:
            prev = (best[1], best[2])
            cv2.circle(mask, (int(best[1]), int(best[2])), int(best[3] * 1.5), 0, -1)
        kp, des = orb.detectAndCompute(gray, mask)
        H, nin = np.full((3, 3), np.nan), 0
        if prev_des is not None and des is not None and len(kp) > 20:
            mt = bf.match(des, prev_des)
            if len(mt) > 20:
                p1 = np.float32([kp[m.queryIdx].pt for m in mt]); p0 = np.float32([prev_kp[m.trainIdx].pt for m in mt])
                Hm, inl = cv2.findHomography(p1, p0, cv2.RANSAC, 2.0)   # maps this frame → previous processed frame
                if Hm is not None:
                    H, nin = Hm, int(inl.sum())
        prev_kp, prev_des = kp, des
        Hs.append(H)
        rec['frame'].append(fr); rec['found'].append(int(best is not None)); rec['n_inliers'].append(nin)
        for k, v in zip(('score', 'cx', 'cy', 'bar_len_px', 'bar_sep_px', 'axis_deg'), best if best else [np.nan] * 6):
            rec[k].append(float(v))
        if len(rec['frame']) % 500 == 0:
            print(fr, f"found {np.mean(rec['found']):.3f}", flush=True)
    arr = {k: np.array(v) for k, v in rec.items()}
    np.savez_compressed(a.out + '.npz', H_to_prev=np.array(Hs), width=a.width, yellow_lo=np.array(lo), height=h, full_width=W0, full_height=H0,
                        step=a.step, **arr)
    with open(a.out + '.csv', 'w', newline='') as f:
        w = csv.writer(f); keys = list(rec)
        w.writerow(keys); w.writerows(zip(*[rec[k] for k in keys]))
    print(f"{len(rec['frame'])} frames, robot found in {np.mean(rec['found']):.3f}")


if __name__ == '__main__':
    main()
