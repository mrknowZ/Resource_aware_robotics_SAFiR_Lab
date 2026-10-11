# C4 energy telemetry audit — REAL Jackal j100_0751, sessions 1–3 (2026-10-11)

Script: `scripts/field/energy_audit.py` (rules fixed in the code before running). Raw numbers: `energy_audit.json`.

**Verdict: PARTIAL.** Relative energy is supported; the absolute battery-energy scale is NOT validated.

| Check | Result | Meaning |
|---|---|---|
| C1 MCU current decomposition | pass (residual 0) | The total current is the sum of the channels, so this check is not independent |
| C2 MCU vs BMS current | identical | Same sensor; the BMS current is not an independent measurement |
| C3 ∫I dt vs BMS charge drop | **FAIL**: integrated Ah is 2.1–3.4× the BMS charge drop in every recording | Either the BMS charge estimator or the current scale is wrong; the data cannot tell which |
| C4 pack internal resistance | pass: 0.069–0.080 Ω, consistent across 4 recordings | Voltage sag follows current like a real pack |
| C5 motor-driver vs MCU drive power (moving) | FAIL on the preregistered rule (1 Hz correlation 0.36–0.43 < 0.7) | **Means agree within 3 %** (34.8/34.3, 60.2/62.2, 49.4/50.0, 62.2/58.6 W). The low correlation comes from comparing an instantaneous 1 Hz sample with a 50 Hz mean; the rule was badly chosen, and the verdict is kept as preregistered |
| C6 plausibility | pass | Idle 56–59 W; driving 93–114 W at 0.54 m/s; no negative power |

**Energy per metre at 0.54 m/s** (session medians; total / idle-corrected):
- s1 (asphalt): 173 / 64 J/m.
- s2 (grass): 209 / 99 J/m.
- s3 R1 (mixed): 184 / 79 J/m.
- s3 R2 (grass): 212 / 107 J/m.

**Use:**
- Motor and drive energy comparisons between surfaces and routes are supported, because two sensors agree.
- Absolute battery Wh claims are NOT supported.

**To validate (human, session 4):**
- note the BMS percentage and battery voltage at full charge, at the session start and at the end;
- or measure the recharge energy with a wall Wh meter;
- or clamp-meter the battery current at idle (expected ≈ 2.2–2.4 A) and while driving.
