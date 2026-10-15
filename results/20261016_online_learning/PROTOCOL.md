# Online learning — protocol (written 2026-10-15, BEFORE the comparison missions)

**Domain:** SIMULATION (HERCULES UE 5.4, Lake_Showcase, simulated Husky). Energy is MODELLED (Husky A200 battery
model applied to the real driven motion). Plan: `docs/plans/ONLINE_LEARNING_PLAN_2026-10-15.md`.

- **Explorer:** B4, energy allowance 40 kJ, speed 0.7 m/s, `--area all`, up to 25 legs, then drive home.
- **Starts** (teleported with `--place-ne`, heading 0), one per survey photo:

  | Start | Point (N, E) |
  |---|---|
  | east | (−0.1, 100.0) |
  | centre | (−4.8, 15.8), the L8 start |
  | west | (−0.1, −100.0) |
- **Conditions, each start run twice and alternated** (OFF then ON):
  - **OFF:** fixed model.
  - **ON:** `--learn` from a fresh prior; no state carried between missions.
- **Commands:**
  ```
  rae explore --policy B4 --budget-kj 40 --place-ne N E --tag offS --hold-s 1
  rae explore --policy B4 --budget-kj 40 --place-ne N E --learn --tag onS --hold-s 1
  ```
- **Metrics:**
  - absolute % error of the prediction used for each leg, for T and E (`legs.csv`, `err_*_used_pct`), by leg number;
  - mean absolute error over legs 1–2 and over legs 5+;
  - returned home within the allowance (≤ 3 m);
  - water cells on the track;
  - stuck legs (counted, excluded from errors and from learning);
  - energy left at home vs the planned 10 % reserve.
- **Success:** pooled over the three starts, ON's mean absolute E error over legs 5+ < OFF's, and the same for T, with
  no loss of safety: ON returns whenever OFF does, and has 0 water cells.
- **Honest reading:** the two conditions choose different paths after leg 1, so later legs are not identical between
  OFF and ON. The comparison is of prediction error on the legs each actually drove. Report each start separately as
  well as pooled.
