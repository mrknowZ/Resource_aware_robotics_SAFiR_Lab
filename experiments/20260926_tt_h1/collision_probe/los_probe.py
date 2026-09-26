#!/usr/bin/env python3
"""SIMULATION ONLY (read-only queries). Measure the COLLISION surface height (Visibility-channel line trace, complex)
under points (N, E) of the session NED frame with simTestLineOfSightBetweenPoints + binary search.
The plugin converts GeoPoints with its settings origin (default 47.641468, -122.140165, 122 m = Unreal world origin)
and GeodeticConverter (WGS84 ECEF); our session NED origin = PlayerStart = world NED (-133.96, -118.16, -1.60).
Usage: los_probe.py N,E [N,E ...]   (prints collision z, NED +down, in the session frame)"""
import math, sys
import numpy as np
sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')
import hercules_cosysairsim as airsim

A = 6378137.0; B = 6356752.3142; E2 = 6.69437999014e-3; EP2 = 6.73949674228e-3
H_LAT, H_LON, H_ALT = 47.641468, -122.140165, 122.0
PS = (-133.96, -118.16, -1.60)


def geo2ecef(lat, lon, alt):
    la, lo = math.radians(lat), math.radians(lon)
    xi = math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([(A / xi + alt) * math.cos(la) * math.cos(lo), (A / xi + alt) * math.cos(la) * math.sin(lo),
                     (A / xi * (1 - E2) + alt) * math.sin(la)])


def nre(lat, lon):
    sl, so, cl, co = math.sin(math.radians(lat)), math.sin(math.radians(lon)), math.cos(math.radians(lat)), math.cos(math.radians(lon))
    return np.array([[-sl * co, -sl * so, cl], [-so, co, 0.0], [cl * co, cl * so, sl]])


HOME = geo2ecef(H_LAT, H_LON, H_ALT); R = nre(H_LAT, H_LON); RI = np.linalg.inv(R)


def ecef2geo(x, y, z):
    r = math.hypot(x, y); Esq = A * A - B * B; F = 54 * B * B * z * z
    G = r * r + (1 - E2) * z * z - E2 * Esq; C = (E2 * E2 * F * r * r) / G ** 3
    S = (1 + C + math.sqrt(C * C + 2 * C)) ** (1 / 3); P = F / (3 * (S + 1 / S + 1) ** 2 * G * G)
    Q = math.sqrt(1 + 2 * E2 * E2 * P)
    r0 = -(P * E2 * r) / (1 + Q) + math.sqrt(0.5 * A * A * (1 + 1 / Q) - P * (1 - E2) * z * z / (Q * (1 + Q)) - 0.5 * P * r * r)
    U = math.sqrt((r - E2 * r0) ** 2 + z * z); V = math.sqrt((r - E2 * r0) ** 2 + (1 - E2) * z * z)
    Z0 = B * B * z / (A * V)
    return math.degrees(math.atan((z + EP2 * Z0) / r)), math.degrees(math.atan2(y, x)), U * (1 - B * B / (A * V))


def ned2geo(n, e, d):
    w = (n + PS[0], e + PS[1], d + PS[2])
    x = RI @ np.array([w[0], w[1], -w[2]]) + HOME
    lat, lon, alt = ecef2geo(*x)
    g = airsim.GeoPoint(); g.latitude, g.longitude, g.altitude = lat, lon, alt
    return g


def geo2ned_check(g):
    x = geo2ecef(g.latitude, g.longitude, g.altitude) - HOME
    v = R @ x
    return v[0] - PS[0], v[1] - PS[1], -v[2] - PS[2]


def blocked(c, n, e, z_top, z_bot):
    return bool(c.simTestLineOfSightBetweenPoints(ned2geo(n, e, z_top), ned2geo(n, e, z_bot))) is False


def surface(c, n, e, z_top, z_bot, iters=14):
    """First collision below z_top (NED): smallest z such that the segment z_top->z is blocked."""
    if not blocked(c, n, e, z_top, z_bot):
        return None
    lo, hi = z_top, z_bot          # lo not blocked, hi blocked
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if blocked(c, n, e, z_top, mid):
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


if __name__ == '__main__':
    c = airsim.CarClient(port=41452, timeout_value=20); c.confirmConnection()
    for arg in sys.argv[1:]:
        n, e = (float(v) for v in arg.split(','))
        g = ned2geo(n, e, 0.5)
        rt = geo2ned_check(g)
        s = surface(c, n, e, -3.0, 4.0)
        print(f'({n},{e}) roundtrip err {np.linalg.norm(np.subtract(rt, (n, e, 0.5))):.2e} m  collision z {s}')
