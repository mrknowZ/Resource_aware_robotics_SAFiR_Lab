"""Robot battery model: state of charge, open-circuit voltage, internal resistance, cutoff (numpy only).

Equations (one battery, one lumped series resistance, explicit Euler in time):

    P_elec = P_idle + max(P_mech, 0) / eta_drive + regen_fraction * eta_drive * min(P_mech, 0)
    OCV    = interp(SoC, ocv_soc, ocv_v)                      (piecewise-linear table)
    I      = (OCV - sqrt(OCV^2 - 4 R P_elec)) / (2 R)          (root of R I^2 - OCV I + P_elec = 0, R > 0)
           = P_elec / OCV                                      (R = 0)
    V      = OCV - I R                                         (terminal voltage; V * I = P_elec)
    SoC   <- SoC - I dt / (3600 * capacity_ah)                 (coulomb counting; I > 0 = discharge)
    depleted when V < v_cutoff, SoC <= soc_min, or OCV^2 < 4 R P_elec (the battery cannot deliver P_elec).

P_mech is the mechanical (wheel) power the simulator or a motor model supplies, in W; positive = propulsive.
P_idle covers computers, sensors and the drivers' quiescent draw. The depleted flag latches.

Every parameter carries its source in ``BatteryParams.sources``: "fitted from <file>", "manufacturer spec (<cite>)",
"device-reported (<topic>)" or "PLACEHOLDER (...)". ``BatteryParams.placeholders()`` lists the unknown ones; do not
quote a result that depends on a placeholder as a robot property.
Fit and evidence for the Jackal values: results/20261006_battery_model/ (RESULTS.md, fit_battery_jackal.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Dict, Optional, Sequence, Tuple

import numpy as np

_FIELDS = ('capacity_ah', 'ocv_soc', 'ocv_v', 'r_int_ohm', 'v_cutoff', 'p_idle_w', 'eta_drive', 'regen_fraction',
           'soc_min')


@dataclass(frozen=True)
class BatteryParams:
    name: str
    capacity_ah: float
    ocv_soc: Tuple[float, ...]
    ocv_v: Tuple[float, ...]
    r_int_ohm: float
    v_cutoff: float
    p_idle_w: float
    eta_drive: float
    regen_fraction: float = 0.0
    soc_min: float = 0.0
    sources: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        if len(self.ocv_soc) != len(self.ocv_v) or len(self.ocv_soc) < 2:
            raise ValueError('ocv_soc and ocv_v need the same length >= 2')
        if np.any(np.diff(self.ocv_soc) <= 0):
            raise ValueError('ocv_soc must be strictly increasing')
        if self.capacity_ah <= 0 or self.r_int_ohm < 0 or not (0 < self.eta_drive <= 1):
            raise ValueError('capacity_ah > 0, r_int_ohm >= 0 and 0 < eta_drive <= 1 required')
        if not (0 <= self.regen_fraction <= 1):
            raise ValueError('regen_fraction must be in [0, 1]')
        missing = [f for f in _FIELDS if f not in self.sources]
        if missing:
            raise ValueError(f'{self.name}: no source given for {missing}')

    def placeholders(self):
        return sorted(k for k, v in self.sources.items() if v.upper().startswith('PLACEHOLDER'))

    def ocv(self, soc):
        return np.interp(soc, self.ocv_soc, self.ocv_v)

    def soc_from_ocv(self, v_rest: float) -> float:
        """Invert the OCV table (needs a strictly increasing ocv_v); clips to the table range."""
        if np.any(np.diff(self.ocv_v) <= 0):
            raise ValueError('ocv_v must be strictly increasing to invert')
        return float(np.interp(v_rest, self.ocv_v, self.ocv_soc))

    def with_(self, source_note: str = 'override (user)', **kw) -> 'BatteryParams':
        """Copy with changed values; each changed field's source becomes ``source_note``."""
        src = dict(self.sources)
        for k in kw:
            if k in _FIELDS:
                src[k] = source_note
        return replace(self, sources=src, **kw)


def electrical_power(p_mech, p_idle_w: float, eta_drive: float, regen_fraction: float = 0.0):
    """Battery-terminal power (W) from mechanical power (W); vectorised."""
    p = np.asarray(p_mech, dtype=float)
    return p_idle_w + np.maximum(p, 0.0) / eta_drive + regen_fraction * eta_drive * np.minimum(p, 0.0)


def current_from_power(p_elec, ocv, r_int_ohm: float):
    """Battery current (A, + = discharge) delivering terminal power p_elec. NaN where infeasible."""
    p = np.asarray(p_elec, dtype=float)
    e = np.asarray(ocv, dtype=float)
    if r_int_ohm == 0:
        return p / e
    disc = e * e - 4.0 * r_int_ohm * p
    with np.errstate(invalid='ignore'):
        # numerically stable form of (e - sqrt(disc)) / (2R)
        return np.where(disc >= 0, 2.0 * p / (e + np.sqrt(np.maximum(disc, 0.0))), np.nan)


@dataclass
class StepResult:
    current_a: float
    voltage_v: float
    ocv_v: float
    soc: float
    p_elec_w: float
    depleted: bool


class Battery:
    """Stateful battery. ``step(p_elec, dt)`` or ``step_mech(p_mech, dt)``; ``run(p_elec, dt)`` for arrays."""

    def __init__(self, params: BatteryParams, soc0: Optional[float] = None, v_rest0: Optional[float] = None):
        if (soc0 is None) == (v_rest0 is None):
            raise ValueError('give exactly one of soc0 or v_rest0')
        self.p = params
        self.soc = float(soc0) if soc0 is not None else params.soc_from_ocv(v_rest0)
        self.ah_out = 0.0      # coulombs drawn, Ah
        self.energy_j = 0.0    # terminal energy delivered, J
        self.depleted = False
        self.reason = ''

    def step(self, p_elec: float, dt: float) -> StepResult:
        p = self.p
        e = float(p.ocv(self.soc))
        if self.depleted:
            return StepResult(0.0, e, e, self.soc, 0.0, True)
        i = float(current_from_power(p_elec, e, p.r_int_ohm))
        if not np.isfinite(i):
            self.depleted, self.reason = True, 'power infeasible (OCV^2 < 4 R P)'
            return StepResult(float('nan'), float('nan'), e, self.soc, float(p_elec), True)
        v = e - i * p.r_int_ohm
        self.soc -= i * dt / (3600.0 * p.capacity_ah)
        self.ah_out += i * dt / 3600.0
        self.energy_j += v * i * dt
        if v < p.v_cutoff:
            self.depleted, self.reason = True, f'terminal voltage {v:.2f} V < cutoff {p.v_cutoff} V'
        elif self.soc <= p.soc_min:
            self.depleted, self.reason = True, f'SoC {self.soc:.3f} <= soc_min {p.soc_min}'
        return StepResult(i, v, e, self.soc, float(p_elec), self.depleted)

    def step_mech(self, p_mech: float, dt: float) -> StepResult:
        p = self.p
        return self.step(float(electrical_power(p_mech, p.p_idle_w, p.eta_drive, p.regen_fraction)), dt)

    def run(self, p_elec: Sequence[float], dt) -> Dict[str, np.ndarray]:
        """Step through a power series. ``dt`` scalar or per-sample array (power held over each dt)."""
        p_elec = np.asarray(p_elec, dtype=float)
        dts = np.broadcast_to(np.asarray(dt, dtype=float), p_elec.shape)
        out = {k: np.empty(p_elec.shape) for k in ('current_a', 'voltage_v', 'ocv_v', 'soc')}
        out['depleted'] = np.zeros(p_elec.shape, dtype=bool)
        for k, (pk, dk) in enumerate(zip(p_elec, dts)):
            r = self.step(pk, dk)
            out['current_a'][k], out['voltage_v'][k], out['ocv_v'][k], out['soc'][k] = (
                r.current_a, r.voltage_v, r.ocv_v, r.soc)
            out['depleted'][k] = r.depleted
        return out


# ---------------------------------------------------------------------------------------------------------------
# Parameter sets. Sources are part of the data. Jackal values: results/20261006_battery_model/fit_results.json.
# Spec citations marked "via ELECTRICAL_MODEL.md" were collected in results/20261003_power_model/ELECTRICAL_MODEL.md
# (with URLs there) and were NOT re-checked against the documents in the 2026-10-06 session.
# ---------------------------------------------------------------------------------------------------------------
_FIT = 'fitted from results/20261006_battery_model/fit_battery_jackal.py on j100_0751 sessions s1 (2026-09-26) + s2 (2026-10-04)'

JACKAL_J100 = BatteryParams(
    name='jackal_j100',
    capacity_ah=12.8,
    # Linear OCV: slope = mean of the two sessions' coulomb-counted slopes (0.138, 0.313 V/Ah) = 0.2256 V/Ah over
    # 12.8 Ah, anchored at s1 start (BMS percentage 0.921 <-> 28.90 V). The absolute SoC anchor is NOT reliable:
    # this table maps s2's starting 26.54 V to SoC 0.10 while the BMS said 0.64 (RESULTS.md section 3).
    ocv_soc=(0.0, 1.0),
    ocv_v=(26.240, 29.128),
    r_int_ohm=0.0706,
    v_cutoff=24.0,
    p_idle_w=61.3,
    eta_drive=0.5,
    regen_fraction=0.0,
    soc_min=0.0,
    sources={
        'capacity_ah': 'device-reported (platform/bms/state design_capacity = 12.8 Ah, both sessions); NOT verified by '
                       'a discharge; conflicts with the 270 Wh brochure value (manufacturer spec via ELECTRICAL_MODEL.md)',
        'ocv_soc': 'PLACEHOLDER (absolute SoC axis unknown: anchor = BMS percentage, which is not coulomb-consistent)',
        'ocv_v': _FIT + ': slope 0.2256 V/Ah = mean of per-session coulomb-counted fits 0.138 (s1) / 0.313 (s2) - '
                 'the slope does NOT transfer between sessions (OCV is non-linear); anchor PLACEHOLDER',
        'r_int_ohm': _FIT + ': 1-Hz differenced V vs I (|dI| > 0.5 A), 0.0716 [0.069, 0.075] (s1) / 0.0695 '
                     '[0.067, 0.072] (s2) ohm; mean used',
        'v_cutoff': 'manufacturer spec (jackal_base jackal_diagnostic_updater.cpp low-voltage WARNING 24 V, via '
                    'ELECTRICAL_MODEL.md; critical 20 V) - a warning level, not a measured BMS cutoff',
        'p_idle_w': _FIT + ': parked windows, 62.57 W (s1) / 60.09 W (s2); mean used. Rest-of-robot load rises '
                    '~3-12 W while driving (not modelled)',
        'eta_drive': 'PLACEHOLDER (weak estimate 0.41 / 0.60 for an assumed mass 17 / 25 kg, pass-bootstrap range '
                     '0.30-0.72, from the s2 grass up/down-slope regression; RESULTS.md section 5)',
        'regen_fraction': 'model default 0; consistent with data: driver bridge current never < 0 in s1 or s2',
        'soc_min': 'PLACEHOLDER (no usable-SoC floor known)',
    },
)

HUSKY_A200 = BatteryParams(
    name='husky_a200',
    capacity_ah=20.0,
    ocv_soc=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
    ocv_v=(22.62, 23.02, 23.32, 23.68, 23.96, 24.24, 24.48, 24.72, 24.92, 25.16, 25.40),
    r_int_ohm=0.030,
    v_cutoff=19.0,
    p_idle_w=60.0,
    eta_drive=0.5,
    sources={
        'capacity_ah': 'manufacturer spec (Clearpath Husky A200 user manual: 20 Ah @ 24 V sealed lead-acid; '
                       're-checked at docs.clearpathrobotics.com 2026-10-14)',
        'ocv_soc': 'PLACEHOLDER (generic rested sealed-lead-acid table, 2 x 12 V blocks; not a Husky measurement)',
        'ocv_v': 'PLACEHOLDER (generic rested sealed-lead-acid table: 12.70 V full ... 11.31 V empty per 12 V block, '
                 'doubled; not a Husky measurement)',
        'r_int_ohm': 'PLACEHOLDER (28-32 mOhm only if the pack is 2 x PS-12180-class cells; pack identity unconfirmed)',
        'v_cutoff': 'manufacturer spec (husky_diagnostics.cpp under-voltage warning 19 V, error 18 V; via '
                    'ELECTRICAL_MODEL.md)',
        'p_idle_w': 'derived from manufacturer spec (A200 manual: 8 h standby; 20 Ah x 24 V / 8 h = 60 W, an upper bound '
                    'from nominal capacity; payload-dependent)',
        'eta_drive': 'PLACEHOLDER (unknown; manual gives only motor current 10.7 A continuous and 3 h average runtime)',
        'regen_fraction': 'model default 0 (PLACEHOLDER: no Husky regeneration data)',
        'soc_min': 'PLACEHOLDER (lead-acid usable depth not specified here)',
    },
)

WARTHOG = BatteryParams(
    name='warthog',
    capacity_ah=105.0,
    ocv_soc=(0.0, 1.0),
    ocv_v=(46.0, 51.2),
    r_int_ohm=0.020,
    v_cutoff=42.0,
    p_idle_w=100.0,
    eta_drive=0.5,
    sources={
        'capacity_ah': 'manufacturer spec (Warthog user manual: 48 V AGM lead-acid 105 Ah, LiFePO4 option; via '
                       'ELECTRICAL_MODEL.md)',
        'ocv_soc': 'PLACEHOLDER (no OCV curve)',
        'ocv_v': 'PLACEHOLDER (generic 48 V lead-acid range, not a Warthog measurement)',
        'r_int_ohm': 'PLACEHOLDER (unknown)',
        'v_cutoff': 'PLACEHOLDER (unknown)',
        'p_idle_w': 'PLACEHOLDER (unknown, payload-dependent)',
        'eta_drive': 'PLACEHOLDER (unknown; Norlab Warthog does regenerate, so regen_fraction may be > 0)',
        'regen_fraction': 'model default 0 (PLACEHOLDER: Warthog regeneration exists but is not quantified)',
        'soc_min': 'PLACEHOLDER (unknown)',
    },
)

PARAM_SETS = {p.name: p for p in (JACKAL_J100, HUSKY_A200, WARTHOG)}


def get_params(name: str) -> BatteryParams:
    try:
        return PARAM_SETS[name]
    except KeyError:
        raise KeyError(f'unknown robot {name!r}; known: {sorted(PARAM_SETS)}') from None
