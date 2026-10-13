# Fixture commands

`run_fixture.py` builds the synthetic `domain: fixture` dataset in
`tmp_fixture/`. Run from the repository root with
`python3 -m scripts.fixtures.run_fixture`. The output is for checking the
pipeline only, never for reporting a real research result. Existing fixture
output is preserved unless the fixture builder itself replaces files.

Reusable fixture generation lives in `ml/aerial_features/fixture.py`; this
folder holds the command that runs it.
