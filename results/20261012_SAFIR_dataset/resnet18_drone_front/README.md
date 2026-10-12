# resnet18_drone_front

ResNet18 like the paper (fine-tuned, 256 px, batch 256, lr 5e-5, 100 epochs, 3 seeds, 5 spatial folds) on drone vs
front patches of the SAME 887 spots; front re-cut with the depth-measured mount. Made by `run_queue.sh`; evaluated by
`scripts/field/eval_drone_front.py`. Open `RESULTS.md`, `drone_vs_front.png`. Data: `datasets/20261012_SAFIR_dataset/patches/`;
pictures to check: `datasets/20261012_SAFIR_dataset/annotated/`.

Result: same as with the old estimated mount — no reliable drone advantage overall (vibration +4.3 % [−8.3, +14.3];
bumpiness −11.5 %; Mp +4.2 %; motor energy −8.9 %, front better). Drone better only for Mp on grass (+9.9 % [+0.8, +14.8]).
Both cameras beat guessing; neither reliably beats knowing the surface type.
