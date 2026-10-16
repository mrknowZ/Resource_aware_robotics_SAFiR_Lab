# Energy models

`battery.py` models battery behaviour; `drive_power.py` models mechanical drive power; `status.py` describes energy validity. `test_battery.py` and `test_drive_power.py` are unit tests. `scripts/sim_battery.py` applies the model to captured poses and writes `Husky1/battery_model.csv` and `.json` inside the capture folder under `experiments/`. These are model outputs, not absolute battery measurements. Never substitute Husky parameters for Jackal measurements.
