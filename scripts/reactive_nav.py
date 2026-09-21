#!/usr/bin/env python3
"""Sector-based reactive navigation from a 3D LiDAR scan (VFH-style).

Replaces the narrow forward-corridor heuristic in hercules_obstacle_avoid_drive.py,
which could only answer "is something in front of me?" and therefore had no way to
find an escape route. Measured on Husky1 at (28.23, -1.36) on 2026-09-19:

    [  +0,+30) ->  3.58 m      <- what the corridor controller kept braking for
    [ -60,-30) -> 38.45 m      <- wide open, invisible to a forward-only check
    [ +30,+60) -> 31.00 m      <- wide open

The robot sat in a pocket with 30+ m of clear space at +-45 deg and circled,
travelling 2.51 m in 150 s. Scoring whole angular sectors fixes that.

Three filters matter, all established empirically on this rig:
  * HEIGHT: AirSim body frame is NED, +z DOWN, so height above sensor is -z.
    Without this the flat ground reads as a wall (1513 of 1917 forward points
    were floor).
  * SELF-HITS: Husky1's LiDAR returns a fixed cluster at x=0.425, y~0.02,
    z=-0.075 (its own bumper), byte-identical across samples while parked.
    min_range must stay above that.
  * RANGE CAP: distant returns are not steering-relevant and skew sector means.
"""
import math


def sector_clearances(points, fov_deg=150.0, n_sectors=15, min_height=0.25,
                      min_range=0.6, max_range=40.0):
    """Return [(center_angle_deg, clearance_m), ...] left-to-right across the FOV.

    Angle convention matches AirSim body frame: atan2(y, x) in degrees, where
    +y is RIGHT, so a positive angle means steer right. Sectors with no
    obstacle return max_range.
    """
    half = fov_deg / 2.0
    width = fov_deg / n_sectors
    best = [max_range] * n_sectors

    for x, y, z in points:
        if (-z) <= min_height:          # ground / below-sensor return
            continue
        rng = math.hypot(x, y)
        if rng < min_range or rng > max_range:
            continue
        ang = math.degrees(math.atan2(y, x))
        if ang < -half or ang >= half:
            continue
        idx = int((ang + half) / width)
        idx = max(0, min(n_sectors - 1, idx))
        if rng < best[idx]:
            best[idx] = rng

    return [(-half + width * (i + 0.5), best[i]) for i in range(n_sectors)]


def choose_heading(points, desired_clearance=12.0, straight_bias=0.008, **kw):
    """Pick a steering angle (deg) and a 0..1 speed scale from one LiDAR scan.

    Prefers the most open sector but biases toward straight ahead so the robot
    does not oscillate between two equally open directions. Returns
    (angle_deg, speed_scale, forward_clearance_m, sectors).
    """
    sectors = sector_clearances(points, **kw)
    if not sectors:
        return 0.0, 0.0, 0.0, []

    # Forward clearance = worst case across the sectors that overlap straight ahead.
    # Keep this window tight: at +-20 deg it caught an obstacle sitting off to
    # the SIDE and throttled the robot to 0.19 speed while the path dead ahead
    # was clear for 40 m (measured 2026-09-19).
    fwd = min((c for a, c in sectors if abs(a) <= 10.0), default=0.0)

    # Score: openness, minus a small penalty for turning away from straight.
    # The cap and the bias must be balanced: with cap=5 and bias=0.035 a 3.5 m
    # wall dead ahead scored 3.500 while a 38 m opening at -45 deg scored 3.425,
    # so the robot drove into the wall (measured 2026-09-19, 0.07 m in 60 s).
    best_angle, best_clear, best_score = 0.0, 0.0, -1e9
    for ang, clr in sectors:
        score = min(clr, desired_clearance) - straight_bias * abs(ang)
        if score > best_score:
            best_score, best_angle, best_clear = score, ang, clr

    # Speed follows the clearance in the direction we intend to GO, not straight
    # ahead -- otherwise the robot crawls while turning toward open space. The
    # forward check still vetoes driving into something close while aimed at it.
    ref = min(best_clear, fwd) if abs(best_angle) <= 15.0 else best_clear
    if ref >= desired_clearance:
        speed = 1.0
    elif ref <= 1.5:
        speed = 0.0
    else:
        speed = (ref - 1.5) / (desired_clearance - 1.5)
    if fwd <= 1.2 and abs(best_angle) <= 15.0:
        speed = 0.0

    return best_angle, max(0.0, min(1.0, speed)), fwd, sectors


def steering_from_angle(angle_deg, max_steer_deg=45.0):
    """Map a desired heading offset to an AirSim steering command in [-1, 1].

    Empirically on this rig positive steering increases yaw (turns right), and
    +y is right, so the signs already agree.
    """
    return max(-1.0, min(1.0, angle_deg / max_steer_deg))
