"""Analytic checks of the vehicle-marker pose conversion (NED -> NWU), not simulator data."""
import math
import numpy as np
from types import SimpleNamespace
from terrain_geometry.hercules_readonly import ReadOnlyLidar as R


def q(w, x, y, z):
    return SimpleNamespace(w_val=w, x_val=x, y_val=y, z_val=z)


def test_ned_heading_east_becomes_nwu_yaw_minus_90():
    a = math.radians(90) / 2                       # NED yaw +90 deg = facing east
    qn = R.nwu_quat(q(math.cos(a), 0, 0, math.sin(a)))
    fwd = R.rotate(qn, [1, 0, 0])
    assert np.allclose(fwd, [0, -1, 0], atol=1e-9)  # east = -y in NWU


def test_identity_keeps_wheel_offsets():
    qn = R.nwu_quat(q(1, 0, 0, 0))
    assert np.allclose(R.rotate(qn, [.256, .2775, .03282]), [.256, .2775, .03282])
