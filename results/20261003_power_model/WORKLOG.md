# Battery / current (paper Mp = ∫ I·V) in the simulator — 2026-10-03

Folder: `results/20261003_power_model/`. SIMULATION ONLY. Why: Mp could not be measured (no motor/battery model); the
stand-in Mp_sim = throttle × speed is controller-dominated (`results/20261002_paper_completion/FINAL_REPORT.md`).
**Integrity rule for this work:** power must be computed from simulator-physics quantities (wheel/motor torque and
speed) through a sourced electrical model — never from terrain labels or hand-set per-surface coefficients (circular).

## Stage 1 — parallel agents (started 21:41 UTC at the user's request)
- **Power-sim-researcher** (read-only): which torque/speed signals the plugin / UE 5.4 Chaos physics compute and how to
  read them (existing RPC, runtime query, or a plugin change + rebuild) → `SIM_SIGNALS.md`.
- **Power-model-researcher** (read-only, web): the paper's exact Mp definition; Husky/Jackal motor + battery specs;
  electrical model τ, ω → I, V with sourced parameters → `ELECTRICAL_MODEL.md`.
- **Power-validation-designer**: pre-registered physics tests (slope m·g·v·sinθ, acceleration, terrain, controller
  independence, turning, energy closure) + scripts tested on labelled fixture data → `VALIDATION_PLAN.md`, `validation/`.
## Stage 2 (after stage 1): implementer (chosen route) + reviewer; simulator work only after the E5 recordings.
