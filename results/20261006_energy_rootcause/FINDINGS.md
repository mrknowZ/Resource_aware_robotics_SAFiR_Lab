# Energy root cause — findings (2026-10-06; written by the coordinator from the agent's WORKLOG and report)

**What happened:** the substep wheel-energy signals failed T1/T2/T6/T7 (`results/20261006_sprint/ENERGY_VERDICT.md`).
**Why (high confidence for T1/T6):** Chaos suspension slope blending (UE 5.4 `PBDSuspensionConstraints.cpp:384-401`)
makes the suspension carry most of the along-slope gravity below 4.47 m/s; wheels do ≈ v/4.47 of the work — predicted
0.192–0.194 vs measured 0.187–0.194 uphill (0.86 m/s, 7 drives), 0.150 vs 0.142–0.157 downhill (0.67 m/s, 2 drives).
All 23 hard T6 violations of P_trac_ss are climbing segments. T2 (traction): passes 0.965–1.090 without the
double-counted E_brake term. Shaft signal: non-physical above throttle 0.15 (48× / 183× kinetic gain). T7 (medium
confidence): physics dt varies with frame rate (6.2–8.3 ms); same-condition spread is as large as the effect.
**How found:** `analyze_rootcause.py` → `rootcause_numbers.json`, `t6_t7_breakdown.txt`; source lines cited above.
**Proposed fix:** SlopeThreshold=1.01, fixed physics dt, P_trac with E_brake=0; fresh pre-registered T0–T7 validation.
**Not established:** speed sweep on one slope; frame-rate effect size. Existing captures remain failed evidence.
Details: `WORKLOG.md`.
