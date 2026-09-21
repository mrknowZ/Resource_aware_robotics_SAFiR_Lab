#!/usr/bin/env python3
"""
Analysis of Mz predictability: variance decomposition, dynamics confounding,
spatial structure, and label noise floor.

Reads: results/20260921_dataset_rebuild_corrected/dataset/dataset.json (READ ONLY)
Writes: results/20260921_label_analysis/*.json, *.csv (own output dir)
"""
import json
import math
from collections import defaultdict

import numpy as np
from scipy import stats

REPO = "/home/holetown/resource_aware_exploration"
DATASET = f"{REPO}/results/20260921_dataset_rebuild_corrected/dataset/dataset.json"
OUTDIR = f"{REPO}/results/20260921_label_analysis"

with open(DATASET) as f:
    d = json.load(f)

samples = d["samples"]
n = len(samples)
print(f"n samples = {n}")

runs = sorted(set(s["run_id"] for s in samples))
print(f"n runs = {len(runs)}: {runs}")

# Basic arrays
Mz = np.array([s["Mz"] for s in samples], dtype=float)
speed = np.array([s["speed_m_s"] for s in samples], dtype=float)
alpha_s = np.array([s["alpha_s"] for s in samples], dtype=float)
t = np.array([s["t"] for s in samples], dtype=float)
run_id = np.array([s["run_id"] for s in samples])
seg_id = np.array([s["segment_id"] for s in samples], dtype=int)
xy = np.array([[s["xy_yaw"][0], s["xy_yaw"][1]] for s in samples], dtype=float)
yaw = np.array([s["xy_yaw"][2] for s in samples], dtype=float)
split = np.array([s["split"] for s in samples])
robot_clearance = np.array([s["robot_clearance_m"] for s in samples], dtype=float)

results = {}

# ---------------------------------------------------------------------------
# 1. Variance decomposition / ICC
# ---------------------------------------------------------------------------
print("\n=== 1. Variance decomposition (ICC) ===")

grand_mean = Mz.mean()
ss_total = np.sum((Mz - grand_mean) ** 2)

# One-way random effects ANOVA ICC(1)
group_stats = []
for r in runs:
    mask = run_id == r
    ni = mask.sum()
    mi = Mz[mask].mean()
    group_stats.append((r, ni, mi, Mz[mask].var(ddof=0)))

k = len(runs)  # number of groups
N = n
# Between-group sum of squares
ss_between = sum(ni * (mi - grand_mean) ** 2 for (_, ni, mi, _) in group_stats)
ss_within = sum(np.sum((Mz[run_id == r] - mi) ** 2) for (r, ni, mi, _) in group_stats)

df_between = k - 1
df_within = N - k
ms_between = ss_between / df_between
ms_within = ss_within / df_within

# n0 for unbalanced design (Fisher/ANOVA ICC formula)
sum_ni = sum(ni for (_, ni, _, _) in group_stats)
sum_ni2 = sum(ni ** 2 for (_, ni, _, _) in group_stats)
n0 = (sum_ni - sum_ni2 / sum_ni) / df_between

icc1 = (ms_between - ms_within) / (ms_between + (n0 - 1) * ms_within)

# Also report simple variance-ratio decomposition (not F-based), which is
# more directly interpretable: fraction of total SS that is between-run.
var_between_frac_ss = ss_between / ss_total
var_within_frac_ss = ss_within / ss_total

# F-test for whether run means differ
F = ms_between / ms_within
p_value = 1 - stats.f.cdf(F, df_between, df_within)

print(f"Grand mean Mz = {grand_mean:.6g}, total var = {Mz.var(ddof=0):.6g}")
print(f"k runs = {k}, N = {N}, n0 = {n0:.3f}")
print(f"SS_between = {ss_between:.6g} ({var_between_frac_ss*100:.1f}% of SS_total)")
print(f"SS_within  = {ss_within:.6g} ({var_within_frac_ss*100:.1f}% of SS_total)")
print(f"MS_between = {ms_between:.6g}, MS_within = {ms_within:.6g}")
print(f"F({df_between},{df_within}) = {F:.3f}, p = {p_value:.4g}")
print(f"ICC(1) [one-way random effects] = {icc1:.4f}")

results["icc"] = {
    "n_samples": int(N),
    "n_runs": int(k),
    "n0": float(n0),
    "grand_mean_Mz": float(grand_mean),
    "total_var_Mz": float(Mz.var(ddof=0)),
    "ss_between": float(ss_between),
    "ss_within": float(ss_within),
    "ss_between_frac": float(var_between_frac_ss),
    "ss_within_frac": float(var_within_frac_ss),
    "ms_between": float(ms_between),
    "ms_within": float(ms_within),
    "F": float(F),
    "df_between": int(df_between),
    "df_within": int(df_within),
    "p_value": float(p_value),
    "ICC1": float(icc1),
    "per_run": [
        {"run_id": r, "n": int(ni), "mean_Mz": float(mi), "var_Mz": float(vi)}
        for (r, ni, mi, vi) in group_stats
    ],
}

# ICC also on log-transformed Mz since Mz is itself already log1p(bandpower),
# but its distribution across samples may still be skewed (near-zero heavy).
# Report a rank-based version too: ICC using ranks (more robust to skew).
Mz_rank = stats.rankdata(Mz)
grand_mean_rk = Mz_rank.mean()
ss_total_rk = np.sum((Mz_rank - grand_mean_rk) ** 2)
ss_between_rk = sum(
    (Mz_rank[run_id == r]).size * (Mz_rank[run_id == r].mean() - grand_mean_rk) ** 2
    for r in runs
)
ss_within_rk = ss_total_rk - ss_between_rk
ms_between_rk = ss_between_rk / df_between
ms_within_rk = ss_within_rk / df_within
icc1_rank = (ms_between_rk - ms_within_rk) / (ms_between_rk + (n0 - 1) * ms_within_rk)
print(f"ICC(1) on rank(Mz) = {icc1_rank:.4f}  (SS_between frac = {ss_between_rk/ss_total_rk*100:.1f}%)")
results["icc"]["ICC1_rank"] = float(icc1_rank)
results["icc"]["ss_between_frac_rank"] = float(ss_between_rk / ss_total_rk)

# ---------------------------------------------------------------------------
# 2. Confounding with vehicle dynamics
# ---------------------------------------------------------------------------
print("\n=== 2. Confounding with vehicle dynamics ===")

# derive |yaw rate| by finite-differencing yaw within each (run_id, segment_id)
# sorted by t. yaw is in xy_yaw[2], radians presumably.
yaw_rate_abs = np.full(n, np.nan)
idx_by_run = defaultdict(list)
for i, r in enumerate(run_id):
    idx_by_run[r].append(i)

for r, idxs in idx_by_run.items():
    idxs_sorted = sorted(idxs, key=lambda i: t[i])
    for a, b in zip(idxs_sorted[:-1], idxs_sorted[1:]):
        dt = t[b] - t[a]
        if dt <= 0:
            continue
        dyaw = yaw[b] - yaw[a]
        # wrap to [-pi, pi]
        dyaw = (dyaw + math.pi) % (2 * math.pi) - math.pi
        rate = abs(dyaw) / dt
        # assign to the later sample (rate leading up to it), consistent with "yaw rate at this sample"
        yaw_rate_abs[b] = rate

# time-within-run (normalized 0..1) and also raw t, and segment_id itself
time_within_run = np.full(n, np.nan)
for r, idxs in idx_by_run.items():
    ts = t[idxs]
    tmin, tmax = ts.min(), ts.max()
    span = tmax - tmin if tmax > tmin else 1.0
    for i in idxs:
        time_within_run[i] = (t[i] - tmin) / span

def pooled_and_within_spearman(x, y, label):
    valid = ~np.isnan(x) & ~np.isnan(y)
    xv, yv = x[valid], y[valid]
    rho_p, p_p = stats.spearmanr(xv, yv)
    n_p = valid.sum()
    within = {}
    rhos = []
    ns = []
    for r in runs:
        mask = (run_id == r) & valid
        if mask.sum() < 4:
            continue
        rho_r, p_r = stats.spearmanr(x[mask], y[mask])
        within[r] = {"rho": float(rho_r) if not np.isnan(rho_r) else None,
                      "p": float(p_r) if not np.isnan(p_r) else None,
                      "n": int(mask.sum())}
        if not np.isnan(rho_r):
            rhos.append(rho_r)
            ns.append(mask.sum())
    # Fisher-z weighted average of within-run rhos as a pooled-within estimate
    if rhos:
        zs = np.arctanh(np.clip(rhos, -0.999, 0.999))
        weights = np.array(ns) - 3
        weights = np.clip(weights, 1, None)
        z_avg = np.average(zs, weights=weights)
        rho_within_avg = np.tanh(z_avg)
    else:
        rho_within_avg = None
    print(f"{label}: pooled rho={rho_p:.3f} (p={p_p:.3g}, n={n_p}); "
          f"within-run weighted-avg rho={rho_within_avg if rho_within_avg is None else round(rho_within_avg,3)} "
          f"(from {len(rhos)} runs)")
    return {
        "pooled_rho": float(rho_p), "pooled_p": float(p_p), "pooled_n": int(n_p),
        "within_run_weighted_avg_rho": None if rho_within_avg is None else float(rho_within_avg),
        "within_run": within,
    }

results["confounding"] = {}
results["confounding"]["speed_m_s"] = pooled_and_within_spearman(speed, Mz, "Mz vs speed_m_s")
results["confounding"]["alpha_s"] = pooled_and_within_spearman(alpha_s, Mz, "Mz vs alpha_s")
results["confounding"]["yaw_rate_abs"] = pooled_and_within_spearman(yaw_rate_abs, Mz, "Mz vs |yaw_rate|")
results["confounding"]["segment_id"] = pooled_and_within_spearman(seg_id.astype(float), Mz, "Mz vs segment_id")
results["confounding"]["time_within_run"] = pooled_and_within_spearman(time_within_run, Mz, "Mz vs time_within_run")
results["confounding"]["robot_clearance_m"] = pooled_and_within_spearman(robot_clearance, Mz, "Mz vs robot_clearance_m")

# ---------------------------------------------------------------------------
# 3. Spatial structure
# ---------------------------------------------------------------------------
print("\n=== 3. Spatial structure ===")

# 3a. Spatial autocorrelation / semivariogram: bin same-run pairs by distance,
# report mean |Mz_i - Mz_j|. Cross-run pairs are meaningless spatially (different
# sites), so restrict to within-run pairs.
bins_m = [0, 1.5, 3, 5, 8, 12, 20, 30, 50, 1e9]
bin_labels = [f"{bins_m[i]:g}-{bins_m[i+1]:g}" for i in range(len(bins_m) - 1)]
bin_sums = np.zeros(len(bin_labels))
bin_counts = np.zeros(len(bin_labels), dtype=int)
bin_sqsums = np.zeros(len(bin_labels))

pair_dists = []
pair_absdiffs = []

for r, idxs in idx_by_run.items():
    idxs = np.array(idxs)
    if len(idxs) < 2:
        continue
    for ii in range(len(idxs)):
        for jj in range(ii + 1, len(idxs)):
            a, b = idxs[ii], idxs[jj]
            dist = np.linalg.norm(xy[a] - xy[b])
            absdiff = abs(Mz[a] - Mz[b])
            pair_dists.append(dist)
            pair_absdiffs.append(absdiff)
            bidx = np.searchsorted(bins_m, dist, side="right") - 1
            bidx = min(bidx, len(bin_labels) - 1)
            bin_sums[bidx] += absdiff
            bin_sqsums[bidx] += absdiff ** 2
            bin_counts[bidx] += 1

pair_dists = np.array(pair_dists)
pair_absdiffs = np.array(pair_absdiffs)

print(f"total within-run pairs = {len(pair_dists)}")
semivariogram = []
for lbl, s, c, sq in zip(bin_labels, bin_sums, bin_counts, bin_sqsums):
    if c > 0:
        mean = s / c
        var = sq / c - mean ** 2
        sd = math.sqrt(max(var, 0))
        se = sd / math.sqrt(c)
    else:
        mean = None
        se = None
    print(f"  dist {lbl} m: n_pairs={c}, mean|dMz|={mean if mean is None else round(mean,5)} +/- {se if se is None else round(se,5)}")
    semivariogram.append({"bin": lbl, "n_pairs": int(c),
                           "mean_abs_dMz": None if mean is None else float(mean),
                           "se_abs_dMz": None if se is None else float(se)})
results["spatial_semivariogram"] = semivariogram

# correlation of distance vs abs diff (within-run pairs), Spearman
if len(pair_dists) > 3:
    rho_dist, p_dist = stats.spearmanr(pair_dists, pair_absdiffs)
    print(f"Spearman(distance, |dMz|) over within-run pairs: rho={rho_dist:.3f}, p={p_dist:.3g}, n={len(pair_dists)}")
    results["spatial_dist_vs_absdiff_spearman"] = {"rho": float(rho_dist), "p": float(p_dist), "n": int(len(pair_dists))}

# 3b. KNN predictor of Mz from (x,y) alone, leave-one-run-out (train on 8, test on held-out run)
print("\n--- KNN spatial predictor, leave-one-run-out ---")

def knn_predict(train_xy, train_mz, test_xy, k):
    preds = np.zeros(len(test_xy))
    for i, p in enumerate(test_xy):
        d = np.linalg.norm(train_xy - p, axis=1)
        order = np.argsort(d)[:k]
        preds[i] = train_mz[order].mean()
    return preds

knn_results = {}
for k_nn in [1, 3, 5]:
    all_true = []
    all_pred = []
    per_run_rho = {}
    for held_out in runs:
        test_mask = run_id == held_out
        train_mask = ~test_mask
        if test_mask.sum() < 2 or train_mask.sum() < k_nn:
            continue
        preds = knn_predict(xy[train_mask], Mz[train_mask], xy[test_mask], k_nn)
        all_true.extend(Mz[test_mask].tolist())
        all_pred.extend(preds.tolist())
        if test_mask.sum() >= 4:
            rho_r, _ = stats.spearmanr(Mz[test_mask], preds)
            per_run_rho[held_out] = None if np.isnan(rho_r) else float(rho_r)
    all_true = np.array(all_true)
    all_pred = np.array(all_pred)
    rho_pooled, p_pooled = stats.spearmanr(all_true, all_pred)
    rmse = math.sqrt(np.mean((all_true - all_pred) ** 2))
    # baseline: predict global train mean each fold (i.e. mean Mz excluding held-out run)
    baseline_preds = []
    baseline_true = []
    for held_out in runs:
        test_mask = run_id == held_out
        train_mask = ~test_mask
        if test_mask.sum() < 2:
            continue
        base_mean = Mz[train_mask].mean()
        baseline_preds.extend([base_mean] * test_mask.sum())
        baseline_true.extend(Mz[test_mask].tolist())
    baseline_rmse = math.sqrt(np.mean((np.array(baseline_true) - np.array(baseline_preds)) ** 2))
    print(f"k={k_nn}: pooled rho={rho_pooled:.3f} (p={p_pooled:.3g}, n={len(all_true)}), "
          f"RMSE={rmse:.6g}  [baseline mean-only RMSE={baseline_rmse:.6g}]")
    knn_results[f"k={k_nn}"] = {
        "pooled_rho": float(rho_pooled), "pooled_p": float(p_pooled), "n": int(len(all_true)),
        "rmse": float(rmse), "baseline_rmse": float(baseline_rmse),
        "per_run_rho": per_run_rho,
    }
results["knn_spatial_loro"] = knn_results

# ---------------------------------------------------------------------------
# 4. Label reliability / noise floor
# ---------------------------------------------------------------------------
print("\n=== 4. Label reliability / noise floor ===")

# For pairs of consecutive samples (by t) within the same segment_id (and run_id),
# compute |Mz_i - Mz_j| and also spatial separation.
consec_diffs = []
consec_dists = []
consec_dt = []
for r, idxs in idx_by_run.items():
    idxs = np.array(idxs)
    segs = seg_id[idxs]
    for s in set(segs):
        seg_idxs = idxs[segs == s]
        if len(seg_idxs) < 2:
            continue
        seg_idxs_sorted = sorted(seg_idxs, key=lambda i: t[i])
        for a, b in zip(seg_idxs_sorted[:-1], seg_idxs_sorted[1:]):
            consec_diffs.append(abs(Mz[a] - Mz[b]))
            consec_dists.append(np.linalg.norm(xy[a] - xy[b]))
            consec_dt.append(t[b] - t[a])

consec_diffs = np.array(consec_diffs)
consec_dists = np.array(consec_dists)
consec_dt = np.array(consec_dt)

print(f"n consecutive same-segment pairs = {len(consec_diffs)}")
if len(consec_diffs):
    print(f"mean spacing = {consec_dists.mean():.3f} m, mean dt = {consec_dt.mean():.3f} s")
    print(f"mean |dMz| = {consec_diffs.mean():.6g}, median = {np.median(consec_diffs):.6g}, "
          f"sd = {consec_diffs.std(ddof=1):.6g}")
    # noise floor as RMS of consecutive diffs / sqrt(2) (assuming independent equal-variance noise on each)
    rms_diff = math.sqrt(np.mean(consec_diffs ** 2))
    noise_sd_est = rms_diff / math.sqrt(2)
    print(f"RMS(dMz) = {rms_diff:.6g}  =>  implied per-sample label noise sd ~= {noise_sd_est:.6g}")

    total_sd = Mz.std(ddof=0)
    # max achievable correlation if noise variance = noise_sd_est^2, true variance = total_var - noise_var
    noise_var = noise_sd_est ** 2
    total_var = Mz.var(ddof=0)
    true_var = max(total_var - noise_var, 0)
    max_r2 = true_var / total_var if total_var > 0 else float('nan')
    max_rho = math.sqrt(max_r2) if max_r2 >= 0 else float('nan')
    print(f"total sd(Mz) = {total_sd:.6g}, implied max achievable |correlation| ~= sqrt(1 - noise_var/total_var) = {max_rho:.3f}")

    # Robust (median-based) noise estimate: for two iid normal noise draws,
    # median(|diff|) = sigma_diff * 0.6745, sigma_diff = sqrt(2)*sigma_noise
    median_diff = np.median(consec_diffs)
    robust_noise_sd = median_diff / (math.sqrt(2) * 0.6745)
    robust_noise_var = robust_noise_sd ** 2
    robust_max_r2 = max(1 - robust_noise_var / total_var, 0) if total_var > 0 else float('nan')
    robust_max_rho = math.sqrt(robust_max_r2)
    print(f"[robust/median] implied noise sd ~= {robust_noise_sd:.6g} => implied max rho ~= {robust_max_rho:.3f}")

    # Trimmed estimate: exclude the 2 largest jumps (likely discrete real
    # terrain transitions, e.g. curb/pothole crossings, not measurement noise)
    order = np.argsort(consec_diffs)
    trimmed = consec_diffs[order[:-2]] if len(consec_diffs) > 2 else consec_diffs
    rms_trimmed = math.sqrt(np.mean(trimmed ** 2))
    noise_sd_trimmed = rms_trimmed / math.sqrt(2)
    max_rho_trimmed = math.sqrt(max(1 - (noise_sd_trimmed ** 2) / total_var, 0)) if total_var > 0 else float('nan')
    print(f"[trimmed, excl. top-2 jumps] RMS(dMz)={rms_trimmed:.6g} => noise sd ~= {noise_sd_trimmed:.6g} "
          f"=> implied max rho ~= {max_rho_trimmed:.3f}")

    results["label_noise"] = {
        "n_pairs": int(len(consec_diffs)),
        "mean_spacing_m": float(consec_dists.mean()),
        "mean_dt_s": float(consec_dt.mean()),
        "mean_abs_dMz": float(consec_diffs.mean()),
        "median_abs_dMz": float(np.median(consec_diffs)),
        "sd_abs_dMz": float(consec_diffs.std(ddof=1)),
        "rms_dMz": float(rms_diff),
        "implied_noise_sd": float(noise_sd_est),
        "total_sd_Mz": float(total_sd),
        "implied_max_rho": float(max_rho),
        "robust_median_noise_sd": float(robust_noise_sd),
        "robust_median_max_rho": float(robust_max_rho),
        "trimmed_excl_top2_rms_dMz": float(rms_trimmed),
        "trimmed_excl_top2_noise_sd": float(noise_sd_trimmed),
        "trimmed_excl_top2_max_rho": float(max_rho_trimmed),
        "percentiles_abs_dMz": {
            str(p): float(np.percentile(consec_diffs, p)) for p in [10, 25, 50, 75, 90, 95]
        },
    }

    # also do this WITHIN-RUN only decomposition (it already is within-run/within-segment,
    # but let's also compare against overall within-run sd for context)
    within_run_sds = []
    for r in runs:
        mask = run_id == r
        if mask.sum() >= 2:
            within_run_sds.append(Mz[mask].std(ddof=0))
    print(f"mean within-run sd(Mz) across runs = {np.mean(within_run_sds):.6g}")
    results["label_noise"]["mean_within_run_sd_Mz"] = float(np.mean(within_run_sds))

# Save distributions of consecutive-pair spacing for sanity check
results["consec_pair_spacing_summary"] = {
    "min_m": float(consec_dists.min()) if len(consec_dists) else None,
    "max_m": float(consec_dists.max()) if len(consec_dists) else None,
    "mean_m": float(consec_dists.mean()) if len(consec_dists) else None,
}

# segment size distribution (context for label-noise section)
seg_sizes = []
for r, idxs in idx_by_run.items():
    idxs = np.array(idxs)
    segs = seg_id[idxs]
    for s in set(segs):
        seg_sizes.append(int((s == segs).sum()))
seg_sizes = np.array(seg_sizes)
results["segment_size_distribution"] = {
    "n_segments": int(len(seg_sizes)),
    "counts_by_size": {int(sz): int((seg_sizes == sz).sum()) for sz in sorted(set(seg_sizes.tolist()))},
}
print(f"\nn segments = {len(seg_sizes)}, size counts = {results['segment_size_distribution']['counts_by_size']}")

# ---------------------------------------------------------------------------
with open(f"{OUTDIR}/results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nWrote {OUTDIR}/results.json")
