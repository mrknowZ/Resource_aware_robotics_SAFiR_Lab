"""Check that the frozen risk model uses training events and combines segment risks correctly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory_stall_test as s  # noqa: E402


def test_fit_uses_labeled_segments_only_and_keeps_empty_cells_finite():
    rows = [dict(drive="a", cm_max=0.1, v_reach=0.85, y=0),
            dict(drive="b", cm_max=0.8, v_reach=0.5, y=1),
            dict(drive="b", cm_max=0.9, v_reach=0.5, y=None),
            dict(drive="c", cm_max=float("nan"), v_reach=0.5, y=1)]
    m = s.fit_model(rows)
    assert m["train_segments"] == 2 and m["train_events"] == 1
    assert m["train_drives"] == 2 and m["train_drive_failures"] == 1
    assert all(0 < c["p"] < 1 for c in m["table"])
    assert m["table"][3]["events"] == 1


def test_route_risk_is_probability_of_at_least_one_stall():
    m = {"segment_constant": 0.1, "table": [{"p": 0.01}, {"p": 0.02}, {"p": 0.03}, {"p": 0.2}]}
    rows = [dict(cm_max=0.8, v_reach=0.5), dict(cm_max=0.2, v_reach=0.85),
            dict(cm_max=float("nan"), v_reach=0.85)]
    risk, missing = s.route_probability(rows, m)
    assert missing == 1
    assert math.isclose(risk, 1 - (1 - 0.2) * (1 - 0.01) * (1 - 0.1))
