"""Mechanical drive power of a skid-steer robot from its motion (numpy only). MODEL, not a measurement.

Used to simulate a battery in HERCULES, whose Husky has no battery and whose own wheel-energy signal failed the
physics checks (results/20261003_power_model/; sim Husky mass 500 kg, no rolling resistance, turning costs nothing).
The motion (speed, acceleration, grade, yaw rate) comes from the simulator; the robot and terrain constants come from
published sources listed in ``DriveParams.sources``. Feed the result to ``ml.energy.battery.Battery``.

    F_roll  = m g Crr(surface) cos(theta)            rolling resistance
    F_grade = m g sin(theta)                         theta = climb angle, + = uphill
    F_acc   = m a                                    a = d|v|/dt
    M_turn  = mu_lat(surface) m g L / 4              skid-steer resisting moment, uniform load on a wheelbase L
                                                     (Kozlowski & Pazderski 2004, simplified)
    P_mech  = v (F_roll + F_grade + F_acc) + M_turn |omega|      W; may be negative downhill or braking

Every surface constant is a literature range midpoint, not a Husky measurement; ``placeholders()`` says so. Energy
from this model must be reported as "modelled", never as measured battery energy, and must not be used as a label
that an image model is then credited for predicting (it depends on the surface map given here).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Sequence

import numpy as np

G = 9.81

# Rolling-resistance coefficient per surface: midpoints of published ranges for pneumatic tyres
# (Wong, Theory of Ground Vehicles, 4th ed., Table 1.2-type ranges; asphalt 0.01-0.02, gravel 0.02-0.05,
# grass/turf 0.05-0.1, loose rock/rough 0.08-0.15, sand: firm 0.06-0.1, loose 0.15-0.3). Not measured on a Husky.
CRR_LITERATURE = {
    'smooth': 0.015, 'asphalt': 0.015, 'concrete': 0.015,
    'fine_gravel': 0.035, 'gravel': 0.035, 'dirt': 0.04,
    'grass': 0.075, 'coarse_rock': 0.11, 'forest_floor': 0.08,
    'sand': 0.12,   # between firm (0.06-0.1) and loose (0.15-0.3) sand; added 2026-10-15 (Lake beach lanes)
}
# Lateral friction for skid-steer turning (tyre on ground); literature 0.4-0.8. Not measured on a Husky.
MU_LAT_LITERATURE = {
    'smooth': 0.7, 'asphalt': 0.7, 'concrete': 0.7,
    'fine_gravel': 0.6, 'gravel': 0.6, 'dirt': 0.55,
    'grass': 0.5, 'coarse_rock': 0.65, 'forest_floor': 0.5,
    'sand': 0.5,
}
UNKNOWN_SURFACE = 'unknown'
CRR_UNKNOWN = 0.05       # mid of all ranges; flagged per sample
MU_LAT_UNKNOWN = 0.6


@dataclass(frozen=True)
class DriveParams:
    name: str
    mass_kg: float
    wheelbase_m: float
    track_m: float
    crr: Dict[str, float]
    mu_lat: Dict[str, float]
    sources: Dict[str, str] = field(default_factory=dict)

    def placeholders(self):
        return sorted(k for k, v in self.sources.items() if 'PLACEHOLDER' in v.upper() or 'LITERATURE' in v.upper())

    def coeffs(self, surfaces: Sequence[str]):
        crr = np.array([self.crr.get(s, CRR_UNKNOWN) for s in surfaces], float)
        mu = np.array([self.mu_lat.get(s, MU_LAT_UNKNOWN) for s in surfaces], float)
        known = np.array([s in self.crr for s in surfaces], bool)
        return crr, mu, known


HUSKY_A200_DRIVE = DriveParams(
    name='husky_a200',
    mass_kg=50.0,
    wheelbase_m=0.512,
    track_m=0.555,
    crr=dict(CRR_LITERATURE),
    mu_lat=dict(MU_LAT_LITERATURE),
    sources={
        'mass_kg': 'manufacturer spec (Clearpath Husky A200 user manual: mass 50 kg, no payload; fetched 2026-10-14)',
        'wheelbase_m': 'manufacturer spec (A200 user manual: wheelbase 512 mm)',
        'track_m': 'manufacturer spec (A200 user manual: track width 550 mm; robot equations use 0.555 m)',
        'crr': 'LITERATURE ranges (pneumatic tyres, Wong); not measured on a Husky',
        'mu_lat': 'LITERATURE range 0.4-0.8 (skid-steer turning, Kozlowski & Pazderski 2004); not measured',
    },
)


def motion_from_pose(t, n, e, d, yaw, smooth_s: float = 1.0):
    """Ground speed, acceleration, climb angle and yaw rate from a pose track (NED, z down).

    Speeds are centred differences of a moving-average-smoothed track (window ``smooth_s``). Returns arrays on t.
    """
    t = np.asarray(t, float)
    if t.size < 3 or np.any(np.diff(t) <= 0):
        raise ValueError('need >= 3 strictly increasing time stamps')
    dt = float(np.median(np.diff(t)))
    k = max(1, int(round(smooth_s / dt)))

    def sm(x):
        x = np.asarray(x, float)
        if k <= 1:
            return x
        pad = np.pad(x, (k // 2, k - 1 - k // 2), mode='edge')
        return np.convolve(pad, np.ones(k) / k, mode='valid')

    ns, es, ds = sm(n), sm(e), sm(d)
    vn, ve, vd = np.gradient(ns, t), np.gradient(es, t), np.gradient(ds, t)
    v = np.hypot(vn, ve)
    theta = np.arctan2(-vd, np.maximum(v, 1e-3))          # NED: climbing = d decreasing
    theta = np.where(v < 0.05, 0.0, theta)               # no grade estimate when parked
    a = np.gradient(sm(v), t)
    omega = np.gradient(np.unwrap(np.asarray(yaw, float)), t)
    return v, a, theta, omega


def mechanical_power(v, a, theta, omega, surfaces, params: DriveParams = HUSKY_A200_DRIVE, payload_kg: float = 0.0):
    """P_mech per sample (W) and its parts; ``surface_known`` marks samples that used a listed surface."""
    v, a, theta, omega = (np.asarray(x, float) for x in (v, a, theta, omega))
    m = params.mass_kg + payload_kg
    crr, mu, known = params.coeffs(list(surfaces))
    f_roll = m * G * crr * np.cos(theta)
    f_grade = m * G * np.sin(theta)
    f_acc = m * a
    m_turn = mu * m * G * params.wheelbase_m / 4.0
    p_trans = v * (f_roll + f_grade + f_acc)
    p_turn = m_turn * np.abs(omega)
    return {'p_mech_w': p_trans + p_turn, 'p_roll_w': v * f_roll, 'p_grade_w': v * f_grade,
            'p_acc_w': v * f_acc, 'p_turn_w': p_turn, 'surface_known': known}
