# Measuring the D435 camera mount with a chessboard (Jackal j100_0751)

**Why:** the front-camera bird's-eye patches need the camera's height and tilt. So far they are only estimated (from the
depth images: 0.452 m, 3.7° up, roll −0.85°). The paper (Fortin et al. §III-B) used a chessboard.

**Important — the paper's way does not work on the Jackal.** The paper lays the board flat on the ground. The Jackal's
camera is only 0.45 m high and tilted slightly UP, so it sees no ground closer than ≈ 1.8 m, and a flat A3 board at 2 m
is only 28 px tall in the image — the corner detector failed at every distance (tested with
`scripts/field/camera_mount_from_chessboard.py` on rendered views). **Use the board UPRIGHT, raised to camera height.**

## What to print
- `config/field/camera/chessboard/chessboard_A3_9x6_40mm.pdf` (recommended): 9 × 6 squares of 40 mm = 8 × 5 inner corners.
- A4 fallback: `chessboard_A4_8x5_28mm.pdf` (7 × 4 inner corners, 28 mm) — less accurate.
- Print at **100 % / "actual size"**, no "fit to page". Check the 100 mm bar with a ruler; if it is not 100 mm, reprint
  (or pass the measured square size with `--square-mm`).
- Glue it flat on stiff board (foam board, cardboard, clipboard). A bent board gives wrong angles.

## Setup (10 minutes, robot powered, motors off or e-stop on)
1. Robot on flat, level ground (check the robot top plate with a spirit level or phone level app).
2. Stand the board **upright** on a box or chair so the **middle of the board is about 0.45 m above the ground**
   (≈ camera height), long side horizontal, facing the robot, **1.0 m** in front of the camera, centred on the camera.
3. Make the board **vertical** with the spirit level (on its edge) — every degree it leans becomes a degree of pitch error.
4. Measure with the tape and write down:
   - **h_low** = height of the LOWEST row of inner corners (where black squares touch) above the ground, in metres;
   - **d** = horizontal distance from the robot centre (midpoint between the front and rear axles) to the board face.
5. Record 10 s of the colour camera (or save 5 frames): `ros2 bag record /j100_0751/sensors/camera_0/color/image_raw/compressed`
   (human runs it on the robot/laptop). Move the board a little sideways and repeat twice (3 positions).

## Compute
```
.venv-terrain/bin/python scripts/field/camera_mount_from_chessboard.py \
    --images frame1.jpg frame2.jpg frame3.jpg --pattern 8x5 --square-mm 40 \
    --upright-low-row-m <h_low> --robot-centre-to-board-m <d> \
    --out config/field/camera/j100_0751_d435_mount_CHESSBOARD_<date>.json
```
It prints height, pitch, roll per image and writes the median as a `jackal_d435_mount/v1` file (status "measured") plus
`*_corners.jpg` images showing the detected corners (check them).

## Using the A4 board (`chessboard_A4_8x5_28mm.pdf`, 8 × 5 squares of 28 mm = 7 × 4 inner corners)
- Same setup, but put the board face **0.6 m from the robot centre (≈ 0.4 m in front of the lens)**; page bottom about
  0.35 m above the ground so the board middle is near camera height. Run with `--pattern 7x4 --square-mm 28`.
- Synthetic test (known mount 0.452 m, −3.7°): at 0.6 m height 0.454 m, pitch −3.4°; at 0.7–0.8 m errors 6–7 mm and
  0.6–0.7°; at 1.0 m ≈ 1°; at 1.2 m 5 cm / 3° (too far — the board is too small in the image).

## Expected accuracy (synthetic test with a known mount, A3 board)
At 1.0 m: height ± 5 mm, pitch ± 0.3°, roll ± 0.05°, forward offset ± 2 mm. At 1.6 m errors grow to 2 cm / 1°.
Real errors add the board's lean (use the level) and print scale (check the 100 mm bar).
Cross-check: measure the lens height with the tape too; it should agree within 1 cm.
