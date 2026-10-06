# Pre-registration: physics validation of a simulated Husky power signal (2026-10-04)

Folder `results/20261003_power_model/` · author: Power-validation-designer · **SIMULATION ONLY** (HERCULES /
Cosys-AirSim, UE 5.4, RuralAustralia_Example_01, Chaos CPHusky). Nothing was driven while writing this. The
simulator was busy recording, and only one agent may drive it. No signal exists yet. Every number below about the
vehicle comes from `SIM_SIGNALS.md` (a source and asset reading, **not runtime-verified**) or from the fixture code
test (§8), which is synthetic.

**Why this exists.** The paper's Mp (∫ I·V at the battery of a Warthog, `ELECTRICAL_MODEL.md` §1) cannot be
measured in the simulator. The stand-in Mp_sim (throttle × speed) turned out to be a controller signal: prior throttle
predicts it far better than images (`results/20261002_paper_completion/FINAL_REPORT.md` §2). Any new "physical" power
signal has to show that it reflects **physics** (mass, slope, acceleration, terrain dissipation) and **not** the
controller or our assumptions. Only then may it stand in for Mp. The tests, thresholds and decision rule below are
fixed **before** any data exist (AGENTS.md research integrity). They may be changed only by a dated amendment in §9,
written before the data it affects are read.

## 1. What the simulator is believed to do, and what that means for the design

From `SIM_SIGNALS.md` (source reading; route B in §6 verifies it at runtime before the first drive):

| Fact | Consequence for the tests |
|---|---|
| Chassis mass **500 kg** (a real Husky is ≈ 50 kg) | Every test uses the **simulated** mass, read at runtime and logged in `power_info.json`. A 6.5° climb at 0.85 m/s needs ≈ 470 W. |
| Engine limit 500 rpm = **speed governor ≈ 0.85 m/s**. Torque is cut to 0 at the limit, and there is no brake | Fixed-throttle drives on flat or uphill ground run at the governor, which removes the speed confound. **Downhill drives run away** (no brake, no rolling resistance), so the slope test uses uphill drives at several grades. Downhill appears only as a braked drive. |
| Throttle is **squared** before the engine. Wheel force = torque / r, capped by grip (≈ 1.7 kN per rear wheel); excess torque spins the wheel | Shaft power Σ τ·ω includes wheel-spin loss above the grip limit (throttle ≈ 0.13–0.17), and that loss depends on the throttle. → **Fixed open-loop throttle** for every primary test. The primary throttle stays below the grip limit (§6). The throttle-invariance test T4a looks for the spin artefact. |
| **No rolling resistance** in Chaos | On smooth flat ground the dissipation is ≈ 0. Every terrain or throttle effect is therefore measured in N and as a grade equivalent (Δ / m g), never relative to the smooth-ground value (≈ 0). The plausibility check of the closure test allows C_rr ≈ 0. |
| Steering is a **yaw torque on the chassis** (TorqueControl), not a difference in wheel torque | Turning should cost **no** wheel energy. T5 checks this model limit (expected outcome LIMIT_CONFIRMED). It is not a test of skid-steer physics, and nothing is ever "corrected" for it. |
| Rear-wheel drive only (front τ = 0) | All four wheels are logged anyway. The analysis sums all of them. |
| Physics substeps ≤ 10 ms. Game code sees only the last substep of each frame. The governor switches the torque on and off at substep rate | Energy must come from **counters integrated in the plugin** (§2), not from samples. A game-thread accumulator may alias the on/off pulses, so T7 (frame-rate invariance) checks this. The fixture test reproduces the failure (§8). |

## 2. Signal interface (what the stage-2 logger must write)

Per capture, next to the existing `Husky1/control.txt` and `Husky1/pose_world_frame.txt`:

`Husky1/power.txt`: a whitespace table whose first line is a `#` header naming the columns. One row per log tick
(≥ 20 Hz of genuine updates).
- **Required:**
  - `t`: s, same clock and origin as `control.txt`.
  - `tau_fl tau_fr tau_rl tau_rr`: N·m, Chaos `DriveTorque`; + = forward; brake not included.
  - `w_fl w_fr w_rl w_rr`: rad/s, wheel angular velocity.
  - `E_fl E_fr E_rl E_rr`: J, **cumulative** ∫ τ·ω dt per wheel, integrated **every tick inside the plugin**, 0 at
    logger start.
  - `P_mech`: W, Σ τ·ω at the tick.
- **Optional:**
  - `E_brake` (or `brake_fl..rr`).
  - `E_trac_est` / `P_trac_est`: the traction estimate of `SIM_SIGNALS.md` §5 C1.
  - `E_elec` / `P_elec`: the `ELECTRICAL_MODEL.md` output.
  - `tau_yaw_ctrl`, `wz`.
  - `load_*`, `slip_*`, `contact_*`, `engine_rpm`, `gear`, `fps`.

`Husky1/power_info.json`: `domain` ("sim"), `mass_kg` (**runtime** value), `mass_source`, `wheel_radius_m`,
`wheel_inertia_kgm2` (list, or `[]` with the reason; Chaos resets ω every step), `reflected_inertia_kg`,
`gravity_m_s2`, `governor_speed_m_s` (from the runtime MaxRPM, gear, final ratio and r), `signal_source`, `rate_hz`.
The exact reading is in the docstring of `validation/analyze_power_validation.py`. If the implementer puts the
counters into `control.txt` instead (SIM_SIGNALS C1), a small converter must write this `power.txt`. The analysis
does not change.

**Signals tested:**
- `P_mech` (shaft power) is the primary signal.
- `P_trac_est` and `P_elec`, if logged, are run through the **same** tests and thresholds. They are pre-registered
  here as secondary signals, not picked after the fact.
- `ELECTRICAL_MODEL.md` §4 shows that on straight constant-speed drives the electrical model mostly rescales P_mech.
  It cannot rescue a P_mech that fails.

## 3. Sites (chosen from existing data, offline)

**Slopes.** `validation/find_slopes.py` searched the survey depth of every `experiments/*survey*` (Depth 256×144,
90° FOV) for corridors 16 m × 2 m with these properties:
- no point raised more than 0.2 m;
- line-fit residual ≤ 0.06 m;
- change of grade along the corridor ≤ 0.03;
- slope ≥ 3°.

It then checked each corridor in every other survey that covers it. Results: `validation/slope_sites/`. Chosen (session NED, m):

| Site | Uphill start → end (heading) | Slope: this survey / other surveys / collision grid | Why |
|---|---|---|---|
| **C2** | (−94.54, 110.36) → (−79.08, 114.50) (15°) | 6.19° / 6.2°, 5.8° (S150, SE) / **6.48°** (Track C collision grid, 13.5 m covered) | steepest site confirmed on the surface the Husky drives on |
| **C1** | (−71.88, 81.71) → (−67.74, 97.16) (75°) | 7.54° / 6.54°, 7.2° / not covered | replication site, steepest, ≈ 30 m from C2 |
| **C4** | (−85.54, 105.36) → (−70.08, 109.50) (15°) | 4.37° / 4.38°, 4.06° / 4.60° (half covered) | second grade at Location C; smoothest (RMS 0.03 m) |
| spare | B (32.1, 83.2) → (32.1, 99.2) (90°), 6.8° / 6.76° (E150) | | if C1 is blocked |

All sites lie at Location C (Track C was driven there at 20 m drone height) or B. The **analysis uses the slope
measured from the Husky's own poses**, so the survey slopes only need to be roughly right. The Track C ground grid
(`results/20261002_second_location/track_C/ground_grid_collision.npz`) adds an independent check of C2 and C4 against
the collision surface. **Flat and turning ground:** bare Track D site "D0" (N −296…−284, E 65…96), plane tilt 0.62°,
bumps 0.01 m (`results/20261002_third_location/ground_slope.json`), driven **before** the track's props are spawned.
**Terrain:** Track D (seed 3) and Track C (seed 2), rebuilt from their records with the objects checked identical,
as in the E5 wrappers.

## 4. Tests and pre-registered thresholds

Shared definitions:
- Energy over [t0, t1] is the difference of the cumulative counters.
- D = E_in − ΔKE − ΔPE, with ΔKE = ½ m_eff Δv² and ΔPE = m g Δh (Δh from `pose_world_frame.txt`).
- F_res = (D − E_brake) / distance.
- "Steady part" = from 0.5 m after the start-up acceleration (at least from 2 m) to 1 m before the end.
- CIs: 95 % cluster bootstrap by drive, 5000 resamples, seed 0.
- **Primary throttle P = 0.15** (§6). Higher levels: 0.3, 0.6.

**Gates per capture.** A capture that fails is excluded and listed, never repaired.
- P_mech = Σ τ·ω within max(1 %, 0.5 W) on ≥ 99 % of rows.
- Genuine log rate ≥ 20 Hz; no gap > 0.25 s while moving; the power log covers ≥ 95 % of the control log.
- Pose-derived / reported speed between 0.90 and 1.10 (kinematics-corruption guard).
- Mass and its source present.
- Diagnostic only: counter energy vs the trapezoid of sampled P_mech (a measure of aliasing).

| Test | Drives | Measure | **PASS** if | Why it matters |
|---|---|---|---|---|
| **T0 parked** | 1 × 30 s at throttle 0 | mean P, p95 \|P\|, counter drift | \|mean\| ≤ max(1 W, 2 % of flat driving power); p95 ≤ max(2 W, 5 %); drift ≤ 1 W | A signal must be zero when nothing moves (offsets, sign errors). |
| **T1 slope** | uphill at P: C2 ×3, C1 ×3, C4 ×2, plus flat D0 at P | regression (E_in − E_brake − ΔKE)/dist = F0 + m_g·g·sinθ, over all grades | \|m_g/m_sim − 1\| ≤ 0.15. If the 95 % CI is not inside [0.70, 1.30], or a replication site is missing → INCONCLUSIVE. Each of C2 and C1: (y − F0)/(g sinθ) within 20 % of m_sim. Drives whose steady speed is > 0.2 m/s from the governed speed are excluded (other regime) | The core physics check. Climbing work m g v sinθ is known exactly, so the signal must carry it with the simulated mass. 15 % allows for spin and slip losses; at 6.5° the climb is ≈ 555 N, so 15 % = 83 N. |
| **T2 acceleration** | start from rest of every fixed-throttle flat drive (P, 0.3, 0.6; east and west) | m_a = 2 (E_phase − F_ss·dist − ΔPE) / Δv² over [first motion − 0.2 s, reach 0.95 v_ss + 0.5 s] | median m_a/m_eff per throttle level within [0.80, 1.25] (upper 1.40 if wheel inertia is not reported); every drive within [0.60, 1.60]; Δv² ≥ 0.16; run-away drives excluded | Kinetic energy must be paid for. Spin losses during the start would show up as a ratio > 1 at high throttle. |
| **T3 terrain** | Track D: 6 lanes at P. Track C: 6 lanes at P | per drive ΔF = F_res(coarse) − F_res(smooth), and the same for fine; strips shrunk 1 m at both ends | coarse ΔF > 0 with CI lower bound > 0, at Track D. **Replicated** if Track C passes too. Reported: ΔF in N, as a grade equivalent, fine gravel, strip speeds; "negligible" if \|ΔF\| < 0.005 m g (≈ 25 N) | Without a terrain effect an Mp map has nothing to predict. Since rolling resistance is absent, the only terrain cost is the energy of contacts and suspension. Failing is a valid finding: "the simulator's terrain costs no energy". |
| **T4a throttle invariance** | Track D: same lanes at P (×6), 0.3 (×4), 0.6 (×4); slope C2 at P and 0.6 (×2) | fit F_res = a(track, surface) + β·thr² over the fixed drives; throttle effect β(0.6² − P²) divided by the coarse − smooth terrain effect; slope part: (y at 0.6 − y at P) / (m g sinθ) | \|throttle effect / terrain effect\| ≤ 0.25, with CI inside ±0.50 (else INCONCLUSIVE); slope part ≤ 0.10 | The physical cost of a strip does not depend on how hard the pedal is pressed. A throttle dependence means spin loss, i.e. the controller is leaking into the label. |
| **T4b prior throttle** | all fixed terrain drives (D + C) | 1.5 m windows; leave-one-drive-out OLS; *terrain* model = location + surface + grade, *throttle* model = location + mean throttle of the 5 s before the window; target = window energy | RMSE(terrain) < RMSE(throttle), with the paired-bootstrap CI of the difference < 0 | The test that sank Mp_sim, run again on the new signal. Diagnostics: the same on the PI drives (current capture protocol); Mp_sim through both models; R²(signal, Mp_sim). |
| **T5 turning** (model-limit check) | circles R 3 m, 6 m, cw / ccw, ×2, at P, on D0 | ΔF = F_res(turn) − F_res(straight, flat at P) | Not pass/fail. **LIMIT_CONFIRMED** if no radius has CI lower bound > 0 together with \|ΔF\| ≥ 0.005 m g; **PRESENT** if every radius does; MIXED otherwise | `SIM_SIGNALS.md` predicts zero (steering is a yaw torque). PRESENT would contradict the source reading, so investigate before any use. Every report must state that turning cost is absent. |
| **T6 energy closure** | every non-turn drive, 5 m segments | D ≥ −tol, tol = 5 % of (\|E_in\| + \|ΔPE\| + \|ΔKE\| + E_brake); C_rr-equivalent = D/(m g dist) on flat smooth ground | ≥ 95 % of segments satisfy it and none is below −3 tol; median C_rr-equivalent within [−0.005, 0.5] | No energy may appear from nowhere, and a units, mass or sign error shows here. C_rr ≈ 0 is expected (no rolling resistance). |
| **T7 frame rate** | Track D lanes 1–2 again at P with `t.MaxFPS 40` | energy per metre per strip, capped vs uncapped, divided by the uncapped coarse energy per metre | max \|difference\| ≤ 0.10 | A per-frame accumulator aliases the governor's torque pulses. The fixture test shows the failure (§8). If T7 fails, integrate per physics substep (SIM_SIGNALS route C3). |

**Decision rule (pre-registered).**
- *physics-consistent* = T0, T1, T2, T6, T7 all PASS.
- *controller-independent* = T4a and T4b PASS. Both are judged against the terrain effect, so a terrain-blind signal
  cannot pass them.
- *validated* = both.
- *usable as Mp for terrain maps* = validated **and** T3 PASS (Track D). "Replicated" needs Track C as well.
- T5 is always reported as a model limit.
- An INCONCLUSIVE result is never counted as a PASS.
- If the primary signal fails, the secondary signals (§2) are judged by the same rule. A failure is a finding to
  report, not a reason to adjust thresholds or to synthesize, fill or correct data (AGENTS.md rules 1, 2, 6).

**Pre-registered expectations (to be scored unedited):**
1. T5 → LIMIT_CONFIRMED.
2. T1 passes for P_mech at throttle 0.15 (no spin).
3. T4a: P_mech shows a measurable throttle effect from wheel spin at 0.3 and 0.6. Whether it stays under 0.25 of the
   terrain effect is uncertain. P_trac_est should not show it.
4. T7 fails if the counters are a game-thread accumulator (C1) and passes if they are integrated per substep (C3).
5. T3: coarse > smooth at Track D (the rocks are felt strongly in Mz). Its size in energy is unknown.

## 5. Capture plan (scripts in `validation/`; dry run by default, `--go` to drive)

| Session | Script | Drives |
|---|---|---|
| 1, bare ground (fresh sim, after route B) | `session1_bare.sh` | T0 ×1; T1 uphill at P: C2 ×3, C1 ×3, C4 ×2; C2 at 0.6 ×2; C4 braked downhill ×2 (closure only, needs brake work logged); flat D0 at P / 0.3 / 0.6 east and west ×6; PI flat ×2; turns ×8 → **29** |
| 2, Track D rebuilt | `session2_track.sh D` | at P ×6, at 0.3 ×4, at 0.6 ×4, PI ×4, `t.MaxFPS 40` at P ×2 → **20** |
| 3, Track C rebuilt | `session2_track.sh C` | at P ×6 → **6** |
| offline | `run_analysis.sh OUT manifests…` | all tests on P_mech, plus P_trac_est and P_elec if present |

The wrappers build on `scripts/tt_capture_run.py`:
- placement with `Rig.place`;
- path mode with the plans in `validation/plans/` (`make_plans.py`; lookahead 1.5 m and steer kp 3.0 were checked
  offline: no jumps across the lap overlap of a circle);
- `--fixed-throttle` throughout;
- an **empty layout** for bare-ground drives, so `route.json` never claims strips that are not spawned.

The wrappers also enforce the following:
- they refuse to drive unless the power logger exists, `GPU_HOLD` is present, the simulator answers, and no other
  driver runs;
- they wait for the IMU render rate before each drive;
- they retry a drive once if nothing was driven;
- they append every capture to `runs/<stamp>_<session>/manifest.jsonl`.

After each session: restart the drone follower (project rule). The `t.MaxFPS 0` restore assumes an uncapped
default (UE default; not verified).

## 6. Before the first drive (route B, read-only, ≈ 10 min) — and the only allowed amendment

1. Read the runtime parameters with the `GetAll` commands of `SIM_SIGNALS.md` §5 B: mass, MaxRPM, MaxTorque and
   curve, gear and final ratio, differential, wheel radius, friction multiplier, TorqueControl.
2. Write them into `power_info.json` (mass, `governor_speed_m_s`).
3. **Primary-throttle rule.** P = the largest of {0.10, 0.15, 0.20} such that
   - the commanded rear force, thr² × T_engine × gear × final / r, is ≤ 0.8 × the rear grip (load × μ × multiplier),
     **and**
   - it is ≥ 2 × m g sin 7.5° (it climbs every site without spin).

   The default is 0.15: it meets both under the asset torque curve (2.5 kN vs 3.4 kN grip, ≥ 1.3 kN needed). If
   another value results, record it in §9 before driving, and run with `PV_PRIMARY=<value>` and
   `--primary-throttle <value>`. If no level qualifies, record that the shaft signal cannot be tested without spin.
   The design then runs as planned and T4a decides.

## 7. Estimated simulator time

The cadence is measured on Track D (one 31 m lane ≈ 70–75 s including placement and checks; the
`experiments/20261002_02*_ttd_run*` time stamps). 16 m slope drive + placement ≈ 55 s; R 3 m circle (28 m) ≈ 65 s;
R 6 m circle (57 m) ≈ 100 s; each long move between locations (≈ 140–200 m) ≈ 3 min.

| Block | Time |
|---|---|
| Session 1: sim start ≈ 5 min, route B ≈ 10 min, parked 1.5 min, slopes 12 × 55 s ≈ 11 min, flat 8 × 75 s ≈ 10 min, turns ≈ 11 min, 2 long moves ≈ 6 min | ≈ 55 min |
| Session 2 (Track D): rebuild ≈ 2 min, 20 × 75 s | ≈ 27 min |
| Session 3 (Track C): move ≈ 3 min, rebuild ≈ 2 min, 6 × 80 s | ≈ 13 min |
| **Total** (55 drives) | **≈ 1 h 35 min**; **≈ 2 h** with render-rate waits and ≈ 25 % retries (stalls on rock, placement failures) |

Not included: the plugin change and rebuild (the simulator must be stopped) and the UE 5.4 re-verification it
requires (`SIM_SIGNALS.md` §5 C1). A stall at P on coarse rock ends a drive only at the time limit (`--stuck-s` acts
only above throttle 0.3). If more than one third of the Track D drives at P stall on coarse rock, T3 at P is
INCONCLUSIVE and the stall rate is reported as a result.

## 8. Code test on labelled fixtures (synthetic; not a result)

`validation/make_fixture.py` writes fake captures stamped `domain: "fixture"`. The same 53-capture plan is used, with
a vehicle that imitates §1 (500 kg, governor, throttle², grip, no rolling resistance, zero turn cost; terrain
dissipation invented). `analyze_power_validation.py` refuses them without `--allow-fixture`. Reports are in
`validation/fixture_reports/` (`run_analysis.sh --selftest`):

| Fixture variant | T0 | T1 | T2 | T3 | T4a | T4b | T5 | T6 | T7 | Decision |
|---|---|---|---|---|---|---|---|---|---|---|
| physical, counters per physics step | P | P (m 1.01) | P | P | P | P | LIMIT | P | P | usable |
| physical, counters per frame (C1-like) | P | P | P | P | P | P | LIMIT | P | **F** | not physics-consistent |
| spin artefact (commanded τ × spinning ω) | P | P | P | P | **F** | **F** | LIMIT | P | P | not controller-independent |
| no terrain dissipation | P | P | P | **F** | **F** | P | LIMIT | P | P | not terrain-sensitive |
| controller artefact (lagged throttle × v) | P | **F** (m 0.02) | **F** | **F** | **F** | **F** | LIMIT | **F** | P | rejected |

Each artefact is caught by at least one test, and the ideal signal passes all of them. This checks the code and the
power of the tests, not the simulator.

Two design faults that the fixtures exposed were fixed **before** any data existed:
- The within-site up/down slope design is not identifiable when downhill drives run away. Hence uphill-only drives at
  several grades.
- A median speed reference can split two regimes. Hence the governed speed (runtime, or else uphill drives).

## 9. Amendments (dated, before the data they affect)

- *(none yet)*

## Files

`validation/analyze_power_validation.py` (tests; numpy only), `validation/make_fixture.py`, `validation/fixture_reports/`,
`validation/find_slopes.py`, `validation/slope_sites/`, `validation/make_plans.py`, `validation/plans/`,
`validation/common.sh`, `validation/session1_bare.sh`, `validation/session2_track.sh`, `validation/run_analysis.sh`,
`validation/README.md`.

**Amendment 2026-10-06 02:35 UTC (before any validation drive; no data read):** implementation wiring only. The
capture wrappers (`validation/common.sh`, `session1_bare.sh`) now pass `--log-wheel-energy` to every drive and run
`validation/wheel_energy_to_power.py` on each capture, to write the `power.txt` / `power_info.json` interface of §2
(the converter route §2 anticipated). The preflight now checks for this logger instead of a `power.txt` string. Tests,
thresholds, sites, throttles and the decision rule are unchanged.

**Amendment 2026-10-06 07:15 UTC (after session 1 drove; before any test was run on its data):** at the primary
throttle 0.15, the replication site C1 (7.5°) stalls (3.4 m in 59 s, 0.06 m/s, all 3 drives). C4 (4.4°) crawls at
0.20 m/s (both drives). Under the T1 exclusion rule (steady speed > 0.2 m/s below the governor) both sites drop out,
so only C2 (6.2°, 0.74 m/s mean) and flat D0 remain. Per §3, the spare site **B** (6.8°) replaces C1 as the
replication site: 3 uphill drives at the primary throttle, in a separate short session, with the same wrapper and
logging. If B also stalls, T1 is reported INCONCLUSIVE (replication missing), as the plan already says. Disclosure:
before this amendment I looked informally at three numbers, not the T1 statistic: C2 drive 1 energy (1,696 J) against
m·g·Δh (8,056 J); the C2 drive 3 torque duty cycle; and the start-up energy of flat drive 1 (237 J against 190 J for
½·m·v² at 500 kg). Thresholds, tests and the decision rule are unchanged.

**Amendment 2026-10-06 12:30 UTC (new signals, before any data with them exist).** The first validation (RESULTS in
`validation_results/RESULTS.md`) rejected the per-game-tick counters: T7 frame rate, T1 slope 18 %, T6 closure, and
T2/T4 spin at high throttle. The plugin now also integrates per PHYSICS SUBSTEP (HERCULES54 branch substep-energy,
ce52a62e; `results/20261006_substep_energy/`). Two new signals are pre-registered here, with the **same tests, thresholds
and decision rule** (§4), on new captures driven by the same wrappers:
- **Primary `P_shaft_ss`:** Σ_i DriveTorque_i·ω_i, integrated every substep (counters `Ess_*`). It is the direct successor
  of P_mech.
- **Secondary `P_trac_ss`:** Σ_i Fx_friction_i·road_speed_i, integrated every substep (counters `Etr_*`). This is the
  work the tyres do on the chassis, so wheel-spin work is excluded.

Expectations, written now and to be scored unedited:
1. T7 passes for both (no frame-rate aliasing per substep).
2. T1 passes for both at throttle 0.15 (|m_g / m_sim − 1| ≤ 0.15).
3. P_shaft_ss still fails T2 / T4a at throttles 0.3 and 0.6 (Chaos wheel-spin work); P_trac_ss passes T2 and T4a.
4. T3 coarse > smooth holds for both.
5. T5 stays LIMIT_CONFIRMED.

Only a live logging check (a counter that runs while parked; not a test statistic) was looked at before this amendment.
