### 20261003_gimbal_locD_drone_p15w2
- samples **575** (domain {'synthetic': 575}); per run: pgD_run01 75, pgD_run02 68, pgD_run03 74, pgD_run04 75, pgD_run05 73, pgD_run06 70, pgD_run07 75, pgD_run08 65
- per surface: {'coarse_rock': 99, 'boundary': 216, 'smooth': 139, 'fine_gravel': 121}
- Mz: n 575 (missing 0, unique 575), mean 0.5484, std 0.6354, min 0.0000, max 2.9081; per surface coarse_rock 1.406, boundary 0.333, smooth 0.000, fine_gravel 0.860
  - per-run mean: 01 0.493, 02 0.568, 03 0.565, 04 0.668, 05 0.596, 06 0.466, 07 0.487, 08 0.541
- Momega: n 575 (missing 0, unique 575), mean 0.1243, std 0.1328, min 0.0002, max 0.6330; per surface coarse_rock 0.323, boundary 0.078, smooth 0.010, fine_gravel 0.176
  - per-run mean: 01 0.109, 02 0.128, 03 0.134, 04 0.159, 05 0.136, 06 0.097, 07 0.112, 08 0.119
- Mp_sim: n 573 (missing 2, unique 573), mean 0.9753, std 0.1968, min 0.7257, max 1.4875; per surface coarse_rock 1.011, boundary 0.985, smooth 0.931, fine_gravel 0.981
  - per-run mean: 01 0.865, 02 0.879, 03 1.327, 04 0.949, 05 0.825, 06 0.963, 07 0.984, 08 1.006
- Spearman(Mz, speed) 0.02413693632277938
- views per sample mean 6.0, min 1, max 7 (total 3428)
- label window [2.0, 2.021050694032577] s
- acceptance: checks {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman 0.02413693632277938
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.5589953965405464, 'others_mean': 0.2943196129286206, 'others_sd': 0.09374914653820085}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.00014150621055598878, 'others_mean': 0.0004177872010505093, 'others_sd': 9.618794517023203e-05}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgD_run06', 'run_mean': 0.5484283187762025, 'others_mean': 0.8978788861832013, 'others_sd': 0.09568275551886425}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgD_run03', 'run_mean': 0.45585585235645676, 'others_mean': 0.3032703784207211, 'others_sd': 0.0585613633086594}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.11672091156374544, 'others_mean': 0.07121501584438175, 'others_sd': 0.01817826646474239}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.005013285527709889, 'others_mean': 0.010181124237984068, 'others_sd': 0.0016195489839452358}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgD_run03', 'run_mean': 1.3256023860156787, 'others_mean': 0.9378298723856143, 'others_sd': 0.06200324533258038}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgD_run03', 'run_mean': 1.2985782545080142, 'others_mean': 0.8733341483806532, 'others_sd': 0.07722181222360806}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgD_run03', 'run_mean': 1.461876503071374, 'others_mean': 0.8794338188320251, 'others_sd': 0.12921449637587706}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 8, 'invalid motion inside label window': 36, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 68, 'incomplete IMU window': 3, 'speed variation exceeds window assumption': 19, 'irregular or gapped IMU sampling; no implicit resampling': 3}

### 20261003_gimbal_locD_pair_drone
- samples **575** (domain {'synthetic': 575}); per run: pgD_run01 75, pgD_run02 68, pgD_run03 74, pgD_run04 75, pgD_run05 73, pgD_run06 70, pgD_run07 75, pgD_run08 65
- per surface: {'coarse_rock': 99, 'boundary': 216, 'smooth': 139, 'fine_gravel': 121}
- Mz: n 575 (missing 0, unique 575), mean 0.5484, std 0.6354, min 0.0000, max 2.9081; per surface coarse_rock 1.406, boundary 0.333, smooth 0.000, fine_gravel 0.860
  - per-run mean: 01 0.493, 02 0.568, 03 0.565, 04 0.668, 05 0.596, 06 0.466, 07 0.487, 08 0.541
- Momega: n 575 (missing 0, unique 575), mean 0.1243, std 0.1328, min 0.0002, max 0.6330; per surface coarse_rock 0.323, boundary 0.078, smooth 0.010, fine_gravel 0.176
  - per-run mean: 01 0.109, 02 0.128, 03 0.134, 04 0.159, 05 0.136, 06 0.097, 07 0.112, 08 0.119
- Mp_sim: n 573 (missing 2, unique 573), mean 0.9753, std 0.1968, min 0.7257, max 1.4875; per surface coarse_rock 1.011, boundary 0.985, smooth 0.931, fine_gravel 0.981
  - per-run mean: 01 0.865, 02 0.879, 03 1.327, 04 0.949, 05 0.825, 06 0.963, 07 0.984, 08 1.006
- Spearman(Mz, speed) 0.02413693632277938
- views per sample mean 6.0, min 1, max 7 (total 3428)
- label window [2.0, 2.021050694032577] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.5589953965405464, 'others_mean': 0.2943196129286206, 'others_sd': 0.09374914653820085}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.00014150621055598878, 'others_mean': 0.0004177872010505093, 'others_sd': 9.618794517023203e-05}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgD_run06', 'run_mean': 0.5484283187762025, 'others_mean': 0.8978788861832013, 'others_sd': 0.09568275551886425}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgD_run03', 'run_mean': 0.45585585235645676, 'others_mean': 0.3032703784207211, 'others_sd': 0.0585613633086594}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.11672091156374544, 'others_mean': 0.07121501584438175, 'others_sd': 0.01817826646474239}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.005013285527709889, 'others_mean': 0.010181124237984068, 'others_sd': 0.0016195489839452358}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgD_run03', 'run_mean': 1.3256023860156787, 'others_mean': 0.9378298723856143, 'others_sd': 0.06200324533258038}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgD_run03', 'run_mean': 1.2985782545080142, 'others_mean': 0.8733341483806532, 'others_sd': 0.07722181222360806}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgD_run03', 'run_mean': 1.461876503071374, 'others_mean': 0.8794338188320251, 'others_sd': 0.12921449637587706}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 8, 'invalid motion inside label window': 36, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 68, 'incomplete IMU window': 3, 'speed variation exceeds window assumption': 19, 'irregular or gapped IMU sampling; no implicit resampling': 3}

### 20261003_gimbal_locD_pair_front
- samples **575** (domain {'synthetic': 575}); per run: pgD_run01 75, pgD_run02 68, pgD_run03 74, pgD_run04 75, pgD_run05 73, pgD_run06 70, pgD_run07 75, pgD_run08 65
- per surface: {'coarse_rock': 99, 'boundary': 216, 'smooth': 139, 'fine_gravel': 121}
- Mz: n 575 (missing 0, unique 575), mean 0.5484, std 0.6354, min 0.0000, max 2.9081; per surface coarse_rock 1.406, boundary 0.333, smooth 0.000, fine_gravel 0.860
  - per-run mean: 01 0.493, 02 0.568, 03 0.565, 04 0.668, 05 0.596, 06 0.466, 07 0.487, 08 0.541
- Momega: n 575 (missing 0, unique 575), mean 0.1243, std 0.1328, min 0.0002, max 0.6330; per surface coarse_rock 0.323, boundary 0.078, smooth 0.010, fine_gravel 0.176
  - per-run mean: 01 0.109, 02 0.128, 03 0.134, 04 0.159, 05 0.136, 06 0.097, 07 0.112, 08 0.119
- Mp_sim: n 573 (missing 2, unique 573), mean 0.9753, std 0.1968, min 0.7257, max 1.4875; per surface coarse_rock 1.011, boundary 0.985, smooth 0.931, fine_gravel 0.981
  - per-run mean: 01 0.865, 02 0.879, 03 1.327, 04 0.949, 05 0.825, 06 0.963, 07 0.984, 08 1.006
- Spearman(Mz, speed) 0.02413693632277938
- views per sample mean 5.5, min 3, max 6 (total 3157)
- label window [2.0, 2.021050694032577] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.5589953965405464, 'others_mean': 0.2943196129286206, 'others_sd': 0.09374914653820085}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.00014150621055598878, 'others_mean': 0.0004177872010505093, 'others_sd': 9.618794517023203e-05}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgD_run06', 'run_mean': 0.5484283187762025, 'others_mean': 0.8978788861832013, 'others_sd': 0.09568275551886425}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgD_run03', 'run_mean': 0.45585585235645676, 'others_mean': 0.3032703784207211, 'others_sd': 0.0585613633086594}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgD_run04', 'run_mean': 0.11672091156374544, 'others_mean': 0.07121501584438175, 'others_sd': 0.01817826646474239}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgD_run05', 'run_mean': 0.005013285527709889, 'others_mean': 0.010181124237984068, 'others_sd': 0.0016195489839452358}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgD_run03', 'run_mean': 1.3256023860156787, 'others_mean': 0.9378298723856143, 'others_sd': 0.06200324533258038}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgD_run03', 'run_mean': 1.2985782545080142, 'others_mean': 0.8733341483806532, 'others_sd': 0.07722181222360806}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgD_run03', 'run_mean': 1.461876503071374, 'others_mean': 0.8794338188320251, 'others_sd': 0.12921449637587706}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 8, 'invalid motion inside label window': 36, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 16, 'image association: patch outside the support of every candidate aerial view': 16, 'incomplete IMU window': 3, 'speed variation exceeds window assumption': 19, 'irregular or gapped IMU sampling; no implicit resampling': 3}

### 20261003_gimbal_locC_drone_p15w2
- samples **440** (domain {'synthetic': 440}); per run: pgC_run01 57, pgC_run02 47, pgC_run03 59, pgC_run04 54, pgC_run05 55, pgC_run06 69, pgC_run07 43, pgC_run08 56
- per surface: {'smooth': 91, 'boundary': 183, 'coarse_rock': 92, 'fine_gravel': 74}
- Mz: n 440 (missing 0, unique 440), mean 0.7359, std 0.7531, min 0.0036, max 2.9546; per surface smooth 0.032, boundary 0.558, coarse_rock 1.651, fine_gravel 0.903
  - per-run mean: 01 0.662, 02 0.894, 03 0.824, 04 0.648, 05 0.822, 06 0.779, 07 0.526, 08 0.693
- Momega: n 440 (missing 0, unique 440), mean 0.2216, std 0.1641, min 0.0327, max 0.8968; per surface smooth 0.085, boundary 0.186, coarse_rock 0.432, fine_gravel 0.215
  - per-run mean: 01 0.196, 02 0.286, 03 0.221, 04 0.207, 05 0.232, 06 0.228, 07 0.187, 08 0.217
- Mp_sim: n 439 (missing 1, unique 439), mean 0.5046, std 0.2863, min 0.0831, max 1.1841; per surface smooth 0.470, boundary 0.521, coarse_rock 0.621, fine_gravel 0.363
  - per-run mean: 01 0.522, 02 0.884, 03 0.499, 04 0.478, 05 0.266, 06 0.673, 07 0.317, 08 0.372
- Spearman(Mz, speed) -0.15730922727343163
- views per sample mean 5.6, min 1, max 8 (total 2455)
- label window [2.0, 2.0775222293200337] s
- acceptance: checks {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman -0.15730922727343163
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.9585038793124067, 'others_mean': 1.727569524577414, 'others_sd': 0.19905140561379947}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgC_run02', 'run_mean': 1.22413663807449, 'others_mean': 0.9165230563715108, 'others_sd': 0.1018456349587862}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.2753390325937104, 'others_mean': 0.17623500895200336, 'others_sd': 0.02753828928457014}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.2824079799765979, 'others_mean': 0.4487792894124375, 'others_sd': 0.049057751566418624}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgC_run02', 'run_mean': 0.8674999502320919, 'others_mean': 0.39617204029041536, 'others_sd': 0.20601453023632807}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.891299700238211, 'others_mean': 0.475954181001978, 'others_sd': 0.12410635115445495}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 9, 'speed variation exceeds window assumption': 43, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 57, 'irregular or gapped IMU sampling; no implicit resampling': 71, 'invalid motion inside label window': 40, 'uncovered IMU boundary': 3}

### 20261003_gimbal_locC_pair_drone
- samples **440** (domain {'synthetic': 440}); per run: pgC_run01 57, pgC_run02 47, pgC_run03 59, pgC_run04 54, pgC_run05 55, pgC_run06 69, pgC_run07 43, pgC_run08 56
- per surface: {'smooth': 91, 'boundary': 183, 'coarse_rock': 92, 'fine_gravel': 74}
- Mz: n 440 (missing 0, unique 440), mean 0.7359, std 0.7531, min 0.0036, max 2.9546; per surface smooth 0.032, boundary 0.558, coarse_rock 1.651, fine_gravel 0.903
  - per-run mean: 01 0.662, 02 0.894, 03 0.824, 04 0.648, 05 0.822, 06 0.779, 07 0.526, 08 0.693
- Momega: n 440 (missing 0, unique 440), mean 0.2216, std 0.1641, min 0.0327, max 0.8968; per surface smooth 0.085, boundary 0.186, coarse_rock 0.432, fine_gravel 0.215
  - per-run mean: 01 0.196, 02 0.286, 03 0.221, 04 0.207, 05 0.232, 06 0.228, 07 0.187, 08 0.217
- Mp_sim: n 439 (missing 1, unique 439), mean 0.5046, std 0.2863, min 0.0831, max 1.1841; per surface smooth 0.470, boundary 0.521, coarse_rock 0.621, fine_gravel 0.363
  - per-run mean: 01 0.522, 02 0.884, 03 0.499, 04 0.478, 05 0.266, 06 0.673, 07 0.317, 08 0.372
- Spearman(Mz, speed) -0.15730922727343163
- views per sample mean 5.6, min 1, max 8 (total 2455)
- label window [2.0, 2.0775222293200337] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.9585038793124067, 'others_mean': 1.727569524577414, 'others_sd': 0.19905140561379947}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgC_run02', 'run_mean': 1.22413663807449, 'others_mean': 0.9165230563715108, 'others_sd': 0.1018456349587862}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.2753390325937104, 'others_mean': 0.17623500895200336, 'others_sd': 0.02753828928457014}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.2824079799765979, 'others_mean': 0.4487792894124375, 'others_sd': 0.049057751566418624}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgC_run02', 'run_mean': 0.8674999502320919, 'others_mean': 0.39617204029041536, 'others_sd': 0.20601453023632807}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.891299700238211, 'others_mean': 0.475954181001978, 'others_sd': 0.12410635115445495}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 9, 'speed variation exceeds window assumption': 43, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 57, 'irregular or gapped IMU sampling; no implicit resampling': 71, 'invalid motion inside label window': 40, 'uncovered IMU boundary': 3}

### 20261003_gimbal_locC_pair_front
- samples **440** (domain {'synthetic': 440}); per run: pgC_run01 57, pgC_run02 47, pgC_run03 59, pgC_run04 54, pgC_run05 55, pgC_run06 69, pgC_run07 43, pgC_run08 56
- per surface: {'smooth': 91, 'boundary': 183, 'coarse_rock': 92, 'fine_gravel': 74}
- Mz: n 440 (missing 0, unique 440), mean 0.7359, std 0.7531, min 0.0036, max 2.9546; per surface smooth 0.032, boundary 0.558, coarse_rock 1.651, fine_gravel 0.903
  - per-run mean: 01 0.662, 02 0.894, 03 0.824, 04 0.648, 05 0.822, 06 0.779, 07 0.526, 08 0.693
- Momega: n 440 (missing 0, unique 440), mean 0.2216, std 0.1641, min 0.0327, max 0.8968; per surface smooth 0.085, boundary 0.186, coarse_rock 0.432, fine_gravel 0.215
  - per-run mean: 01 0.196, 02 0.286, 03 0.221, 04 0.207, 05 0.232, 06 0.228, 07 0.187, 08 0.217
- Mp_sim: n 439 (missing 1, unique 439), mean 0.5046, std 0.2863, min 0.0831, max 1.1841; per surface smooth 0.470, boundary 0.521, coarse_rock 0.621, fine_gravel 0.363
  - per-run mean: 01 0.522, 02 0.884, 03 0.499, 04 0.478, 05 0.266, 06 0.673, 07 0.317, 08 0.372
- Spearman(Mz, speed) -0.15730922727343163
- views per sample mean 5.4, min 1, max 7 (total 2360)
- label window [2.0, 2.0775222293200337] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.9585038793124067, 'others_mean': 1.727569524577414, 'others_sd': 0.19905140561379947}, {'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgC_run02', 'run_mean': 1.22413663807449, 'others_mean': 0.9165230563715108, 'others_sd': 0.1018456349587862}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.2753390325937104, 'others_mean': 0.17623500895200336, 'others_sd': 0.02753828928457014}, {'metric': 'Momega', 'surface': 'coarse_rock', 'run': 'pgC_run04', 'run_mean': 0.2824079799765979, 'others_mean': 0.4487792894124375, 'others_sd': 0.049057751566418624}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgC_run02', 'run_mean': 0.8674999502320919, 'others_mean': 0.39617204029041536, 'others_sd': 0.20601453023632807}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.891299700238211, 'others_mean': 0.475954181001978, 'others_sd': 0.12410635115445495}]
- rejections: {'stationary, turning, speed outlier or pose gap': 9, 'incomplete pose travel window': 9, 'speed variation exceeds window assumption': 43, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 17, 'image association: patch outside the support of every candidate aerial view': 10, 'irregular or gapped IMU sampling; no implicit resampling': 71, 'invalid motion inside label window': 40, 'uncovered IMU boundary': 3}

### 20261003_gimbal_locA_drone_p15w2
- samples **444** (domain {'synthetic': 444}); per run: pgA_run01 61, pgA_run02 75, pgA_run04 67, pgA_run05 57, pgA_run06 65, pgA_run07 60, pgA_run08 59
- per surface: {'fine_gravel': 103, 'boundary': 172, 'smooth': 97, 'coarse_rock': 72}
- Mz: n 444 (missing 0, unique 444), mean 0.6133, std 0.6952, min 0.0002, max 2.7101; per surface fine_gravel 0.825, boundary 0.426, smooth 0.019, coarse_rock 1.558
  - per-run mean: 01 0.762, 02 0.684, 04 0.509, 05 0.674, 06 0.315, 07 0.728, 08 0.641
- Momega: n 444 (missing 0, unique 444), mean 0.1712, std 0.1492, min 0.0039, max 0.7586; per surface fine_gravel 0.194, boundary 0.128, smooth 0.057, coarse_rock 0.395
  - per-run mean: 01 0.184, 02 0.198, 04 0.162, 05 0.176, 06 0.113, 07 0.210, 08 0.154
- Mp_sim: n 443 (missing 1, unique 443), mean 0.7724, std 0.4607, min 0.0469, max 1.5369; per surface fine_gravel 1.048, boundary 0.768, smooth 0.752, coarse_rock 0.417
  - per-run mean: 01 0.415, 02 1.000, 04 1.166, 05 0.415, 06 1.404, 07 0.454, 08 0.372
- Spearman(Mz, speed) -0.26688488270145505
- views per sample mean 6.0, min 1, max 8 (total 2647)
- label window [2.0, 2.158988009938603] s
- acceptance: checks {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman -0.26688488270145505
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 0.18117092283065367, 'others_mean': 0.46160102953480237, 'others_sd': 0.111403849906102}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.046125490783402084, 'others_mean': 0.01619730634376651, 'others_sd': 0.010137559545296998}, {'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgA_run06', 'run_mean': 0.6098520147310497, 'others_mean': 1.6800564885730591, 'others_sd': 0.2866075440796897}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.0933510360639101, 'others_mean': 0.05314132200814873, 'others_sd': 0.009484084799280921}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgA_run06', 'run_mean': 1.4691571863032815, 'others_mean': 0.9161965396248615, 'others_sd': 0.22532164638321958}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 1.472277767545336, 'others_mean': 0.6416663022907176, 'others_sd': 0.3284201708568436}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgA_run06', 'run_mean': 1.4576071653227478, 'others_mean': 0.49478227216442666, 'others_sd': 0.3992993085202013}]
- rejections: {'stationary, turning, speed outlier or pose gap': 7, 'incomplete pose travel window': 7, 'invalid motion inside label window': 38, 'incomplete IMU window': 1, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 63, 'speed variation exceeds window assumption': 42, 'irregular or gapped IMU sampling; no implicit resampling': 2}

### 20261003_gimbal_locA_pair_drone
- samples **441** (domain {'synthetic': 441}); per run: pgA_run01 61, pgA_run02 75, pgA_run04 67, pgA_run05 57, pgA_run06 62, pgA_run07 60, pgA_run08 59
- per surface: {'fine_gravel': 103, 'boundary': 169, 'smooth': 97, 'coarse_rock': 72}
- Mz: n 441 (missing 0, unique 441), mean 0.6168, std 0.6962, min 0.0002, max 2.7101; per surface fine_gravel 0.825, boundary 0.432, smooth 0.019, coarse_rock 1.558
  - per-run mean: 01 0.762, 02 0.684, 04 0.509, 05 0.674, 06 0.326, 07 0.728, 08 0.641
- Momega: n 441 (missing 0, unique 441), mean 0.1717, std 0.1495, min 0.0039, max 0.7586; per surface fine_gravel 0.194, boundary 0.129, smooth 0.057, coarse_rock 0.395
  - per-run mean: 01 0.184, 02 0.198, 04 0.162, 05 0.176, 06 0.114, 07 0.210, 08 0.154
- Mp_sim: n 440 (missing 1, unique 440), mean 0.7677, std 0.4588, min 0.0469, max 1.5369; per surface fine_gravel 1.048, boundary 0.755, smooth 0.752, coarse_rock 0.417
  - per-run mean: 01 0.415, 02 1.000, 04 1.166, 05 0.415, 06 1.401, 07 0.454, 08 0.372
- Spearman(Mz, speed) -0.27045545490923645
- views per sample mean 6.0, min 1, max 8 (total 2633)
- label window [2.0, 2.158988009938603] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.046125490783402084, 'others_mean': 0.01619730634376651, 'others_sd': 0.010137559545296998}, {'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgA_run06', 'run_mean': 0.6098520147310497, 'others_mean': 1.6800564885730591, 'others_sd': 0.2866075440796897}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.0933510360639101, 'others_mean': 0.05314132200814873, 'others_sd': 0.009484084799280921}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgA_run06', 'run_mean': 1.4691571863032815, 'others_mean': 0.9161965396248615, 'others_sd': 0.22532164638321958}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 1.4739816542854902, 'others_mean': 0.6416663022907176, 'others_sd': 0.3284201708568436}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgA_run06', 'run_mean': 1.4576071653227478, 'others_mean': 0.49478227216442666, 'others_sd': 0.3992993085202013}]
- rejections: {'stationary, turning, speed outlier or pose gap': 7, 'incomplete pose travel window': 7, 'invalid motion inside label window': 38, 'incomplete IMU window': 1, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 63, 'speed variation exceeds window assumption': 42, 'irregular or gapped IMU sampling; no implicit resampling': 2}

### 20261003_gimbal_locA_pair_front
- samples **441** (domain {'synthetic': 441}); per run: pgA_run01 61, pgA_run02 75, pgA_run04 67, pgA_run05 57, pgA_run06 62, pgA_run07 60, pgA_run08 59
- per surface: {'fine_gravel': 103, 'boundary': 169, 'smooth': 97, 'coarse_rock': 72}
- Mz: n 441 (missing 0, unique 441), mean 0.6168, std 0.6962, min 0.0002, max 2.7101; per surface fine_gravel 0.825, boundary 0.432, smooth 0.019, coarse_rock 1.558
  - per-run mean: 01 0.762, 02 0.684, 04 0.509, 05 0.674, 06 0.326, 07 0.728, 08 0.641
- Momega: n 441 (missing 0, unique 441), mean 0.1717, std 0.1495, min 0.0039, max 0.7586; per surface fine_gravel 0.194, boundary 0.129, smooth 0.057, coarse_rock 0.395
  - per-run mean: 01 0.184, 02 0.198, 04 0.162, 05 0.176, 06 0.114, 07 0.210, 08 0.154
- Mp_sim: n 440 (missing 1, unique 440), mean 0.7677, std 0.4588, min 0.0469, max 1.5369; per surface fine_gravel 1.048, boundary 0.755, smooth 0.752, coarse_rock 0.417
  - per-run mean: 01 0.415, 02 1.000, 04 1.166, 05 0.415, 06 1.401, 07 0.454, 08 0.372
- Spearman(Mz, speed) -0.27045545490923645
- views per sample mean 5.6, min 2, max 7 (total 2480)
- label window [2.0, 2.158988009938603] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.046125490783402084, 'others_mean': 0.01619730634376651, 'others_sd': 0.010137559545296998}, {'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgA_run06', 'run_mean': 0.6098520147310497, 'others_mean': 1.6800564885730591, 'others_sd': 0.2866075440796897}, {'metric': 'Momega', 'surface': 'smooth', 'run': 'pgA_run07', 'run_mean': 0.0933510360639101, 'others_mean': 0.05314132200814873, 'others_sd': 0.009484084799280921}, {'metric': 'Mp_sim', 'surface': 'fine_gravel', 'run': 'pgA_run06', 'run_mean': 1.4691571863032815, 'others_mean': 0.9161965396248615, 'others_sd': 0.22532164638321958}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 1.4739816542854902, 'others_mean': 0.6416663022907176, 'others_sd': 0.3284201708568436}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgA_run06', 'run_mean': 1.4576071653227478, 'others_mean': 0.49478227216442666, 'others_sd': 0.3992993085202013}]
- rejections: {'stationary, turning, speed outlier or pose gap': 7, 'incomplete pose travel window': 7, 'invalid motion inside label window': 38, 'incomplete IMU window': 1, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 14, 'image association: patch outside the support of every candidate aerial view': 23, 'speed variation exceeds window assumption': 42, 'irregular or gapped IMU sampling; no implicit resampling': 2}

### 20261003_gimbal_pair_drone_ACD
- samples **1456** (domain {'synthetic': 1456}); per run: pgA_run01 61, pgA_run02 75, pgA_run04 67, pgA_run05 57, pgA_run06 62, pgA_run07 60, pgA_run08 59, pgC_run01 57, pgC_run02 47, pgC_run03 59, pgC_run04 54, pgC_run05 55, pgC_run06 69, pgC_run07 43, pgC_run08 56, pgD_run01 75, pgD_run02 68, pgD_run03 74, pgD_run04 75, pgD_run05 73, pgD_run06 70, pgD_run07 75, pgD_run08 65
- per surface: {'fine_gravel': 298, 'boundary': 568, 'smooth': 327, 'coarse_rock': 263}
- Mz: n 1456 (missing 0, unique 1456), mean 0.6258, std 0.6955, min 0.0000, max 2.9546; per surface fine_gravel 0.858, boundary 0.435, smooth 0.015, coarse_rock 1.533
  - per-run mean: 01 0.762, 02 0.684, 04 0.509, 05 0.674, 06 0.326, 07 0.728, 08 0.641, 01 0.662, 02 0.894, 03 0.824, 04 0.648, 05 0.822, 06 0.779, 07 0.526, 08 0.693, 01 0.493, 02 0.568, 03 0.565, 04 0.668, 05 0.596, 06 0.466, 07 0.487, 08 0.541
- Momega: n 1456 (missing 0, unique 1456), mean 0.1681, std 0.1533, min 0.0002, max 0.8968; per surface fine_gravel 0.192, boundary 0.128, smooth 0.045, coarse_rock 0.381
  - per-run mean: 01 0.184, 02 0.198, 04 0.162, 05 0.176, 06 0.114, 07 0.210, 08 0.154, 01 0.196, 02 0.286, 03 0.221, 04 0.207, 05 0.232, 06 0.228, 07 0.187, 08 0.217, 01 0.109, 02 0.128, 03 0.134, 04 0.159, 05 0.136, 06 0.097, 07 0.112, 08 0.119
- Mp_sim: n 1452 (missing 4, unique 1452), mean 0.7701, std 0.3765, min 0.0469, max 1.5369; per surface fine_gravel 0.851, boundary 0.767, smooth 0.749, coarse_rock 0.712
  - per-run mean: 01 0.415, 02 1.000, 04 1.166, 05 0.415, 06 1.401, 07 0.454, 08 0.372, 01 0.522, 02 0.884, 03 0.499, 04 0.478, 05 0.266, 06 0.673, 07 0.317, 08 0.372, 01 0.865, 02 0.879, 03 1.327, 04 0.949, 05 0.825, 06 0.963, 07 0.984, 08 1.006
- Spearman(Mz, speed) -0.050372904342365674
- views per sample mean 5.8, min 1, max 8 (total 8516)
- label window [2.0, 2.158988009938603] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgC_run02', 'run_mean': 1.22413663807449, 'others_mean': 0.8663279827731212, 'others_sd': 0.133112129226975}, {'metric': 'Mz', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.8296028292037393, 'others_mean': 0.4213474039112187, 'others_sd': 0.15622058305031694}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgC_run05', 'run_mean': 0.05676348283611482, 'others_mean': 0.015938569258131675, 'others_sd': 0.01866231294650257}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgC_run08', 'run_mean': 0.0654518971937588, 'others_mean': 0.01554364133278422, 'others_sd': 0.01767622307356611}, {'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgA_run06', 'run_mean': 0.6098520147310497, 'others_mean': 1.5641637214030313, 'others_sd': 0.30861235703285156}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.2753390325937104, 'others_mean': 0.12425970979853716, 'others_sd': 0.04892439791011136}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 1.4739816542854902, 'others_mean': 0.72560855789597, 'others_sd': 0.29872202761594796}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgA_run06', 'run_mean': 1.4576071653227478, 'others_mean': 0.6373325072010976, 'others_sd': 0.3506233680348694}]
- rejections: {}

### 20261003_gimbal_pair_front_ACD
- samples **1456** (domain {'synthetic': 1456}); per run: pgA_run01 61, pgA_run02 75, pgA_run04 67, pgA_run05 57, pgA_run06 62, pgA_run07 60, pgA_run08 59, pgC_run01 57, pgC_run02 47, pgC_run03 59, pgC_run04 54, pgC_run05 55, pgC_run06 69, pgC_run07 43, pgC_run08 56, pgD_run01 75, pgD_run02 68, pgD_run03 74, pgD_run04 75, pgD_run05 73, pgD_run06 70, pgD_run07 75, pgD_run08 65
- per surface: {'fine_gravel': 298, 'boundary': 568, 'smooth': 327, 'coarse_rock': 263}
- Mz: n 1456 (missing 0, unique 1456), mean 0.6258, std 0.6955, min 0.0000, max 2.9546; per surface fine_gravel 0.858, boundary 0.435, smooth 0.015, coarse_rock 1.533
  - per-run mean: 01 0.762, 02 0.684, 04 0.509, 05 0.674, 06 0.326, 07 0.728, 08 0.641, 01 0.662, 02 0.894, 03 0.824, 04 0.648, 05 0.822, 06 0.779, 07 0.526, 08 0.693, 01 0.493, 02 0.568, 03 0.565, 04 0.668, 05 0.596, 06 0.466, 07 0.487, 08 0.541
- Momega: n 1456 (missing 0, unique 1456), mean 0.1681, std 0.1533, min 0.0002, max 0.8968; per surface fine_gravel 0.192, boundary 0.128, smooth 0.045, coarse_rock 0.381
  - per-run mean: 01 0.184, 02 0.198, 04 0.162, 05 0.176, 06 0.114, 07 0.210, 08 0.154, 01 0.196, 02 0.286, 03 0.221, 04 0.207, 05 0.232, 06 0.228, 07 0.187, 08 0.217, 01 0.109, 02 0.128, 03 0.134, 04 0.159, 05 0.136, 06 0.097, 07 0.112, 08 0.119
- Mp_sim: n 1452 (missing 4, unique 1452), mean 0.7701, std 0.3765, min 0.0469, max 1.5369; per surface fine_gravel 0.851, boundary 0.767, smooth 0.749, coarse_rock 0.712
  - per-run mean: 01 0.415, 02 1.000, 04 1.166, 05 0.415, 06 1.401, 07 0.454, 08 0.372, 01 0.522, 02 0.884, 03 0.499, 04 0.478, 05 0.266, 06 0.673, 07 0.317, 08 0.372, 01 0.865, 02 0.879, 03 1.327, 04 0.949, 05 0.825, 06 0.963, 07 0.984, 08 1.006
- Spearman(Mz, speed) -0.050372904342365674
- views per sample mean 5.5, min 1, max 7 (total 7997)
- label window [2.0, 2.158988009938603] s
- outlier (run, surface) means: [{'metric': 'Mz', 'surface': 'fine_gravel', 'run': 'pgC_run02', 'run_mean': 1.22413663807449, 'others_mean': 0.8663279827731212, 'others_sd': 0.133112129226975}, {'metric': 'Mz', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.8296028292037393, 'others_mean': 0.4213474039112187, 'others_sd': 0.15622058305031694}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgC_run05', 'run_mean': 0.05676348283611482, 'others_mean': 0.015938569258131675, 'others_sd': 0.01866231294650257}, {'metric': 'Mz', 'surface': 'smooth', 'run': 'pgC_run08', 'run_mean': 0.0654518971937588, 'others_mean': 0.01554364133278422, 'others_sd': 0.01767622307356611}, {'metric': 'Mz', 'surface': 'coarse_rock', 'run': 'pgA_run06', 'run_mean': 0.6098520147310497, 'others_mean': 1.5641637214030313, 'others_sd': 0.30861235703285156}, {'metric': 'Momega', 'surface': 'boundary', 'run': 'pgC_run02', 'run_mean': 0.2753390325937104, 'others_mean': 0.12425970979853716, 'others_sd': 0.04892439791011136}, {'metric': 'Mp_sim', 'surface': 'boundary', 'run': 'pgA_run06', 'run_mean': 1.4739816542854902, 'others_mean': 0.72560855789597, 'others_sd': 0.29872202761594796}, {'metric': 'Mp_sim', 'surface': 'smooth', 'run': 'pgA_run06', 'run_mean': 1.4576071653227478, 'others_mean': 0.6373325072010976, 'others_sd': 0.3506233680348694}]
- rejections: {}
