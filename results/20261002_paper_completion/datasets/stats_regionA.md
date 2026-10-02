### 20261002_paper_regA_seed0_drone_p15_strict_INVALID_window_too_short
- samples: **9**; per run: bev_tt_run01 1, bev_tt_run03 1, bev_tt_run04 3, bev_tt_run06 1, bev_tt_run10 1, bev_tt_run11 1, bev_tt_run14 1
- per surface: {'unlabelled': 9}
- Mz: n 9 (missing 0), mean 1.7642, std 0.6710, min 0.7236, max 2.8984; per surface means unlabelled 1.764
- Momega: n 9 (missing 0), mean 0.4765, std 0.2093, min 0.1392, max 0.8027; per surface means unlabelled 0.477
- Mp_sim: absent on all 9 samples
- camera distance (single view) 0.28-1.76 m, mean 0.73
- label window 2.01-2.10 s (mean 2.05)
- acceptance: accepted=False {'at_least_10_per_run': False, 'label_variance_nonzero': True, 'mz_not_speed_driven': False} spearman(Mz,speed)=-0.317
- rejections: {'window too short for two low-band cycles': 1077, 'invalid motion inside label window': 53, 'speed variation exceeds window assumption': 46, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 2, 'incomplete IMU window': 2}

### 20261002_paper_regA_heldout_drone_p15_strict_INVALID_window_too_short
- samples: **6**; per run: bev_tth_run02 1, bev_tth_run06 2, bev_tth_run08 3
- per surface: {'unlabelled': 6}
- Mz: n 6 (missing 0), mean 1.7794, std 0.5139, min 0.8425, max 2.3720; per surface means unlabelled 1.779
- Momega: n 6 (missing 0), mean 0.4205, std 0.1233, min 0.1911, max 0.5780; per surface means unlabelled 0.421
- Mp_sim: absent on all 6 samples
- camera distance (single view) 0.18-0.36 m, mean 0.28
- label window 2.04-2.15 s (mean 2.07)
- acceptance: accepted=False {'at_least_10_per_run': False, 'label_variance_nonzero': True, 'mz_not_speed_driven': False} spearman(Mz,speed)=-0.600
- rejections: {'window too short for two low-band cycles': 621, 'speed variation exceeds window assumption': 25, 'invalid motion inside label window': 20, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 7, 'incomplete IMU window': 4}

### 20261002_paper_regA_seed0_drone_p15w2
- samples: **949**; per run: bev_tt_run01 68, bev_tt_run02 74, bev_tt_run03 67, bev_tt_run04 74, bev_tt_run05 63, bev_tt_run06 65, bev_tt_run07 62, bev_tt_run08 66, bev_tt_run09 61, bev_tt_run10 76, bev_tt_run11 63, bev_tt_run12 75, bev_tt_run13 62, bev_tt_run14 73
- per surface: {'fine_gravel': 210, 'boundary': 355, 'smooth': 216, 'coarse_rock': 168}
- Mz: n 949 (missing 0), mean 0.6107, std 0.7073, min 0.0006, max 2.8861; per surface means fine_gravel 0.781, boundary 0.402, smooth 0.016, coarse_rock 1.603
- Momega: n 949 (missing 0), mean 0.1710, std 0.1475, min 0.0173, max 0.7857; per surface means fine_gravel 0.191, boundary 0.126, smooth 0.056, coarse_rock 0.389
- Mp_sim: absent on all 949 samples
- views per sample: mean 6.0, min 1, max 8 (total 5695)
- camera distance (all views) 0.01-8.75 m; views per 1 m bin {0: 1105, 1: 833, 2: 771, 3: 742, 4: 698, 5: 689, 6: 538, 7: 242, 8: 77}
- label window 2.00-2.10 s (mean 2.00)
- acceptance: accepted=True {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=-0.191
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 125, 'invalid motion inside label window': 69, 'speed variation exceeds window assumption': 44, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'incomplete IMU window': 2}

### 20261002_paper_regA_heldout_drone_p15w2
- samples: **552**; per run: bev_tth_run01 66, bev_tth_run02 72, bev_tth_run03 69, bev_tth_run04 69, bev_tth_run05 66, bev_tth_run06 75, bev_tth_run07 65, bev_tth_run08 70
- per surface: {'coarse_rock': 101, 'boundary': 202, 'fine_gravel': 142, 'smooth': 107}
- Mz: n 552 (missing 0), mean 0.6339, std 0.6717, min 0.0004, max 3.1346; per surface means coarse_rock 1.557, boundary 0.403, fine_gravel 0.778, smooth 0.007
- Momega: n 552 (missing 0), mean 0.1706, std 0.1494, min 0.0107, max 0.8303; per surface means coarse_rock 0.393, boundary 0.118, fine_gravel 0.184, smooth 0.042
- Mp_sim: absent on all 552 samples
- views per sample: mean 6.0, min 1, max 8 (total 3291)
- camera distance (all views) 0.01-8.48 m; views per 1 m bin {0: 640, 1: 494, 2: 458, 3: 436, 4: 431, 5: 399, 6: 324, 7: 99, 8: 10}
- label window 2.00-2.15 s (mean 2.00)
- acceptance: accepted=True {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=-0.296
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 64, 'speed variation exceeds window assumption': 28, 'invalid motion inside label window': 28, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'incomplete IMU window': 3}

### 20261002_paper_regA_pair_drone_seed0
- samples: **909**; per run: bev_tt_run01 65, bev_tt_run02 72, bev_tt_run03 64, bev_tt_run04 70, bev_tt_run05 60, bev_tt_run06 63, bev_tt_run07 59, bev_tt_run08 63, bev_tt_run09 58, bev_tt_run10 74, bev_tt_run11 60, bev_tt_run12 72, bev_tt_run13 59, bev_tt_run14 70
- per surface: {'fine_gravel': 189, 'boundary': 355, 'smooth': 216, 'coarse_rock': 149}
- Mz: n 909 (missing 0), mean 0.5839, std 0.6896, min 0.0006, max 2.8861; per surface means fine_gravel 0.804, boundary 0.402, smooth 0.016, coarse_rock 1.560
- Momega: n 909 (missing 0), mean 0.1638, std 0.1404, min 0.0173, max 0.7675; per surface means fine_gravel 0.192, boundary 0.126, smooth 0.056, coarse_rock 0.375
- Mp_sim: absent on all 909 samples
- views per sample: mean 6.2, min 1, max 8 (total 5609)
- camera distance (all views) 0.01-8.75 m; views per 1 m bin {0: 1101, 1: 764, 2: 758, 3: 742, 4: 698, 5: 689, 6: 538, 7: 242, 8: 77}
- label window 2.00-2.08 s (mean 2.00)
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 125, 'invalid motion inside label window': 69, 'speed variation exceeds window assumption': 44, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'incomplete IMU window': 2}

### 20261002_paper_regA_pair_front_seed0
- samples: **909**; per run: bev_tt_run01 65, bev_tt_run02 72, bev_tt_run03 64, bev_tt_run04 70, bev_tt_run05 60, bev_tt_run06 63, bev_tt_run07 59, bev_tt_run08 63, bev_tt_run09 58, bev_tt_run10 74, bev_tt_run11 60, bev_tt_run12 72, bev_tt_run13 59, bev_tt_run14 70
- per surface: {'fine_gravel': 189, 'boundary': 355, 'smooth': 216, 'coarse_rock': 149}
- Mz: n 909 (missing 0), mean 0.5839, std 0.6896, min 0.0006, max 2.8861; per surface means fine_gravel 0.804, boundary 0.402, smooth 0.016, coarse_rock 1.560
- Momega: n 909 (missing 0), mean 0.1638, std 0.1404, min 0.0173, max 0.7675; per surface means fine_gravel 0.192, boundary 0.126, smooth 0.056, coarse_rock 0.375
- Mp_sim: absent on all 909 samples
- views per sample: mean 6.9, min 5, max 8 (total 6316)
- camera distance (all views) 1.43-5.95 m; views per 1 m bin {1: 951, 2: 2029, 3: 2035, 4: 1162, 5: 139}
- label window 2.00-2.08 s (mean 2.00)
- rejections: {'invalid motion inside label window': 69, 'speed variation exceeds window assumption': 44, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 29, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'image association: patch outside the support of every candidate aerial view': 5, 'incomplete IMU window': 2}

### 20261002_paper_regA_pair_drone_heldout
- samples: **528**; per run: bev_tth_run01 63, bev_tth_run02 69, bev_tth_run03 66, bev_tth_run04 66, bev_tth_run05 63, bev_tth_run06 72, bev_tth_run07 62, bev_tth_run08 67
- per surface: {'coarse_rock': 89, 'boundary': 202, 'fine_gravel': 142, 'smooth': 95}
- Mz: n 528 (missing 0), mean 0.6198, std 0.6496, min 0.0004, max 3.1346; per surface means coarse_rock 1.514, boundary 0.403, fine_gravel 0.778, smooth 0.008
- Momega: n 528 (missing 0), mean 0.1667, std 0.1419, min 0.0107, max 0.8303; per surface means coarse_rock 0.383, boundary 0.118, fine_gravel 0.184, smooth 0.043
- Mp_sim: absent on all 528 samples
- views per sample: mean 6.1, min 1, max 8 (total 3239)
- camera distance (all views) 0.01-8.48 m; views per 1 m bin {0: 635, 1: 452, 2: 453, 3: 436, 4: 431, 5: 399, 6: 324, 7: 99, 8: 10}
- label window 2.00-2.15 s (mean 2.00)
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 64, 'speed variation exceeds window assumption': 28, 'invalid motion inside label window': 28, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'incomplete IMU window': 3}

### 20261002_paper_regA_pair_front_heldout
- samples: **528**; per run: bev_tth_run01 63, bev_tth_run02 69, bev_tth_run03 66, bev_tth_run04 66, bev_tth_run05 63, bev_tth_run06 72, bev_tth_run07 62, bev_tth_run08 67
- per surface: {'coarse_rock': 89, 'boundary': 202, 'fine_gravel': 142, 'smooth': 95}
- Mz: n 528 (missing 0), mean 0.6198, std 0.6496, min 0.0004, max 3.1346; per surface means coarse_rock 1.514, boundary 0.403, fine_gravel 0.778, smooth 0.008
- Momega: n 528 (missing 0), mean 0.1667, std 0.1419, min 0.0107, max 0.8303; per surface means coarse_rock 0.383, boundary 0.118, fine_gravel 0.184, smooth 0.043
- Mp_sim: absent on all 528 samples
- views per sample: mean 7.0, min 6, max 8 (total 3675)
- camera distance (all views) 1.42-5.80 m; views per 1 m bin {1: 537, 2: 1198, 3: 1202, 4: 693, 5: 45}
- label window 2.00-2.15 s (mean 2.00)
- rejections: {'speed variation exceeds window assumption': 28, 'invalid motion inside label window': 28, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 16, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'image association: patch outside the support of every candidate aerial view': 3, 'incomplete IMU window': 3}

### 20261002_paper_regA_pair_drone_all
- samples: **1437**; per run: bev_tt_run01 65, bev_tt_run02 72, bev_tt_run03 64, bev_tt_run04 70, bev_tt_run05 60, bev_tt_run06 63, bev_tt_run07 59, bev_tt_run08 63, bev_tt_run09 58, bev_tt_run10 74, bev_tt_run11 60, bev_tt_run12 72, bev_tt_run13 59, bev_tt_run14 70, bev_tth_run01 63, bev_tth_run02 69, bev_tth_run03 66, bev_tth_run04 66, bev_tth_run05 63, bev_tth_run06 72, bev_tth_run07 62, bev_tth_run08 67
- per surface: {'fine_gravel': 331, 'boundary': 557, 'smooth': 311, 'coarse_rock': 238}
- Mz: n 1437 (missing 0), mean 0.5971, std 0.6754, min 0.0004, max 3.1346; per surface means fine_gravel 0.793, boundary 0.403, smooth 0.014, coarse_rock 1.543
- Momega: n 1437 (missing 0), mean 0.1649, std 0.1409, min 0.0107, max 0.8303; per surface means fine_gravel 0.189, boundary 0.123, smooth 0.052, coarse_rock 0.378
- Mp_sim: absent on all 1437 samples
- views per sample: mean 6.2, min 1, max 8 (total 8848)
- camera distance (all views) 0.01-8.75 m; views per 1 m bin {0: 1736, 1: 1216, 2: 1211, 3: 1178, 4: 1129, 5: 1088, 6: 862, 7: 341, 8: 87}
- label window 2.00-2.15 s (mean 2.00)

### 20261002_paper_regA_pair_front_all
- samples: **1437**; per run: bev_tt_run01 65, bev_tt_run02 72, bev_tt_run03 64, bev_tt_run04 70, bev_tt_run05 60, bev_tt_run06 63, bev_tt_run07 59, bev_tt_run08 63, bev_tt_run09 58, bev_tt_run10 74, bev_tt_run11 60, bev_tt_run12 72, bev_tt_run13 59, bev_tt_run14 70, bev_tth_run01 63, bev_tth_run02 69, bev_tth_run03 66, bev_tth_run04 66, bev_tth_run05 63, bev_tth_run06 72, bev_tth_run07 62, bev_tth_run08 67
- per surface: {'fine_gravel': 331, 'boundary': 557, 'smooth': 311, 'coarse_rock': 238}
- Mz: n 1437 (missing 0), mean 0.5971, std 0.6754, min 0.0004, max 3.1346; per surface means fine_gravel 0.793, boundary 0.403, smooth 0.014, coarse_rock 1.543
- Momega: n 1437 (missing 0), mean 0.1649, std 0.1409, min 0.0107, max 0.8303; per surface means fine_gravel 0.189, boundary 0.123, smooth 0.052, coarse_rock 0.378
- Mp_sim: absent on all 1437 samples
- views per sample: mean 7.0, min 5, max 8 (total 9991)
- camera distance (all views) 1.42-5.95 m; views per 1 m bin {1: 1488, 2: 3227, 3: 3237, 4: 1855, 5: 184}
- label window 2.00-2.15 s (mean 2.00)

### 20261002_paper_regA_seed0_front_dist1to10
- samples: **1040**; per run: bev_tt_run01 74, bev_tt_run02 80, bev_tt_run03 74, bev_tt_run04 81, bev_tt_run05 69, bev_tt_run06 71, bev_tt_run07 68, bev_tt_run08 73, bev_tt_run09 67, bev_tt_run10 83, bev_tt_run11 69, bev_tt_run12 82, bev_tt_run13 69, bev_tt_run14 80
- per surface: {'boundary': 378, 'fine_gravel': 245, 'smooth': 216, 'coarse_rock': 201}
- Mz: n 1040 (missing 0), mean 0.6491, std 0.7108, min 0.0006, max 2.8861; per surface means boundary 0.435, fine_gravel 0.764, smooth 0.016, coarse_rock 1.592
- Momega: n 1040 (missing 0), mean 0.1793, std 0.1502, min 0.0173, max 0.8034; per surface means boundary 0.133, fine_gravel 0.188, smooth 0.056, coarse_rock 0.388
- Mp_sim: absent on all 1040 samples
- views per sample: mean 16.4, min 1, max 22 (total 17021)
- camera distance (all views) 1.26-10.00 m; views per 1 m bin {1: 1352, 2: 2267, 3: 2175, 4: 2072, 5: 2010, 6: 1910, 7: 1827, 8: 1745, 9: 1663}
- label window 2.00-2.11 s (mean 2.00)
- rejections: {'invalid motion inside label window': 69, 'speed variation exceeds window assumption': 44, 'image association: patch outside the support of every candidate aerial view': 20, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 14, 'incomplete IMU window': 2}

### 20261002_paper_regA_heldout_front_dist1to10
- samples: **597**; per run: bev_tth_run01 69, bev_tth_run02 79, bev_tth_run03 74, bev_tth_run04 76, bev_tth_run05 69, bev_tth_run06 82, bev_tth_run07 71, bev_tth_run08 77
- per surface: {'coarse_rock': 116, 'boundary': 212, 'fine_gravel': 142, 'smooth': 127}
- Mz: n 597 (missing 0), mean 0.6321, std 0.6882, min 0.0004, max 3.1346; per surface means coarse_rock 1.570, boundary 0.396, fine_gravel 0.778, smooth 0.007
- Momega: n 597 (missing 0), mean 0.1721, std 0.1561, min 0.0107, max 0.8303; per surface means coarse_rock 0.402, boundary 0.117, fine_gravel 0.184, smooth 0.041
- Mp_sim: absent on all 597 samples
- views per sample: mean 16.9, min 1, max 21 (total 10061)
- camera distance (all views) 1.21-10.00 m; views per 1 m bin {1: 783, 2: 1320, 3: 1279, 4: 1233, 5: 1180, 6: 1145, 7: 1098, 8: 1022, 9: 1001}
- label window 2.00-2.15 s (mean 2.00)
- rejections: {'speed variation exceeds window assumption': 28, 'invalid motion inside label window': 28, 'image association: patch outside the support of every candidate aerial view': 12, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 7, 'incomplete IMU window': 3}

### 20261002_paper_regA_seed0_front_dist1to10_byview
- samples: **17021**; per run: bev_tt_run01 1154, bev_tt_run02 1374, bev_tt_run03 1135, bev_tt_run04 1362, bev_tt_run05 1054, bev_tt_run06 1286, bev_tt_run07 1060, bev_tt_run08 1238, bev_tt_run09 1035, bev_tt_run10 1413, bev_tt_run11 1065, bev_tt_run12 1400, bev_tt_run13 1071, bev_tt_run14 1374
- per surface: {'boundary': 6716, 'fine_gravel': 3515, 'smooth': 4129, 'coarse_rock': 2661}
- Mz: n 17021 (missing 0), mean 0.5686, std 0.6879, min 0.0006, max 2.8861; per surface means boundary 0.393, fine_gravel 0.783, smooth 0.016, coarse_rock 1.586
- Momega: n 17021 (missing 0), mean 0.1613, std 0.1406, min 0.0173, max 0.8034; per surface means boundary 0.124, fine_gravel 0.191, smooth 0.056, coarse_rock 0.378
- Mp_sim: absent on all 17021 samples
- camera distance (single view) 1.26-10.00 m, mean 5.45
- label window 2.00-2.11 s (mean 2.00)
- rejections: {'invalid motion inside label window': 69, 'speed variation exceeds window assumption': 44, 'image association: patch outside the support of every candidate aerial view': 20, 'stationary, turning, speed outlier or pose gap': 14, 'incomplete pose travel window': 14, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 14, 'incomplete IMU window': 2}

### 20261002_paper_regA_heldout_front_dist1to10_byview
- samples: **10061**; per run: bev_tth_run01 1176, bev_tth_run02 1336, bev_tth_run03 1215, bev_tth_run04 1271, bev_tth_run05 1215, bev_tth_run06 1392, bev_tth_run07 1163, bev_tth_run08 1293
- per surface: {'coarse_rock': 1692, 'boundary': 3900, 'fine_gravel': 2762, 'smooth': 1707}
- Mz: n 10061 (missing 0), mean 0.6285, std 0.6453, min 0.0004, max 3.1346; per surface means coarse_rock 1.525, boundary 0.406, fine_gravel 0.777, smooth 0.008
- Momega: n 10061 (missing 0), mean 0.1691, std 0.1423, min 0.0107, max 0.8303; per surface means coarse_rock 0.388, boundary 0.118, fine_gravel 0.185, smooth 0.043
- Mp_sim: absent on all 10061 samples
- camera distance (single view) 1.21-10.00 m, mean 5.46
- label window 2.00-2.15 s (mean 2.00)
- rejections: {'speed variation exceeds window assumption': 28, 'invalid motion inside label window': 28, 'image association: patch outside the support of every candidate aerial view': 12, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 7, 'incomplete IMU window': 3}
