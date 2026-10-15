"""OnlineModel on SYNTHETIC legs (explicitly synthetic numbers; code tests only, not results)."""
import numpy as np

from ml.exploration.online import OnlineModel


def leg(gT, sT, gE, sE):
    return {"grass": {"T": gT, "E": gE, "L": gT * 0.7}, "sand": {"T": sT, "E": sE, "L": sT * 0.7}}


def test_no_data_is_the_unlearned_model():
    m = OnlineModel()
    assert m.factors("T") == {"grass": 1.0, "sand": 1.0} and m.mz()["sand"] == 0.0258


def test_converges_to_the_true_per_surface_factors():
    rng = np.random.default_rng(0)
    m = OnlineModel()
    true_T, true_E = {"grass": 1.3, "sand": 1.1}, {"grass": 1.2, "sand": 0.9}
    for _ in range(40):
        gT, sT = rng.uniform(5, 25), rng.uniform(0, 15)
        gE, sE = gT * 140, sT * 170
        p = leg(gT, sT, gE, sE)
        m.update(p, true_T["grass"] * gT + true_T["sand"] * sT, true_E["grass"] * gE + true_E["sand"] * sE,
                 [("grass", 0.03)] * 3 + [("sand", 0.04)] * 2)
    kT, kE = m.factors("T"), m.factors("E")
    assert abs(kT["grass"] - 1.3) < 0.05 and abs(kT["sand"] - 1.1) < 0.08
    assert abs(kE["grass"] - 1.2) < 0.05 and abs(kE["sand"] - 0.9) < 0.08
    assert abs(m.mz()["grass"] - 0.03) < 0.002


def test_one_leg_moves_the_model_only_part_way():
    m = OnlineModel()
    m.update(leg(10, 0, 1400, 0), 20.0, 2800.0)          # one leg says "twice as slow"
    assert 1.0 < m.factors("T")["grass"] < 1.5


def test_correct_applies_factors_and_keeps_the_base(tmp_path):
    m = OnlineModel()
    for _ in range(30):
        m.update(leg(10, 0, 1400, 0), 13.0, 1400.0)
    o = {"T": 10.0, "E": 1400.0, "V": 0.07, "by_surface": leg(10, 0, 1400, 0)}
    c = m.correct(o)
    assert c["T_base"] == 10.0 and abs(c["T"] - 13.0) < 0.3 and abs(c["E"] - 1400.0) < 30
    m.save(tmp_path / "s.json")
    assert OnlineModel.load(tmp_path / "s.json").factors("T") == m.factors("T")
