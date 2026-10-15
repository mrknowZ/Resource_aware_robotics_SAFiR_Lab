"""Online learning of the explorer's prediction model from its own driven legs (SIMULATION; plan L1, 2026-10-15).

Learned, per surface s (all explainable numbers):
  k_T[s]  time factor:   measured leg time   ~ sum_s k_T[s] * predicted_time_s
  k_E[s]  energy factor: measured leg energy ~ sum_s k_E[s] * predicted_energy_s
  mz[s]   vibration per 2.5 m (mean of measured Mz), starting from the Lake table
k_T and k_E: ridge regression over all legs so far, pulled towards 1.0 (the unlearned model) with a prior worth
`n0` average legs of each surface, so one leg cannot swing the model and surfaces separate once legs with different surface mixes
exist. mz: a Bayesian mean with the table value worth `n0_mz` segments. The risk gate, score weights and reserve are
never learned. Measured energy is the battery MODEL applied to the real driven motion (see the plan's honest limit).
"""
import json
from pathlib import Path

import numpy as np

DEFAULT_MZ = {"grass": 0.0176, "sand": 0.0258}


class OnlineModel:
    def __init__(self, surfaces=("grass", "sand"), n0=3.0, n0_mz=6.0, mz0=None):
        self.surfaces = list(surfaces)
        self.n0, self.n0_mz = float(n0), float(n0_mz)
        self.mz0 = dict(mz0 or DEFAULT_MZ)
        self.rows = {"T": [], "E": []}          # each: (predicted per surface list, measured)
        self.mz_obs = {s: [] for s in self.surfaces}
        self.legs = 0

    # ---- learning ----
    def _vec(self, by, key):
        return [float(by.get(s, {}).get(key, 0.0)) for s in self.surfaces]

    def update(self, pred_by_surface, measured_T, measured_E, mz_segments=None):
        """pred_by_surface: planner's per-surface breakdown (UNcorrected) of the leg actually driven;
        mz_segments: [(surface, Mz)] measured on that leg."""
        self.rows["T"].append((self._vec(pred_by_surface, "T"), float(measured_T)))
        self.rows["E"].append((self._vec(pred_by_surface, "E"), float(measured_E)))
        for s, v in (mz_segments or []):
            if s in self.mz_obs and np.isfinite(v):
                self.mz_obs[s].append(float(v))
        self.legs += 1

    def factors(self, key):
        rows = self.rows[key]
        if not rows:
            return {s: 1.0 for s in self.surfaces}
        A = np.array([r[0] for r in rows]); y = np.array([r[1] for r in rows])
        # prior for each surface worth n0 average legs OF THAT SURFACE (a surface never driven keeps k = 1)
        lam = self.n0 * np.maximum((A ** 2).mean(0), 1e-12)
        k = np.linalg.solve(A.T @ A + np.diag(lam), A.T @ y + lam)
        return {s: float(v) for s, v in zip(self.surfaces, k)}

    def mz(self):
        return {s: (self.n0_mz * self.mz0.get(s, max(self.mz0.values())) + sum(o)) / (self.n0_mz + len(o))
                for s, o in self.mz_obs.items()}

    # ---- use ----
    def correct(self, o):
        """Return a copy of a planner outcome with T, E, V corrected by the learned per-surface estimates."""
        if o is None or "by_surface" not in o:
            return o
        kT, kE, mz = self.factors("T"), self.factors("E"), self.mz()
        c = dict(o)
        c["T_base"], c["E_base"], c["V_base"] = o["T"], o["E"], o["V"]
        c["T"] = sum(kT.get(s, 1.0) * b["T"] for s, b in o["by_surface"].items())
        c["E"] = sum(kE.get(s, 1.0) * b["E"] for s, b in o["by_surface"].items())
        c["V"] = sum(mz.get(s, max(mz.values())) * b["L"] / 2.5 for s, b in o["by_surface"].items())
        return c

    def summary(self):
        return {"legs": self.legs, "k_T": self.factors("T"), "k_E": self.factors("E"), "mz": self.mz(),
                "mz_segments": {s: len(v) for s, v in self.mz_obs.items()}}

    # ---- persistence ----
    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps({"surfaces": self.surfaces, "n0": self.n0, "n0_mz": self.n0_mz, "mz0": self.mz0,
                                          "rows": self.rows, "mz_obs": self.mz_obs, "legs": self.legs,
                                          "summary": self.summary()}, indent=1))

    @classmethod
    def load(cls, path):
        d = json.loads(Path(path).read_text())
        m = cls(d["surfaces"], d["n0"], d["n0_mz"], d["mz0"])
        m.rows = {k: [(list(a), float(b)) for a, b in v] for k, v in d["rows"].items()}
        m.mz_obs, m.legs = d["mz_obs"], d["legs"]
        return m
