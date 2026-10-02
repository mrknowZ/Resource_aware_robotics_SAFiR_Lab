### 20261002_paper_locA_drone_p15_strict_INVALID_window_too_short
- samples: **1**; per run: pcA_run04 1
- per surface: {'unlabelled': 1}
- Mz: n 1 (missing 0), mean 1.2092, std 0.0000, min 1.2092, max 1.2092; per surface means unlabelled 1.209
- Momega: n 1 (missing 0), mean 0.2074, std 0.0000, min 0.2074, max 0.2074; per surface means unlabelled 0.207
- Mp_sim: n 1 (missing 0), mean 1.1408, std 0.0000, min 1.1408, max 1.1408; per surface means unlabelled 1.141
- camera distance (single view) 0.09-0.09 m, mean 0.09
- label window 2.00-2.00 s (mean 2.00)
- acceptance: accepted=False {'at_least_10_per_run': False, 'label_variance_nonzero': False, 'mz_not_speed_driven': True} spearman(Mz,speed)=nan
- rejections: {'window too short for two low-band cycles': 594, 'speed variation exceeds window assumption': 41, 'invalid motion inside label window': 35, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete pose travel window': 8, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 1, 'incomplete IMU window': 1}

### 20261002_paper_locA_drone_p15w2
- samples: **514**; per run: pcA_run01 58, pcA_run02 74, pcA_run03 69, pcA_run04 72, pcA_run05 64, pcA_run06 64, pcA_run07 57, pcA_run08 56
- per surface: {'fine_gravel': 111, 'boundary': 208, 'smooth': 107, 'coarse_rock': 88}
- Mz: n 514 (missing 0), mean 0.6048, std 0.6910, min 0.0002, max 2.9514; per surface means fine_gravel 0.760, boundary 0.460, smooth 0.014, coarse_rock 1.468
- Momega: n 514 (missing 0), mean 0.1682, std 0.1444, min 0.0193, max 0.7586; per surface means fine_gravel 0.187, boundary 0.134, smooth 0.053, coarse_rock 0.366
- Mp_sim: n 513 (missing 1), mean 0.6445, std 0.3397, min 0.0664, max 1.1563; per surface means fine_gravel 0.898, boundary 0.636, smooth 0.586, coarse_rock 0.416
- views per sample: mean 5.9, min 1, max 8 (total 3057)
- camera distance (all views) 0.00-8.88 m; views per 1 m bin {0: 571, 1: 454, 2: 411, 3: 398, 4: 377, 5: 359, 6: 290, 7: 156, 8: 41}
- label window 2.00-2.00 s (mean 2.00)
- acceptance: accepted=True {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=-0.237
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 71, 'invalid motion inside label window': 44, 'speed variation exceeds window assumption': 42, 'incomplete pose travel window': 9, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete IMU window': 1}

### 20261002_paper_locA_pair_drone
- samples: **493**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 66, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53
- per surface: {'fine_gravel': 96, 'boundary': 208, 'smooth': 107, 'coarse_rock': 82}
- Mz: n 493 (missing 0), mean 0.5774, std 0.6750, min 0.0002, max 2.9514; per surface means fine_gravel 0.750, boundary 0.460, smooth 0.014, coarse_rock 1.408
- Momega: n 493 (missing 0), mean 0.1631, std 0.1415, min 0.0193, max 0.7586; per surface means fine_gravel 0.186, boundary 0.134, smooth 0.053, coarse_rock 0.355
- Mp_sim: n 492 (missing 1), mean 0.6402, std 0.3462, min 0.0664, max 1.1563; per surface means fine_gravel 0.924, boundary 0.636, smooth 0.586, coarse_rock 0.391
- views per sample: mean 6.1, min 1, max 8 (total 3011)
- camera distance (all views) 0.00-8.88 m; views per 1 m bin {0: 569, 1: 418, 2: 403, 3: 398, 4: 377, 5: 359, 6: 290, 7: 156, 8: 41}
- label window 2.00-2.00 s (mean 2.00)
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 71, 'invalid motion inside label window': 44, 'speed variation exceeds window assumption': 42, 'incomplete pose travel window': 9, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete IMU window': 1}

### 20261002_paper_locA_pair_front
- samples: **493**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 66, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53
- per surface: {'fine_gravel': 96, 'boundary': 208, 'smooth': 107, 'coarse_rock': 82}
- Mz: n 493 (missing 0), mean 0.5774, std 0.6750, min 0.0002, max 2.9514; per surface means fine_gravel 0.750, boundary 0.460, smooth 0.014, coarse_rock 1.408
- Momega: n 493 (missing 0), mean 0.1631, std 0.1415, min 0.0193, max 0.7586; per surface means fine_gravel 0.186, boundary 0.134, smooth 0.053, coarse_rock 0.355
- Mp_sim: n 492 (missing 1), mean 0.6402, std 0.3462, min 0.0664, max 1.1563; per surface means fine_gravel 0.924, boundary 0.636, smooth 0.586, coarse_rock 0.391
- views per sample: mean 5.7, min 4, max 7 (total 2826)
- camera distance (all views) 1.70-5.89 m; views per 1 m bin {1: 18, 2: 977, 3: 1100, 4: 640, 5: 91}
- label window 2.00-2.00 s (mean 2.00)
- rejections: {'invalid motion inside label window': 44, 'speed variation exceeds window assumption': 42, 'image association: patch outside the support of every candidate aerial view': 22, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 18, 'incomplete pose travel window': 9, 'stationary, turning, speed outlier or pose gap': 8, 'incomplete IMU window': 1}

### 20261002_paper_locA_front_dist1to10_byview
- samples: **8263**; per run: pcA_run01 909, pcA_run02 1245, pcA_run03 1073, pcA_run04 1221, pcA_run05 977, pcA_run06 1114, pcA_run07 866, pcA_run08 858
- per surface: {'fine_gravel': 1515, 'boundary': 3554, 'smooth': 1888, 'coarse_rock': 1306}
- Mz: n 8263 (missing 0), mean 0.5607, std 0.6811, min 0.0002, max 2.9514; per surface means fine_gravel 0.740, boundary 0.445, smooth 0.014, coarse_rock 1.459
- Momega: n 8263 (missing 0), mean 0.1594, std 0.1414, min 0.0193, max 0.7586; per surface means fine_gravel 0.185, boundary 0.131, smooth 0.053, coarse_rock 0.361
- Mp_sim: n 8245 (missing 18), mean 0.6511, std 0.3469, min 0.0664, max 1.1563; per surface means fine_gravel 0.949, boundary 0.654, smooth 0.599, coarse_rock 0.373
- camera distance (single view) 1.70-10.00 m, mean 5.81
- label window 2.00-2.05 s (mean 2.00)
- rejections: {'invalid motion inside label window': 44, 'speed variation exceeds window assumption': 42, 'image association: patch outside the support of every candidate aerial view': 33, 'incomplete pose travel window': 9, 'stationary, turning, speed outlier or pose gap': 8, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 7, 'incomplete IMU window': 1}

### 20261002_paper_locC_drone_p15_strict_INVALID_window_too_short
- samples: **2**; per run: pcC_run04 2
- per surface: {'unlabelled': 2}
- Mz: n 2 (missing 0), mean 1.9581, std 0.1723, min 1.7857, max 2.1304; per surface means unlabelled 1.958
- Momega: n 2 (missing 0), mean 0.6154, std 0.0287, min 0.5867, max 0.6441; per surface means unlabelled 0.615
- Mp_sim: n 2 (missing 0), mean 0.6755, std 0.3199, min 0.3556, max 0.9955; per surface means unlabelled 0.676
- camera distance (single view) 0.26-1.21 m, mean 0.73
- label window 2.00-2.02 s (mean 2.01)
- acceptance: accepted=False {'at_least_10_per_run': False, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=nan
- rejections: {'window too short for two low-band cycles': 498, 'speed variation exceeds window assumption': 31, 'invalid motion inside label window': 28, 'irregular or gapped IMU sampling; no implicit resampling': 12, 'stationary, turning, speed outlier or pose gap': 10, 'incomplete pose travel window': 3, 'uncovered IMU boundary': 1, 'incomplete IMU window': 1}

### 20261002_paper_locC_drone_p15w2
- samples: **429**; per run: pcC_run01 64, pcC_run03 69, pcC_run04 50, pcC_run05 64, pcC_run06 63, pcC_run07 66, pcC_run08 53
- per surface: {'smooth': 75, 'boundary': 202, 'coarse_rock': 72, 'fine_gravel': 80}
- Mz: n 429 (missing 0), mean 0.7261, std 0.6845, min 0.0027, max 2.6133; per surface means smooth 0.031, boundary 0.588, coarse_rock 1.568, fine_gravel 0.969
- Momega: n 429 (missing 0), mean 0.2207, std 0.1485, min 0.0317, max 0.7155; per surface means smooth 0.092, boundary 0.188, coarse_rock 0.413, fine_gravel 0.249
- Mp_sim: n 429 (missing 0), mean 0.4390, std 0.2504, min 0.0614, max 1.0431; per surface means smooth 0.393, boundary 0.454, coarse_rock 0.574, fine_gravel 0.323
- views per sample: mean 5.8, min 1, max 8 (total 2480)
- camera distance (all views) 0.02-9.25 m; views per 1 m bin {0: 442, 1: 369, 2: 337, 3: 322, 4: 307, 5: 286, 6: 228, 7: 138, 8: 50, 9: 1}
- label window 2.00-2.02 s (mean 2.00)
- acceptance: accepted=True {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=-0.098
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 50, 'speed variation exceeds window assumption': 45, 'invalid motion inside label window': 32, 'irregular or gapped IMU sampling; no implicit resampling': 13, 'stationary, turning, speed outlier or pose gap': 10, 'incomplete pose travel window': 7}

### 20261002_paper_locC_pair_drone
- samples: **405**; per run: pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50
- per surface: {'smooth': 60, 'boundary': 201, 'coarse_rock': 72, 'fine_gravel': 72}
- Mz: n 405 (missing 0), mean 0.7515, std 0.6900, min 0.0027, max 2.6133; per surface means smooth 0.033, boundary 0.587, coarse_rock 1.568, fine_gravel 0.993
- Momega: n 405 (missing 0), mean 0.2257, std 0.1502, min 0.0317, max 0.7155; per surface means smooth 0.094, boundary 0.188, coarse_rock 0.413, fine_gravel 0.252
- Mp_sim: n 405 (missing 0), mean 0.4402, std 0.2530, min 0.0614, max 1.0431; per surface means smooth 0.387, boundary 0.455, coarse_rock 0.574, fine_gravel 0.308
- views per sample: mean 6.0, min 1, max 8 (total 2422)
- camera distance (all views) 0.02-9.25 m; views per 1 m bin {0: 441, 1: 343, 2: 312, 3: 320, 4: 306, 5: 285, 6: 227, 7: 138, 8: 49, 9: 1}
- label window 2.00-2.02 s (mean 2.00)
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 50, 'speed variation exceeds window assumption': 45, 'invalid motion inside label window': 32, 'irregular or gapped IMU sampling; no implicit resampling': 13, 'stationary, turning, speed outlier or pose gap': 10, 'incomplete pose travel window': 7}

### 20261002_paper_locC_pair_front
- samples: **405**; per run: pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50
- per surface: {'smooth': 60, 'boundary': 201, 'coarse_rock': 72, 'fine_gravel': 72}
- Mz: n 405 (missing 0), mean 0.7515, std 0.6900, min 0.0027, max 2.6133; per surface means smooth 0.033, boundary 0.587, coarse_rock 1.568, fine_gravel 0.993
- Momega: n 405 (missing 0), mean 0.2257, std 0.1502, min 0.0317, max 0.7155; per surface means smooth 0.094, boundary 0.188, coarse_rock 0.413, fine_gravel 0.252
- Mp_sim: n 405 (missing 0), mean 0.4402, std 0.2530, min 0.0614, max 1.0431; per surface means smooth 0.387, boundary 0.455, coarse_rock 0.574, fine_gravel 0.308
- views per sample: mean 5.5, min 1, max 7 (total 2219)
- camera distance (all views) 1.64-6.35 m; views per 1 m bin {1: 38, 2: 680, 3: 868, 4: 539, 5: 89, 6: 5}
- label window 2.00-2.02 s (mean 2.00)
- rejections: {'speed variation exceeds window assumption': 45, 'invalid motion inside label window': 32, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 13, 'irregular or gapped IMU sampling; no implicit resampling': 13, 'stationary, turning, speed outlier or pose gap': 10, 'image association: patch outside the support of every candidate aerial view': 9, 'incomplete pose travel window': 7}

### 20261002_paper_locC_front_dist1to10_byview
- samples: **6686**; per run: pcC_run01 982, pcC_run03 1055, pcC_run04 833, pcC_run05 1001, pcC_run06 978, pcC_run07 1017, pcC_run08 820
- per surface: {'smooth': 917, 'boundary': 3351, 'coarse_rock': 1278, 'fine_gravel': 1140}
- Mz: n 6686 (missing 0), mean 0.7780, std 0.6974, min 0.0027, max 2.6133; per surface means smooth 0.036, boundary 0.611, coarse_rock 1.566, fine_gravel 0.981
- Momega: n 6686 (missing 0), mean 0.2330, std 0.1526, min 0.0316, max 0.7155; per surface means smooth 0.097, boundary 0.195, coarse_rock 0.413, fine_gravel 0.253
- Mp_sim: n 6686 (missing 0), mean 0.4483, std 0.2586, min 0.0665, max 1.0431; per surface means smooth 0.378, boundary 0.465, coarse_rock 0.581, fine_gravel 0.306
- camera distance (single view) 1.64-10.00 m, mean 5.84
- label window 2.00-2.02 s (mean 2.00)
- rejections: {'speed variation exceeds window assumption': 45, 'invalid motion inside label window': 32, 'image association: patch outside the support of every candidate aerial view': 15, 'irregular or gapped IMU sampling; no implicit resampling': 13, 'stationary, turning, speed outlier or pose gap': 10, 'incomplete pose travel window': 7, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 7}

### 20261002_paper_locD_drone_p15_strict_INVALID_window_too_short
- samples: **0**; per run: 
- per surface: {}
- Mz: absent on all 0 samples
- Momega: absent on all 0 samples
- Mp_sim: absent on all 0 samples
- rejections: {'window too short for two low-band cycles': 328, 'invalid motion inside label window': 12, 'speed variation exceeds window assumption': 7, 'stationary, turning, speed outlier or pose gap': 4, 'incomplete pose travel window': 4, 'irregular or gapped IMU sampling; no implicit resampling': 4}

### 20261002_paper_locD_drone_p15w2
- samples: **286**; per run: pcD_run01 70, pcD_run02 74, pcD_run04 70, pcD_run05 72
- per surface: {'coarse_rock': 51, 'boundary': 113, 'smooth': 68, 'fine_gravel': 54}
- Mz: n 286 (missing 0), mean 0.5931, std 0.6874, min 0.0001, max 2.5885; per surface means coarse_rock 1.524, boundary 0.430, smooth 0.000, fine_gravel 0.802
- Momega: n 286 (missing 0), mean 0.1310, std 0.1389, min 0.0003, max 0.5585; per surface means coarse_rock 0.312, boundary 0.099, smooth 0.009, fine_gravel 0.181
- Mp_sim: n 286 (missing 0), mean 0.9310, std 0.1642, min 0.7126, max 1.4960; per surface means coarse_rock 1.008, boundary 0.946, smooth 0.875, fine_gravel 0.897
- views per sample: mean 5.9, min 1, max 7 (total 1697)
- camera distance (all views) 0.02-8.34 m; views per 1 m bin {0: 338, 1: 265, 2: 247, 3: 235, 4: 227, 5: 205, 6: 144, 7: 31, 8: 5}
- label window 2.00-2.00 s (mean 2.00)
- acceptance: accepted=True {'at_least_10_per_run': True, 'label_variance_nonzero': True, 'mz_not_speed_driven': True} spearman(Mz,speed)=-0.049
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 37, 'invalid motion inside label window': 16, 'speed variation exceeds window assumption': 6, 'incomplete pose travel window': 5, 'irregular or gapped IMU sampling; no implicit resampling': 5, 'stationary, turning, speed outlier or pose gap': 4}

### 20261002_paper_locD_pair_drone
- samples: **277**; per run: pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'coarse_rock': 48, 'boundary': 113, 'smooth': 68, 'fine_gravel': 48}
- Mz: n 277 (missing 0), mean 0.5908, std 0.6972, min 0.0001, max 2.5885; per surface means coarse_rock 1.593, boundary 0.430, smooth 0.000, fine_gravel 0.804
- Momega: n 277 (missing 0), mean 0.1296, std 0.1409, min 0.0003, max 0.5585; per surface means coarse_rock 0.322, boundary 0.099, smooth 0.009, fine_gravel 0.179
- Mp_sim: n 277 (missing 0), mean 0.9366, std 0.1637, min 0.7126, max 1.4960; per surface means coarse_rock 1.025, boundary 0.946, smooth 0.875, fine_gravel 0.913
- views per sample: mean 6.0, min 1, max 7 (total 1675)
- camera distance (all views) 0.02-8.34 m; views per 1 m bin {0: 338, 1: 250, 2: 240, 3: 235, 4: 227, 5: 205, 6: 144, 7: 31, 8: 5}
- label window 2.00-2.00 s (mean 2.00)
- rejections: {'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 37, 'invalid motion inside label window': 16, 'speed variation exceeds window assumption': 6, 'incomplete pose travel window': 5, 'irregular or gapped IMU sampling; no implicit resampling': 5, 'stationary, turning, speed outlier or pose gap': 4}

### 20261002_paper_locD_pair_front
- samples: **277**; per run: pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'coarse_rock': 48, 'boundary': 113, 'smooth': 68, 'fine_gravel': 48}
- Mz: n 277 (missing 0), mean 0.5908, std 0.6972, min 0.0001, max 2.5885; per surface means coarse_rock 1.593, boundary 0.430, smooth 0.000, fine_gravel 0.804
- Momega: n 277 (missing 0), mean 0.1296, std 0.1409, min 0.0003, max 0.5585; per surface means coarse_rock 0.322, boundary 0.099, smooth 0.009, fine_gravel 0.179
- Mp_sim: n 277 (missing 0), mean 0.9366, std 0.1637, min 0.7126, max 1.4960; per surface means coarse_rock 1.025, boundary 0.946, smooth 0.875, fine_gravel 0.913
- views per sample: mean 5.5, min 3, max 6 (total 1530)
- camera distance (all views) 1.96-4.62 m; views per 1 m bin {1: 1, 2: 605, 3: 624, 4: 300}
- label window 2.00-2.00 s (mean 2.00)
- rejections: {'invalid motion inside label window': 16, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 9, 'image association: patch outside the support of every candidate aerial view': 8, 'speed variation exceeds window assumption': 6, 'incomplete pose travel window': 5, 'irregular or gapped IMU sampling; no implicit resampling': 5, 'stationary, turning, speed outlier or pose gap': 4}

### 20261002_paper_locD_front_dist1to10_byview
- samples: **4837**; per run: pcD_run01 1169, pcD_run02 1257, pcD_run04 1188, pcD_run05 1223
- per surface: {'coarse_rock': 768, 'boundary': 2039, 'smooth': 1235, 'fine_gravel': 795}
- Mz: n 4837 (missing 0), mean 0.5619, std 0.6996, min 0.0001, max 2.5885; per surface means coarse_rock 1.620, boundary 0.420, smooth 0.000, fine_gravel 0.775
- Momega: n 4837 (missing 0), mean 0.1246, std 0.1416, min 0.0003, max 0.5585; per surface means coarse_rock 0.329, boundary 0.097, smooth 0.009, fine_gravel 0.177
- Mp_sim: n 4837 (missing 0), mean 0.9469, std 0.1664, min 0.6987, max 1.4960; per surface means coarse_rock 1.069, boundary 0.952, smooth 0.876, fine_gravel 0.927
- camera distance (single view) 1.96-10.00 m, mean 5.80
- label window 2.00-2.00 s (mean 2.00)
- rejections: {'invalid motion inside label window': 16, 'image association: patch outside the support of every candidate aerial view': 12, 'speed variation exceeds window assumption': 6, 'incomplete pose travel window': 5, 'image association: no aerial view precedes this label within the lead window with the robot clear of the patch': 5, 'irregular or gapped IMU sampling; no implicit resampling': 5, 'stationary, turning, speed outlier or pose gap': 4}

### 20261002_paper_pair_drone_ACD
- samples: **1175**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 66, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53, pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50, pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'fine_gravel': 216, 'boundary': 522, 'smooth': 235, 'coarse_rock': 202}
- Mz: n 1175 (missing 0), mean 0.6406, std 0.6902, min 0.0001, max 2.9514; per surface means fine_gravel 0.843, boundary 0.503, smooth 0.015, coarse_rock 1.509
- Momega: n 1175 (missing 0), mean 0.1768, std 0.1493, min 0.0003, max 0.7586; per surface means fine_gravel 0.207, boundary 0.147, smooth 0.051, coarse_rock 0.368
- Mp_sim: n 1174 (missing 1), mean 0.6412, std 0.3364, min 0.0614, max 1.4960; per surface means fine_gravel 0.716, boundary 0.633, smooth 0.619, coarse_rock 0.607
- views per sample: mean 6.0, min 1, max 8 (total 7108)
- camera distance (all views) 0.00-9.25 m; views per 1 m bin {0: 1348, 1: 1011, 2: 955, 3: 953, 4: 910, 5: 849, 6: 661, 7: 325, 8: 95, 9: 1}
- label window 2.00-2.02 s (mean 2.00)

### 20261002_paper_pair_front_ACD
- samples: **1175**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 66, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53, pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50, pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'fine_gravel': 216, 'boundary': 522, 'smooth': 235, 'coarse_rock': 202}
- Mz: n 1175 (missing 0), mean 0.6406, std 0.6902, min 0.0001, max 2.9514; per surface means fine_gravel 0.843, boundary 0.503, smooth 0.015, coarse_rock 1.509
- Momega: n 1175 (missing 0), mean 0.1768, std 0.1493, min 0.0003, max 0.7586; per surface means fine_gravel 0.207, boundary 0.147, smooth 0.051, coarse_rock 0.368
- Mp_sim: n 1174 (missing 1), mean 0.6412, std 0.3364, min 0.0614, max 1.4960; per surface means fine_gravel 0.716, boundary 0.633, smooth 0.619, coarse_rock 0.607
- views per sample: mean 5.6, min 1, max 7 (total 6575)
- camera distance (all views) 1.64-6.35 m; views per 1 m bin {1: 57, 2: 2262, 3: 2592, 4: 1479, 5: 180, 6: 5}
- label window 2.00-2.02 s (mean 2.00)

### 20261002_paper_pair_drone_ACD_mpsim
- samples: **1174**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 65, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53, pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50, pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'fine_gravel': 216, 'boundary': 521, 'smooth': 235, 'coarse_rock': 202}
- Mz: n 1174 (missing 0), mean 0.6411, std 0.6903, min 0.0001, max 2.9514; per surface means fine_gravel 0.843, boundary 0.503, smooth 0.015, coarse_rock 1.509
- Momega: n 1174 (missing 0), mean 0.1769, std 0.1493, min 0.0003, max 0.7586; per surface means fine_gravel 0.207, boundary 0.147, smooth 0.051, coarse_rock 0.368
- Mp_sim: n 1174 (missing 0), mean 0.6412, std 0.3364, min 0.0614, max 1.4960; per surface means fine_gravel 0.716, boundary 0.633, smooth 0.619, coarse_rock 0.607
- views per sample: mean 6.0, min 1, max 8 (total 7101)
- camera distance (all views) 0.00-9.25 m; views per 1 m bin {0: 1347, 1: 1010, 2: 954, 3: 952, 4: 909, 5: 848, 6: 660, 7: 325, 8: 95, 9: 1}
- label window 2.00-2.02 s (mean 2.00)

### 20261002_paper_pair_front_ACD_mpsim
- samples: **1174**; per run: pcA_run01 55, pcA_run02 71, pcA_run03 65, pcA_run04 69, pcA_run05 61, pcA_run06 64, pcA_run07 54, pcA_run08 53, pcC_run01 60, pcC_run03 65, pcC_run04 49, pcC_run05 60, pcC_run06 59, pcC_run07 62, pcC_run08 50, pcD_run01 67, pcD_run02 71, pcD_run04 67, pcD_run05 72
- per surface: {'fine_gravel': 216, 'boundary': 521, 'smooth': 235, 'coarse_rock': 202}
- Mz: n 1174 (missing 0), mean 0.6411, std 0.6903, min 0.0001, max 2.9514; per surface means fine_gravel 0.843, boundary 0.503, smooth 0.015, coarse_rock 1.509
- Momega: n 1174 (missing 0), mean 0.1769, std 0.1493, min 0.0003, max 0.7586; per surface means fine_gravel 0.207, boundary 0.147, smooth 0.051, coarse_rock 0.368
- Mp_sim: n 1174 (missing 0), mean 0.6412, std 0.3364, min 0.0614, max 1.4960; per surface means fine_gravel 0.716, boundary 0.633, smooth 0.619, coarse_rock 0.607
- views per sample: mean 5.6, min 1, max 7 (total 6569)
- camera distance (all views) 1.64-6.35 m; views per 1 m bin {1: 57, 2: 2260, 3: 2589, 4: 1478, 5: 180, 6: 5}
- label window 2.00-2.02 s (mean 2.00)
