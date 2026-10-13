"""Build an explicitly synthetic pipeline fixture; never use as research evidence."""
from pathlib import Path
from ml.aerial_features.fixture import make_fixture
from ml.aerial_features.pipeline import build
p = Path("tmp_fixture")
config = make_fixture(p / "source")
build(config, p / "patches")
print(p / "patches" / "dataset.json")
