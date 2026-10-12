"""One-time, explicit source edit map, retained for review. No scientific command executed."""
import ast
from pathlib import Path
imports='''
if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
'''
def add_import(s):
 t=ast.parse(s);n=t.body[0];i=n.end_lineno if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) else 0
 while i<len(s.splitlines()) and s.splitlines()[i].startswith('from __future__'):i+=1
 lines=s.splitlines(True);lines.insert(i,imports);return ''.join(lines)
# Each expression lists owned outputs; compositional jobs may share their parent.
args={
'build_drone_patch_dataset':"[a.out / 'dataset.json']",
'build_front_session_dataset':'[a.out]', 'build_fused_view_dataset':'[a.out]',
'build_lidar_patch_features':'[a.out]', 'build_outdoor_patch_labels':'[a.out]',
'build_prior_map_dataset':'[a.out]', 'build_steady_dataset':'[a.out]',
'build_trajectory_labels':"[a.out / f'{a.session}_meta.json', a.out / f'{a.session}_patch_1p5m.csv', a.out / f'{a.session}_segment_2p5m.csv']",
'cut_front_camera_patches':"[a.out / 'front_views.json', a.out / 'patches_front']",
'cut_drone_patches':"[a.out / a.views_name, a.out / 'patches']",
'cut_mosaic_patches':'[a.out]', 'decode_velodyne_scans':"[a.out / 'lidar_index.csv', a.out / 'lidar_npz']",
'drone_sfm':'[a.out]', 'drone_dem':'[a.out]', 'drone_flow_geometry':'[a.out]',
'extract_depth_frames':"[a.out / 'depth_index.csv', a.out / 'depth_png16']",
'extract_outdoor_session':'[a.out]', 'estimate_camera_mount':'[a.out]',
'lidar_patch_features':'[a.out]', 'make_block_folds':'[a.out]',
'screen_people_in_views':'[a.out]', 'verify_label_windows':'[a.out]',
'check_front_camera_calibration':'[a.out]', 'compare_real_sim_labels':'[a.out]', 'compare_sessions':'[a.out]',
'real_costmap_routes':'[a.out]', 'route_sheet':'[a.out]',
'build_odom_mosaic':"[a.out + '.npz', a.out + '.jpg']",
'verify_robot_track':"[a.out + '.csv', a.out + '.json']",
'track_robot_in_drone_video':"[a.out + '.npz', a.out + '.csv']",
'drone_patch_report':"[a.eval_dir / 'gate_report.json', a.eval_dir / 'GATE_REPORT.md']",
'annotate_frames':"[OUT / f'{a.kind}_{a.which}']",
'route_level_prior_map':"[O / f'ROUTE_LEVEL_{a.model}.md', O / f'route_level_{a.model}.json']",
'register_sessions_lidar':"[OUT / 'registration.json', OUT / f'registered_patches_{a.source}.csv', OUT / 'overlays']",
'audit_camera_imu_lag':"[OUT / 'camera_imu_lag.png', OUT / 'camera_imu_lag.json', OUT / 'camera_imu_lag.md']",
'analyze_outdoor_session':"[Path(a.clean) / 'analysis']",
}
records=[]
for name,expr in args.items():
 p=Path('scripts/field')/(name+'.py');s=p.read_text();assert 'a = ap.parse_args()' in s,name
 s=add_import(s).replace('a = ap.parse_args()', f'add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs({expr}, overwrite=a.overwrite)',1)
 if name=='analyze_outdoor_session' and 'from pathlib import Path' not in s:s=s.replace(imports, imports+'from pathlib import Path\n')
 if name=='build_lidar_patch_features':s=s.replace('if a.out.exists():','if a.out.exists() and not a.overwrite:')
 if name=='build_front_session_dataset':s=s.replace("'--max-views', '6'], check=True)","'--max-views', '6'] + (['--overwrite'] if a.overwrite else []), check=True)")
 ast.parse(s);p.write_text(s);records.append([str(p),expr,'argparse --overwrite'])
fixed={
'audit_stream_timing':"[OUT / 'stream_timing.json', OUT / 'stream_timing.md']",
'audit_sites_driving':"[OUT / 'sites_driving.json', OUT / 'sites_driving.md', OUT / 'sites_map.png']",
'camera_mount_from_depth':"[OUT, ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json']",
'check_registration_bev':"[OUT / 'bev_check.json', OUT / 'bev_check_examples.jpg']",
'compare_front_drone_pixels':'[OUT, IMG]', 'strip_align_front_drone':"[OUT / 'strips.csv', OUT / 'strips.md', OUT / 'strips.json', IMG]",
'repeatability_drivers':'[OUT]', 'slope_check':'[OUT]', 'planner_eval_cross_day':'[OUT]',
's3_route_level_and_slope':'[OUT]',
'eval_prior_map':"[O / 'RESULTS.md', O / 'results.json']",
'eval_clean_retrain':"[O / 'RESULTS.md', O / 'results.json']",
'lidar_baseline_eval':"[O / 'RESULTS.md', O / 'lidar_baseline.json']",
's3_table1_report':"[O / 'table1.json', O / 'TABLE1.md', O / 'fig_table1.png', O / 'fig3_fig4.png']",
's3_fusion_sensitivity_report':"[O / 'FUSION_SENSITIVITY.md', O / 'fusion_sensitivity.json']",
'energy_audit':"[sys.argv[1]]", 's3_result_figures':"[sys.argv[1]]",
'align_drone_robot_clock':"[sys.argv[4]]", 'extract_dji_telemetry':"[sys.argv[2]]",
'make_verification_exclusions':"[Path(sys.argv[1]) / 'exclude_patches_v3.json', Path(sys.argv[1]) / 'surface_override_v3.json']",
}
for name,expr in fixed.items():
 p=Path('scripts/field')/(name+'.py');s=p.read_text();s=add_import(s)
 # No argparse on these main functions except compare pixel: consume flag before parser.
 if 'sys.argv' in expr and 'import sys' not in s:s=s.replace(imports,imports+'import sys\n')
 s=s.replace('def main():',f'def main():\n    overwrite = consume_overwrite_flag()\n    guard_outputs({expr}, overwrite=overwrite)',1)
 ast.parse(s);p.write_text(s);records.append([str(p),expr,'explicit positional --overwrite'])
# Top-level offline extractors: protect owned destinations before any bag processing.
for name,anchor,expr in [
 ('extract_color_frames',"bag, out = sys.argv[1], Path(sys.argv[2])", "[out / 'color_jpg', out / 'd435_color_frames.csv.gz']"),
 ('extract_points_npz',"bag, out = sys.argv[1], Path(sys.argv[2]); rate =", "[out / 'lidar_npz', out / 'lidar_index.csv']"),
 ('extract_session_light',"bag, out = sys.argv[1], sys.argv[2]; N =", '[out]')]:
 p=Path('scripts/field')/(name+'.py');s=add_import(p.read_text());lines=s.splitlines(True)
 idx=next(i for i,l in enumerate(lines) if l.startswith(anchor));lines.insert(idx,'overwrite = consume_overwrite_flag()\n');lines.insert(idx+2,f'guard_outputs({expr}, overwrite=overwrite)\n')
 s=''.join(lines);ast.parse(s);p.write_text(s);records.append([str(p),expr,'explicit positional --overwrite'])
import json
Path('results/20261012_software_safety_hardening/guarded_writers.json').write_text(json.dumps(records,indent=2))
