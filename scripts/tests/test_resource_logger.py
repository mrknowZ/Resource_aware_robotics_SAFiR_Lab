"""resource_logger: nvidia-smi parsing keeps unreadable fields empty (never invents a value); refuses to overwrite."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import resource_logger as rl  # noqa: E402


def test_parse_normal_line():
    d = rl.parse_nvidia_smi("87, 6209, 69, 347.07\n")
    assert d == {"gpu_util_pct": 87.0, "gpu_mem_mb": 6209.0, "gpu_temp_c": 69.0, "gpu_power_w": 347.07}


def test_parse_not_supported_and_short_line():
    d = rl.parse_nvidia_smi("12, [N/A], 40\n")
    assert d["gpu_util_pct"] == 12.0 and d["gpu_temp_c"] == 40.0
    assert d["gpu_mem_mb"] is None and d["gpu_power_w"] is None


def test_parse_empty_output():
    assert set(rl.parse_nvidia_smi("").values()) == {None}


def test_refuses_existing_file(tmp_path):
    out = tmp_path / "r.csv"
    out.write_text("x")
    with pytest.raises(SystemExit):
        rl.main(["--out", str(out)])
