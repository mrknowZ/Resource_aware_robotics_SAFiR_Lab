#!/usr/bin/env python3
"""One reproducible entry point for the positive-control programme (workstream P).

  captures + layout.json --> dataset --> per-sample surface labels --> H4 surface-type
  oracle --> H5 models (ResNet18/DINOv2/DINOv3/colour-ridge/constant) --> cluster bootstrap.

See docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md ("Interface between S and P",
"Fixed capture settings"). This script never touches the simulator; it only reads
capture folders another agent (workstream S) produced.

Steps (``--steps a,b,...``; each is skipped if its output already exists, unless
``--force``, in which case the previous output is renamed aside with a timestamp,
never deleted):

  dataset  scripts/build_route_dataset.py over every ``--capture`` -> datasets/<name>/
  labels   per-sample surface label from ``--layout`` geometry (or, with
           ``--surface-source terrain``, from each sample's own recorded ``terrain``
           field -- used only to exercise the oracle/bootstrap code path on datasets
           built before any test track existed) -> datasets/<name>/surface_labels.json
  oracle   H4: leave-one-run-out, predict each held-out sample by its surface's
           training-fold mean Mz (fallback: training mean); cluster-bootstrap the
           RMSE/MAE difference against the constant predictor, by run
           -> results/<name>/oracle/
  models   H5: scripts/loro_cv.py (constant, optional colour ridge, ResNet18, DINOv2,
           DINOv3) -> results/<name>/models/
  bootstrap scripts/bootstrap_eval.py over the models fold -> results/<name>/models/

Every command run is appended to results/<name>/pipeline_log.md with its exact
argv, the git commit and the interpreter (sys.executable), so the run is
reproducible and auditable.

Frame conventions (verified against ml/aerial_features/hercules_import.py and
tested in scripts/tests/test_positive_control_pipeline.py):

  - A dataset sample's ``xy_yaw`` is ``(x_east, y_north, yaw_enu_rad)`` metres, per
    ``ml.aerial_features.hercules_import.ned_pose_row_to_enu``: ``x_enu(east) =
    y_ned``, ``y_enu(north) = x_ned``.
  - ``layout.json`` polygons (``polygon_ne_m``) are ``[north, east]`` pairs in the
    AirSim world-NED metres of the capture session (same origin as the ``px, py``
    columns -- north, east -- of ``Husky1/pose_world_frame.txt``).
  - So a sample's patch centre in the layout's (north, east) convention is
    ``(n, e) = (xy_yaw[1], xy_yaw[0])`` -- see ``enu_xy_to_ne`` below.
  - This script assumes every ``--capture`` passed together with one ``--layout``
    shares that layout's coordinate origin (one AirSim session / one PlayerStart).
    It does not and cannot verify that from the capture data alone; that is
    workstream S's responsibility (recorded in each capture's ``route.json``).

Usage (real test-track captures, once workstream S has produced them):

  scripts/positive_control_pipeline.py 20260926_positive_control \\
      --layout results/20260926_test_track/layout.json \\
      --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json \\
      --capture experiments/<run1>_capture:R1:mixed \\
      --capture experiments/<run2>_capture:R2:mixed ... \\
      --models resnet18 dinov2 dinov3 --ridge --epochs 40 --seeds 0 1 2 --device cuda

Run only part of the pipeline, e.g. after the dataset already exists:

  scripts/positive_control_pipeline.py 20260926_positive_control \\
      --layout results/20260926_test_track/layout.json --steps labels,oracle
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import datetime
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Geometry: point-in-polygon, boundary distance, NED/ENU handling.
# ---------------------------------------------------------------------------


def enu_xy_to_ne(x_east, y_north):
    """Dataset ``xy_yaw[:2]`` (ENU east, north metres) -> layout (north, east) metres.

    ``ml/aerial_features/hercules_import.py`` converts a world-NED pose row
    ``(t, x_n, y_n, z_n, ...)`` to ENU with ``x_enu(east) = y_ned`` and
    ``y_enu(north) = x_ned`` (``ned_pose_row_to_enu``). ``layout.json`` polygons are
    given directly in the world-NED (north, east) metres of ``pose_world_frame.txt``'s
    ``px, py`` columns. Inverting the importer's convention: ``north = y_north``,
    ``east = x_east`` -- i.e. this is the identity on the pair, just relabelled;
    written out explicitly so the two frames are never silently swapped.
    """
    return (float(y_north), float(x_east))


def point_segment_distance(p, a, b):
    p = np.asarray(p, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    ab = b - a
    denom = float(ab @ ab)
    if denom < 1e-12:
        return float(np.linalg.norm(p - a))
    t = float((p - a) @ ab / denom)
    t = max(0.0, min(1.0, t))
    proj = a + t * ab
    return float(np.linalg.norm(p - proj))


def point_in_polygon(point, poly):
    """Ray casting. ``poly``: list of >= 3 ``(x, y)`` vertices, implicitly closed."""
    x, y = point
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < x_int:
                inside = not inside
    return inside


def polygon_boundary_distance(point, poly):
    n = len(poly)
    return min(point_segment_distance(point, poly[i], poly[(i + 1) % n]) for i in range(n))


def classify_point(n, e, strips, boundary_margin_m=1.0):
    """Return ``(surface, strip_name, distance_to_nearest_boundary_m)``.

    ``surface`` is a strip's ``surface`` string, or ``'boundary'`` (within
    ``boundary_margin_m`` of an edge -- including a point that lies inside more
    than one strip, which can only happen at/near a shared edge) or ``'none'``
    (outside every strip and not near any edge).
    """
    contains = []
    min_dist_all = math.inf
    for strip in strips:
        poly = [tuple(v) for v in strip['polygon_ne_m']]
        d = polygon_boundary_distance((n, e), poly)
        min_dist_all = min(min_dist_all, d)
        if point_in_polygon((n, e), poly):
            contains.append((strip, d))
    if len(contains) == 0:
        if min_dist_all <= boundary_margin_m:
            return ('boundary', None, min_dist_all)
        return ('none', None, min_dist_all)
    if len(contains) > 1:
        return ('boundary', None, min(d for _, d in contains))
    strip, d = contains[0]
    if d <= boundary_margin_m:
        return ('boundary', strip['name'], d)
    return (strip['surface'], strip['name'], d)


def compute_labels(samples, layout, boundary_margin_m=1.0):
    """samples: dataset.json ``samples`` list. layout: parsed layout.json.
    Returns {patch_id: {run_id, surface, strip, n_m, e_m, distance_to_boundary_m, Mz}}."""
    strips = layout['strips']
    out = {}
    for s in samples:
        x_east, y_north = s['xy_yaw'][0], s['xy_yaw'][1]
        n, e = enu_xy_to_ne(x_east, y_north)
        surface, strip_name, dist = classify_point(n, e, strips, boundary_margin_m)
        out[s['patch_id']] = {'run_id': s['run_id'], 'surface': surface, 'strip': strip_name,
                              'n_m': n, 'e_m': e, 'distance_to_boundary_m': dist, 'Mz': s['Mz']}
    return out


def labels_from_terrain_field(samples):
    """Use each sample's own recorded ``terrain`` field as its ``surface``. Only for
    exercising the oracle/model code path on a dataset built before any test track
    existed (see module docstring); never a substitute for real strip geometry."""
    out = {}
    for s in samples:
        out[s['patch_id']] = {'run_id': s['run_id'], 'surface': s['terrain'], 'strip': None,
                              'n_m': None, 'e_m': None, 'distance_to_boundary_m': None, 'Mz': s['Mz']}
    return out


def summarize_by_surface(labels):
    by_surface = {}
    for rec in labels.values():
        by_surface.setdefault(rec['surface'], []).append(rec['Mz'])
    summary = {}
    for surf, vals in by_surface.items():
        arr = np.array(vals, dtype=float)
        summary[surf] = {'count': int(arr.size), 'mz_mean': float(arr.mean()), 'mz_std': float(arr.std())}
    return summary


# ---------------------------------------------------------------------------
# Cluster bootstrap (by run) -- same statistic style as scripts/bootstrap_eval.py.
# ---------------------------------------------------------------------------


def cluster_bootstrap_rmse_mae(rows, pred_key, target_key='target', run_key='run_id',
                                n_boot=5000, seed=0):
    """rows: list of dicts with at least target_key, pred_key, run_key. Returns
    (point_rmse, point_mae, rmse_samples, mae_samples) over n_boot cluster-by-run resamples."""
    runs = sorted({r[run_key] for r in rows})
    by_run = {u: [r for r in rows if r[run_key] == u] for u in runs}
    rng = np.random.default_rng(seed)

    def stats(rs):
        t = np.array([r[target_key] for r in rs], dtype=float)
        p = np.array([r[pred_key] for r in rs], dtype=float)
        return float(np.sqrt(np.mean((p - t) ** 2))), float(np.mean(np.abs(p - t)))

    point_rmse, point_mae = stats(rows)
    rmse_samples, mae_samples = [], []
    for _ in range(n_boot):
        pick = rng.choice(runs, size=len(runs), replace=True)
        sample_rows = [r for u in pick for r in by_run[u]]
        if not sample_rows:
            continue
        rmse, mae = stats(sample_rows)
        rmse_samples.append(rmse)
        mae_samples.append(mae)
    return point_rmse, point_mae, rmse_samples, mae_samples


def ci95(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return [float('nan'), float('nan')]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


# ---------------------------------------------------------------------------
# Plumbing: logging, skip-if-exists, never-delete-on-force.
# ---------------------------------------------------------------------------


def git_commit():
    r = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=str(REPO), capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else 'unknown (git rev-parse failed)'


def log_entry(log_md, label, extra_lines=()):
    with log_md.open('a') as f:
        f.write(f'## {label}\n\n- time (UTC): {datetime.datetime.utcnow().isoformat()}\n'
                f'- interpreter: {sys.executable}\n- git commit: {git_commit()}\n')
        for line in extra_lines:
            f.write(f'- {line}\n')
        f.write('\n')


def sh(cmd, log_path, log_md, label):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True)
    log_path.write_text(r.stdout + '\n--- stderr ---\n' + r.stderr)
    log_entry(log_md, label, [f'command: `{" ".join(cmd)}`', f'exit code: {r.returncode}',
                              f'log: `{log_path.relative_to(REPO)}`'])
    return r


def move_aside(path):
    """Rename an existing output directory/file aside with a UTC timestamp. Never deletes."""
    if not path.exists():
        return None
    ts = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    dest = path.with_name(path.name + f'_prev_{ts}')
    path.rename(dest)
    print(f'[force] moved existing {path} -> {dest} (not deleted)')
    return dest


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def step_dataset(args, dataset_dir, results_dir, log_md):
    acc = dataset_dir / 'acceptance.json'
    if acc.exists() and not args.force:
        print(f'[dataset] skip (exists): {acc}')
        return json.loads(acc.read_text())
    if dataset_dir.exists():
        if not args.force:
            sys.exit(f'{dataset_dir} exists without acceptance.json (previous run incomplete?) '
                      'and --force was not given; refusing to touch it')
        move_aside(dataset_dir)
    if not args.settings:
        sys.exit('the dataset step requires --settings (capture-settings snapshot)')
    if not args.capture:
        sys.exit('the dataset step requires at least one --capture DIR:RUN:TERRAIN[:SETTINGS]')
    cmd = [sys.executable, str(REPO / 'scripts' / 'build_route_dataset.py'), str(dataset_dir),
           '--settings', str(args.settings)]
    for c in args.capture:
        cmd += ['--capture', c]
    for g in args.gate_override:
        cmd += ['--gate-override', g]
    if getattr(args, 'patch_m', None) is not None:
        cmd += ['--patch-m', str(args.patch_m)]
    if getattr(args, 'spacing_m', None) is not None:
        cmd += ['--spacing-m', str(args.spacing_m)]
    if getattr(args, 'imu_from_motion', False):
        cmd += ['--imu-from-motion']
    if getattr(args, 'label_window_min_s', None) is not None:
        cmd += ['--label-window-min-s', str(args.label_window_min_s)]
    if getattr(args, 'multi_view', False):
        cmd += ['--multi-view']
    if getattr(args, 'imu_gaps_per_window', False):
        cmd += ['--imu-gaps-per-window']
    if getattr(args, 'drone_projection', 'level') != 'level':
        cmd += ['--drone-projection', args.drone_projection]
    if getattr(args, 'drone_ground', 'plane') != 'plane':
        cmd += ['--drone-ground', args.drone_ground]
    r = sh(cmd, results_dir / 'logs' / 'dataset_build.log', log_md, 'dataset (build_route_dataset.py)')
    if r.returncode != 0 or not acc.exists():
        sys.exit(f'dataset build failed (exit {r.returncode}); see {results_dir}/logs/dataset_build.log')
    return json.loads(acc.read_text())


def step_labels(args, dataset_dir, results_dir, log_md):
    out = dataset_dir / 'surface_labels.json'
    if out.exists() and not args.force:
        print(f'[labels] skip (exists): {out}')
        return json.loads(out.read_text())
    ds_path = dataset_dir / 'dataset' / 'dataset.json'
    if not ds_path.exists():
        sys.exit(f'the labels step requires a built dataset: {ds_path} is missing '
                  '(run the dataset step first)')
    data = json.loads(ds_path.read_text())
    samples = data['samples']
    result = {'source_dataset': str(ds_path.resolve()),
              'dataset_sha256': hashlib.sha256(ds_path.read_bytes()).hexdigest(),
              'surface_source': args.surface_source, 'boundary_margin_m': args.boundary_margin_m}
    if args.surface_source == 'layout':
        if not args.layout:
            sys.exit('the labels step with --surface-source layout (default) requires --layout PATH')
        layout_path = Path(args.layout)
        layout = json.loads(layout_path.read_text())
        result['layout_path'] = str(layout_path.resolve())
        result['layout_sha256'] = hashlib.sha256(layout_path.read_bytes()).hexdigest()
        result['layout_fixture'] = bool(layout.get('fixture', False))
        labels = compute_labels(samples, layout, args.boundary_margin_m)
    else:
        labels = labels_from_terrain_field(samples)
        result['note'] = ('surface = each sample\'s recorded terrain field, NOT strip geometry; '
                          'used only to exercise the oracle/model code path end to end')
    result['labels'] = labels
    result['summary'] = summarize_by_surface(labels)
    out.write_text(json.dumps(result, indent=2))
    print(f'[labels] wrote {out} ({len(labels)} samples)')
    for surf, s in result['summary'].items():
        print(f"    {surf:<20} n={s['count']:<5} Mz mean={s['mz_mean']:.5f} std={s['mz_std']:.5f}")
    log_entry(log_md, 'labels', [f'output: `{out.relative_to(REPO)}`', f'surface_source: {args.surface_source}',
                                 f'per-surface summary: {json.dumps(result["summary"])}'])
    return result


def step_oracle(args, dataset_dir, results_dir, log_md):
    if args.metric != 'Mz':   # surface_labels.json stores Mz only; an Mz oracle beside Momega models would mislead
        sys.exit(f'the oracle step supports --metric Mz only (got {args.metric}); for other labels run '
                 f'scripts/pc_eval_report.py --metric {args.metric} on the finished evaluation')
    labels_path = dataset_dir / 'surface_labels.json'
    if not labels_path.exists():
        sys.exit(f'the oracle step requires {labels_path} (run the labels step first)')
    labels = json.loads(labels_path.read_text())['labels']
    out_dir = results_dir / 'oracle'
    summary_path = out_dir / 'oracle_summary.json'
    refused_path = out_dir / 'REFUSED.txt'
    if (summary_path.exists() or refused_path.exists()) and not args.force:
        print(f'[oracle] skip (exists): {out_dir}')
        return json.loads(summary_path.read_text()) if summary_path.exists() else \
            {'status': 'refused', 'reason': refused_path.read_text()}
    if args.force:
        move_aside(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    by_run = {}
    for pid, rec in labels.items():
        by_run.setdefault(rec['run_id'], []).append((pid, rec['surface'], rec['Mz']))
    runs = sorted(by_run)
    if len(runs) < 2:
        msg = (f'the oracle step needs >= 2 runs for leave-one-run-out; found {len(runs)} '
               f'({runs}). Refusing.')
        print(f'[oracle] REFUSED: {msg}')
        refused_path.write_text(msg + '\n')
        log_entry(log_md, 'oracle', [f'REFUSED: {msg}'])
        return {'status': 'refused', 'reason': msg}

    per_sample, per_fold = [], []
    for test_run in runs:
        train = [(pid, surf, mz) for r in runs if r != test_run for (pid, surf, mz) in by_run[r]]
        test = by_run[test_run]
        train_mz = np.array([mz for _, _, mz in train], dtype=float)
        constant_pred = float(train_mz.mean())
        surf_vals = {}
        for _, surf, mz in train:
            surf_vals.setdefault(surf, []).append(mz)
        surf_means = {s: float(np.mean(v)) for s, v in surf_vals.items()}
        fold_rows = []
        for pid, surf, mz in test:
            pred = surf_means.get(surf, constant_pred)
            fold_rows.append({'patch_id': pid, 'run_id': test_run, 'surface': surf,
                              'target': mz, 'oracle': pred, 'constant': constant_pred})
        per_sample += fold_rows
        rmse_o = float(np.sqrt(np.mean([(r['oracle'] - r['target']) ** 2 for r in fold_rows])))
        rmse_c = float(np.sqrt(np.mean([(r['constant'] - r['target']) ** 2 for r in fold_rows])))
        per_fold.append({'test_run': test_run, 'n': len(fold_rows), 'train_surface_means': surf_means,
                         'rmse_oracle': rmse_o, 'rmse_constant': rmse_c})
    (out_dir / 'oracle_predictions.json').write_text(json.dumps(per_sample, indent=2))

    rmse_o_pt, mae_o_pt, rmse_o_boot, mae_o_boot = cluster_bootstrap_rmse_mae(
        per_sample, 'oracle', n_boot=args.n_boot, seed=0)
    rmse_c_pt, mae_c_pt, rmse_c_boot, mae_c_boot = cluster_bootstrap_rmse_mae(
        per_sample, 'constant', n_boot=args.n_boot, seed=0)
    d_rmse_boot = [o - c for o, c in zip(rmse_o_boot, rmse_c_boot)]
    d_mae_boot = [o - c for o, c in zip(mae_o_boot, mae_c_boot)]
    d_rmse, d_mae = rmse_o_pt - rmse_c_pt, mae_o_pt - mae_c_pt
    d_rmse_ci, d_mae_ci = ci95(d_rmse_boot), ci95(d_mae_boot)
    h4_pass = bool(d_rmse_ci[1] < 0)

    summary = {'n_samples': len(per_sample), 'n_runs': len(runs), 'n_boot': args.n_boot,
              'bootstrap': 'cluster by run', 'per_fold': per_fold,
              'oracle': {'rmse': rmse_o_pt, 'mae': mae_o_pt},
              'constant': {'rmse': rmse_c_pt, 'mae': mae_c_pt},
              'd_rmse': d_rmse, 'd_rmse_ci': d_rmse_ci, 'd_mae': d_mae, 'd_mae_ci': d_mae_ci,
              'h4_pass': h4_pass,
              'status': 'evaluation_complete_not_evidence_of_model_skill'}
    summary_path.write_text(json.dumps(summary, indent=2))
    lines = [f'# H4 surface-type oracle vs constant ({len(per_sample)} samples, {len(runs)} runs, '
             f'{args.n_boot} cluster-by-run resamples)', '',
             'Leave-one-run-out. The oracle predicts each held-out sample by its surface\'s '
             'training-fold mean Mz (fallback: training-fold mean overall, if the surface is unseen '
             'in training).', '',
             '| | RMSE | MAE |', '|---|---|---|',
             f'| oracle | {rmse_o_pt:.5f} | {mae_o_pt:.5f} |',
             f'| constant | {rmse_c_pt:.5f} | {mae_c_pt:.5f} |', '',
             f'd(RMSE) = {d_rmse:+.5f}  95% CI [{d_rmse_ci[0]:+.5f}, {d_rmse_ci[1]:+.5f}]',
             f'd(MAE)  = {d_mae:+.5f}  95% CI [{d_mae_ci[0]:+.5f}, {d_mae_ci[1]:+.5f}]', '',
             f'H4 {"PASS" if h4_pass else "not established"}: the 95% CI of the RMSE difference '
             f'{"excludes" if h4_pass else "does not exclude"} 0.']
    (out_dir / 'ORACLE_RESULTS.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    log_entry(log_md, 'oracle', [f'output: `{summary_path.relative_to(REPO)}`',
                                 f'n_samples={len(per_sample)} n_runs={len(runs)}',
                                 f'd_rmse={d_rmse:+.5f} ci={d_rmse_ci} h4_pass={h4_pass}'])
    return summary


def step_models(args, dataset_dir, results_dir, log_md):
    ds_json = dataset_dir / 'dataset' / 'dataset.json'
    if not ds_json.exists():
        sys.exit(f'the models step requires a built dataset: {ds_json} is missing')
    work = results_dir / 'models'
    summary_path = work / 'loro_summary.json'
    refused_path = work / 'REFUSED.txt'
    if (summary_path.exists() or refused_path.exists()) and not args.force:
        print(f'[models] skip (exists): {work}')
        return json.loads(summary_path.read_text()) if summary_path.exists() else \
            {'status': 'refused', 'reason': refused_path.read_text()}
    if args.force:
        move_aside(work)

    data = json.loads(ds_json.read_text())
    runs = sorted({s['run_id'] for s in data['samples']})
    if len(runs) < 3:
        msg = f'scripts/loro_cv.py needs >= 3 runs; found {len(runs)} ({runs}). Refusing.'
        print(f'[models] REFUSED: {msg}')
        work.mkdir(parents=True, exist_ok=True)
        refused_path.write_text(msg + '\n')
        log_entry(log_md, 'models', [f'REFUSED: {msg}'])
        return {'status': 'refused', 'reason': msg}

    cmd = [sys.executable, str(REPO / 'scripts' / 'loro_cv.py'), str(ds_json), str(work),
           '--metric', args.metric, '--epochs', str(args.epochs),
           '--seeds', *[str(s) for s in args.seeds], '--device', args.device,
           '--models', *args.models]
    if args.ridge:
        cmd.append('--ridge')
    if args.resnet_weights:
        cmd += ['--resnet-weights', str(args.resnet_weights)]
    r = sh(cmd, results_dir / 'logs' / 'models.log', log_md, 'models (loro_cv.py)')
    if r.returncode != 0 or not summary_path.exists():
        sys.exit(f'models step failed (exit {r.returncode}); see {results_dir}/logs/models.log')
    return json.loads(summary_path.read_text())


def step_bootstrap(args, dataset_dir, results_dir, log_md):
    work = results_dir / 'models'
    if not (work / 'loro_summary.json').exists():
        if (work / 'REFUSED.txt').exists():
            print(f'[bootstrap] skip: models step was refused ({work}/REFUSED.txt); nothing to bootstrap')
            return {'status': 'skipped', 'reason': 'models step refused'}
        sys.exit(f'the bootstrap step requires the models step output: {work}/loro_summary.json missing')
    out = work / 'bootstrap_summary.json'
    if out.exists() and not args.force:
        print(f'[bootstrap] skip (exists): {out}')
        return json.loads(out.read_text())
    cmd = [sys.executable, str(REPO / 'scripts' / 'bootstrap_eval.py'), str(work),
           '--n-boot', str(args.n_boot)]
    r = sh(cmd, results_dir / 'logs' / 'bootstrap.log', log_md, 'bootstrap (bootstrap_eval.py)')
    if r.returncode != 0 or not out.exists():
        sys.exit(f'bootstrap step failed (exit {r.returncode}); see {results_dir}/logs/bootstrap.log')
    return json.loads(out.read_text())


STEPS = {'dataset': step_dataset, 'labels': step_labels, 'oracle': step_oracle,
         'models': step_models, 'bootstrap': step_bootstrap}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name', help='dataset/results name; used as datasets/<name> and results/<name>')
    ap.add_argument('--results-name', default=None,
                    help='results folder name (results/<results-name>); default: same as name')
    ap.add_argument('--capture', action='append', default=[],
                    help='DIR:RUN_ID:TERRAIN[:SETTINGS], forwarded to build_route_dataset.py '
                         '(repeatable)')
    ap.add_argument('--settings', type=Path,
                    help='default capture-settings snapshot for build_route_dataset.py '
                         '(overridden per-capture by the 4th ":" field)')
    ap.add_argument('--layout', type=Path, help='track layout.json (results/.../layout.json)')
    ap.add_argument('--gate-override', action='append', default=[], metavar='KEY=VALUE',
                    help='forwarded to build_route_dataset.py --gate-override (motion gates only)')
    ap.add_argument('--surface-source', choices=['layout', 'terrain'], default='layout',
                    help="'terrain' uses each sample's own recorded terrain field instead of "
                         'layout geometry -- for exercising the oracle/model code path on '
                         'datasets built before any test track existed; never a substitute for '
                         'real strip geometry')
    ap.add_argument('--boundary-margin-m', type=float, default=1.0)
    ap.add_argument('--patch-m', type=float, default=None, help='passed to build_route_dataset.py (default there: 5.0)')
    ap.add_argument('--spacing-m', type=float, default=None, help='passed to build_route_dataset.py (default: template 1.0)')
    ap.add_argument('--imu-from-motion', action='store_true', help='passed to build_route_dataset.py')
    ap.add_argument('--label-window-min-s', type=float, default=None,
                    help='passed to build_route_dataset.py (DEVIATION from window = patch/speed; default: none)')
    ap.add_argument('--multi-view', action='store_true', help='passed to build_route_dataset.py')
    ap.add_argument('--imu-gaps-per-window', action='store_true', help='passed to build_route_dataset.py')
    ap.add_argument('--drone-projection', choices=['level', 'tilt'], default='level', help='passed to build_route_dataset.py')
    ap.add_argument('--drone-ground', choices=['plane', 'husky_track'], default='plane', help='passed to build_route_dataset.py')
    ap.add_argument('--steps', default='dataset,labels,oracle,models,bootstrap',
                    help='comma-separated subset of dataset,labels,oracle,models,bootstrap')
    ap.add_argument('--force', action='store_true',
                    help='rerun a step even if its output exists; the previous output is renamed '
                         'aside with a UTC timestamp, never deleted')
    ap.add_argument('--metric', default='Mz', choices=['Mz', 'Momega', 'Mp_sim'])
    ap.add_argument('--epochs', type=int, default=40)
    ap.add_argument('--seeds', type=int, nargs='+', default=[0])
    ap.add_argument('--models', nargs='+', choices=['resnet18', 'dinov2', 'dinov3'],
                    default=['resnet18', 'dinov2', 'dinov3'])
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--ridge', action='store_true', default=True)
    ap.add_argument('--no-ridge', dest='ridge', action='store_false')
    ap.add_argument('--resnet-weights', type=Path)
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--note', default='', help='free text stamped into pipeline_log.md, e.g. "DRY RUN"')
    add_overwrite_argument(ap)
    args = ap.parse_args()
    guard_outputs([REPO / 'results' / (args.results_name or args.name)], overwrite=args.overwrite)

    steps = [s.strip() for s in args.steps.split(',') if s.strip()]
    unknown = set(steps) - set(STEPS)
    if unknown:
        sys.exit(f'unknown step(s): {sorted(unknown)}; choose from {sorted(STEPS)}')

    dataset_dir = REPO / 'datasets' / args.name
    results_dir = REPO / 'results' / (args.results_name or args.name)
    results_dir.mkdir(parents=True, exist_ok=True)
    log_md = results_dir / 'pipeline_log.md'
    if not log_md.exists():
        header = f'# Pipeline log -- {args.name}\n\n'
        if args.note:
            header += f'**{args.note}**\n\n'
        header += f'argv: `{" ".join(sys.argv)}`\n\n'
        log_md.write_text(header)

    outputs = {}
    for step in steps:
        print(f'=== step: {step} ===')
        outputs[step] = STEPS[step](args, dataset_dir, results_dir, log_md)
    print(f'\ndone. dataset: {dataset_dir}\nresults: {results_dir}\nlog: {log_md}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
