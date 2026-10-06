// Detailed report: supervisor's trajectory-outcome model (D-016) — status and held-out test, 2026-10-06.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, ImageRun, LevelFormat, Footer, PageNumber, BorderStyle, TableOfContents,
} = require('docx');

const REPO = '/home/holetown/resource_aware_exploration';
const FIG = path.join(REPO, 'results/20261006_week09_figures');
const OUT = process.argv[2];

const ACCENT = '1F4E79', LIGHT = 'E8EEF5', PASS = 'E2F0D9', FAIL = 'F8DEDA', OPEN = 'F2F2F2', WARN = 'FFF2CC';
const W = 9360; // text width, US Letter with 1" margins

const p = (text, o = {}) => new Paragraph({ spacing: { after: 120 }, ...o, children: runs(text) });
function runs(text) {
  // **bold** spans
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s =>
    s.startsWith('**') ? new TextRun({ text: s.slice(2, -2), bold: true }) : new TextRun(s));
}
const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const h2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const bullet = (t, level = 0) => new Paragraph({ numbering: { reference: 'b', level }, spacing: { after: 60 }, children: runs(t) });
const num = t => new Paragraph({ numbering: { reference: 'n', level: 0 }, spacing: { after: 60 }, children: runs(t) });
const caption = t => new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 60, after: 240 },
  children: [new TextRun({ text: t, italics: true, size: 18, color: '555555' })] });
const small = t => new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: t, size: 18, color: '555555' })] });

function table(widths, rows, opts = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      children: r.map((c, j) => {
        const cell = typeof c === 'object' && c !== null && !Array.isArray(c) ? c : { t: c };
        const fill = i === 0 ? ACCENT : (cell.fill || (opts.zebra && i % 2 === 0 ? 'F7F9FC' : undefined));
        return new TableCell({
          width: { size: widths[j], type: WidthType.DXA },
          shading: fill ? { type: ShadingType.CLEAR, color: 'auto', fill } : undefined,
          margins: { top: 60, bottom: 60, left: 100, right: 100 },
          borders: { top: border, bottom: border, left: border, right: border },
          children: [new Paragraph({ children: String(cell.t).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s =>
            new TextRun({ text: s.startsWith('**') ? s.slice(2, -2) : s, bold: i === 0 || s.startsWith('**'),
                          color: i === 0 ? 'FFFFFF' : undefined, size: 19 })) })],
        });
      }),
    })),
  });
}
const S = (t, fill) => ({ t, fill });

function figure(file, wIn, caption_) {
  const buf = fs.readFileSync(path.join(FIG, file));
  const pw = buf.readUInt32BE(16), ph = buf.readUInt32BE(20);
  const w = wIn * 96, h = Math.round(w * ph / pw);
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120 },
    children: [new ImageRun({ type: 'png', data: buf, transformation: { width: w, height: h },
      altText: { title: file, description: caption_, name: file } })] }), caption(caption_)];
}

const children = [
  // ---------- title ----------
  new Paragraph({ spacing: { before: 1200, after: 200 }, children: [new TextRun({ text: 'Predicting what a trajectory will cost from the drone view', bold: true, size: 44, color: ACCENT })] }),
  new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'Status of the trajectory-outcome model (D-016) and the held-out-layout test', size: 28, color: '404040' })] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Detailed report, 6 October 2026', size: 22 })] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Simulation results: HERCULES / Cosys-AirSim (Unreal Engine 5.4), simulated Clearpath Husky. Simulation results are not real-robot results.', size: 20, italics: true, color: '555555' })] }),
  new Paragraph({ spacing: { after: 400 }, children: [new TextRun({ text: 'Repository: resource_aware_exploration, branch main, commits 824ac22 → bf37b91.', size: 20, color: '555555' })] }),
  new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: 'Contents', bold: true, size: 26, color: ACCENT })] }),
  ...['1. Summary', '2. The model that was requested', '3. Held-out test design (pre-registered)', '4. Results', '5. Demonstration: the robot drives the model\'s path', '6. Status against the 7-step plan', '7. Paper reproduction — context', '8. Problems found and how they were handled', '9. Next steps', '10. Files and reproducibility'].map(t => new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: t, size: 22 })] })),
  new Paragraph({ pageBreakBefore: true, children: [] }),

  // ---------- 1 summary ----------
  h1('1. Summary'),
  p('The requested model takes, **before driving**, the drone view of an area and a reference trajectory (path and speed) for a fixed robot with fixed sensors, and predicts what driving that trajectory will cost: time, energy, discovered area, traversability (vibration and speed loss) and risk (closest obstacle and tip-over). The design predicts per 2.5 m segment of the reference path and combines segments into trajectory totals.'),
  p('Steps 1–5 of the plan are complete in simulation. A test of the predictions on **10 new drives on a track layout never used in training** was pre-registered (design, split and pass rules committed before the first test drive existed) and scored today. Status per requested output:'),
  table([2300, 2600, 4460], [
    ['Requested output', 'Result on held-out drives', 'Detail'],
    ['Vibration (IMU, Mz)', S('**PASS**', PASS), 'Image model error 0.148 vs 0.273 constant and 0.272 speed-only; pass is fragile (one drive removed: CI reaches +0.005)'],
    ['Angular vibration (Mω)', S('**PASS**', PASS), 'Error 0.029 vs 0.066 / 0.062 rad/s'],
    ['Risk: tip-over (max tilt)', S('**PASS**', PASS), 'Error 4.3° vs 6.7° constant and 5.5° speed-only'],
    ['Time T', S('Not shown', WARN), 'Beats nominal time (4.5 vs 7.6 s); vs speed-only model the CI touches 0'],
    ['Speed loss ΔV', S('Not shown', WARN), 'CI touches 0 against both baselines'],
    ['Risk: closest obstacle d_min', S('9/10 within 0.75 m', PASS), 'Meets its tolerance; the geometric gate needs area too'],
    ['Discovered area A', S('**FAIL** (2/10)', FAIL), 'Under-predicted by 15–24 % on completed drives; cause open'],
    ['Energy E', S('Not tested', OPEN), 'Simulated energy signal failed physics validation; planned on real battery data'],
  ]),
  p(''),
  p('Not yet done: the **planner** that uses all outputs together (Step 6), everything on the **real Jackal** (Step 7, needs field session 3), **real energy**, the cause of the **area** error, and tip-over relative to the robot\'s real tip angle (robot geometry unknown).'),
  p('A separate demonstration on the same held-out track: the robot drove straight through the rough strips and then along the path planned on the drone cost map. Measured vibration fell from 18.40 to 0.97 Mz·m (**−94.7 %**) for an 18 % longer path; both drives reached the goal.'),

  // ---------- 2 the model ----------
  h1('2. The model that was requested'),
  table([4400, 4960], [
    ['Inputs (before driving)', 'Outputs (per trajectory)'],
    ['UAV aerial view: nadir RGB image at 20 m + depth survey (height / obstacle map)', 'Time T (s)'],
    ['Reference trajectory: path x(t) and speed ẋ(t)', 'Energy E (J, from the battery)'],
    ['Robot (fixed): simulated Husky, skid-steer', 'Discovered area A (m², LiDAR)'],
    ['Sensors (fixed): IMU, 16-channel LiDAR, front camera', 'Traversability: vibration Mz, Mω; speed loss ΔV = v_ref − v_real'],
    ['', 'Risk: closest obstacle d_min (LiDAR); max tilt (tip-over)'],
  ]),
  p(''),
  p('**Per-segment design.** One drive is one whole-trajectory sample, so learning whole trajectories would need thousands of drives. Instead the reference path is cut into 2.5 m segments (the validated patch scale). Each segment is predicted from the drone cost map under it plus the reference speed and curvature; trajectory outputs are sums (time), length-weighted means (vibration, speed loss), maxima (tilt) or geometric unions/minima (area, d_min). Segments combine into any new path, so a planner can use them.'),
  h2('2.1 Predictors'),
  bullet('**Learned heads** (ridge regression, one per output): segment Mz, Mω, speed ratio r = v_real / v_ref_reach, and max tilt. Features: drone cost-map Mz (mean and max over a 1.0 m corridor), v_ref_reach = min(v_ref, 0.85 m/s governor), reference curvature, fixed-throttle flag, first/last-segment flags. Regularisation chosen by 5-fold cross-validation grouped by drive, inside training only.'),
  bullet('**Cost map**: the DINOv2 patch model trained only on the Region A training-track runs (checkpoint fixed in the pre-registration), applied to each layout\'s own 20 m drone survey frames.'),
  bullet('**Geometric predictors** (no learning): discovered area by ray-casting the 16-channel LiDAR model on the drone height map along the reference path; d_min from the drone obstacle map.'),
  bullet('**Baselines**: constant (training mean), speed-only ridge head (same features without the image terms), nominal time = length / v_ref_reach.'),
  bullet('**Time** = Σ segment length / (r̂ · v_ref_reach). Speed loss = v_ref_reach · (1 − r̂).'),

  // ---------- 3 test design ----------
  h1('3. Held-out test design (pre-registered)'),
  p('The design was committed in results/20261006_trajectory_test/PREREGISTRATION.md at 18:51:33 UTC (commit 824ac22), 15 s before the first test capture started. Changes after that point are dated amendments.'),
  table([2200, 7160], [
    ['Item', 'Fixed before the test'],
    ['Test (primary)', '10 new drives on the held-out layout (seed 1): straight lanes at 0.9 / 0.7 / 0.5 m/s and fixed throttle, S-curves, obstacle passes at 1.5 and 2.5 m. No held-out-layout window in training.'],
    ['Test (secondary)', '8 earlier planner drives on the same layout (already inspected; reported separately, not used for the verdict).'],
    ['Training', '65 drives / 748 windows: 13 new drives on the training layout (seed 0), 7 slope drives, and existing Track D and bare-ground drives. Image heads train on the 367 windows with a survey cost map.'],
    ['Pass rule, learned outputs', 'Image head minus EACH baseline, drive-level mean absolute error: 95 % cluster-bootstrap CI (by drive, 5000 resamples) entirely below 0.'],
    ['Pass rule, geometry', '|area error| ≤ 10 % AND |d_min error| ≤ 0.75 m, each on ≥ 80 % of test drives. Tolerances from the earlier training-layout diagnostic, not from test data.'],
    ['Kept in the test', 'Stuck, slow and turning windows (flagged); a stuck drive\'s time counts to its last pose.'],
    ['Invalidating checks', 'Wrong layout, missing LiDAR, any training/test leak. All three checked and passed (both layouts rebuilt and confirmed identical to their records; LiDAR on all 30 drives; 18 held-out-layout drives excluded from training).'],
  ]),
  p(''),
  p('**Data captured today** (18:51–19:39 UTC): 30 drives with LiDAR at 10 Hz — 7 slopes, 13 training layout, 10 held-out layout. All 30 labelled (labels_new/). 7 of 30 drives got stuck at least once (no progress for 5 s at full throttle), including 3 of the 10 test drives, all at 0.5–0.7 m/s on the rough strips.'),

  // ---------- 4 results ----------
  h1('4. Results'),
  h2('4.1 Learned outputs'),
  table([1900, 1150, 2650, 2560, 1100], [
    ['Output', 'Image MAE', 'vs constant / nominal (diff, CI)', 'vs speed-only (diff, CI)', 'Verdict'],
    ['Mean vibration Mz', '0.148', '0.273 (−0.125; −0.223…−0.003)', '0.272 (−0.124; −0.220…−0.010)', S('PASS', PASS)],
    ['Angular vibration Mω', '0.029', '0.066 (−0.037; −0.061…−0.008)', '0.062 (−0.033; −0.056…−0.009)', S('PASS', PASS)],
    ['Max tilt (deg)', '4.27', '6.69 (−2.42; −3.48…−0.80)', '5.48 (−1.21; −1.98…−0.38)', S('PASS', PASS)],
    ['Time T (s)', '4.54', '7.62 (−3.08; −6.47…−0.16)', '5.69 (−1.16; −2.32…+0.02)', S('not shown', WARN)],
    ['Speed loss ΔV (m/s)', '0.058', '0.092 (−0.034; −0.076…+0.004)', '0.075 (−0.016; −0.033…+0.002)', S('not shown', WARN)],
  ]),
  p(''),
  ...figure('fig2_trajectory_test_scores.png', 6.2, 'Figure 1. Image model minus baseline error per output (10 held-out drives). Dot = mean difference; bar = 95 % bootstrap CI by drive. Blue = CI entirely below 0.'),
  ...figure('fig3_vibration_per_drive.png', 6.5, 'Figure 2. Mean vibration per held-out drive: predicted before driving (image model, speed-only model, constant) vs measured.'),
  h2('4.2 How to read these results'),
  bullet('**With 10 test drives the test is weak.** "Not shown" means the data cannot show a gain, not that there is none.'),
  bullet('**The vibration gain is mostly between routes.** The two obstacle-pass routes stay off the rough strips; the image model predicts them low (0.08 and 0.11 vs measured 0.02 and 0.01) while the image-free models predict about 0.34. On the strip routes the image model is weaker (to_H_lane_02: measured 0.89, predicted 0.53).'),
  bullet('**Sensitivity.** Without to_H_lane_01 (the drive affected by amendment A1) angular vibration and tilt still pass; vibration Mz vs constant becomes −0.132, CI −0.237…+0.005 (not shown). The Mz pass is fragile.'),
  bullet('**The constant tilt baseline is weak by construction** (mean per-window tilt, 3.6°, compared with a per-drive maximum). The speed-only model is the fair comparison, and the image model also beats it.'),
  bullet('**Stuck drives dominate the time errors.** to_H_lane_03 stalled at 13 of 31 m: measured 28 s to the stall, predicted 49 s. Low-speed sticking on rock is itself an outcome that the model does not yet predict.'),
  bullet('**Secondary test** (8 earlier planner drives): the image model beats both baselines on all five learned outputs. These drives had no LiDAR, so geometry is not testable there.'),
  h2('4.3 Geometric outputs'),
  ...figure('fig4_geometry.png', 6.5, 'Figure 3. Geometric predictions from the drone survey (before driving) vs LiDAR. Shaded band = pre-registered tolerance.'),
  p('Closest obstacle d_min is within 0.75 m on 9/10 drives (all predictions slightly low, i.e. conservative). Discovered area is within 10 % on only 2/10: under-predicted by 15–24 % on every completed drive. The geometric gate therefore **fails**.'),
  p('Diagnosis so far (does not change the verdict): (1) the predictor assumed one scan every 0.35 m, its validated default, while these drives scanned every ≈ 0.09 m; at the measured spacing the errors shrink by only 4–6 points. (2) The earlier diagnostic that set the ±10 % tolerance computed measured area from every second scan, so the tolerance was calibrated on a slightly different measurement. (3) The obstacle routes on the east side are worst (−18 to −24 %). Next: recompute measured area with the diagnostic\'s definition and check survey coverage around the east routes.'),

  // ---------- 5 demo ----------
  h1('5. Demonstration: the robot drives the model\'s path'),
  p('On the held-out track (never used in training), the ResNet18 drone cost map was planned with Dijkstra (obstacles inflated by 2.5 m, fence blocked). The simulated Husky followed each path with pure pursuit (look-ahead 3 m).'),
  table([3400, 1500, 2460, 2000], [
    ['Drive', 'Length', 'Measured vibration (Mz·m)', 'Mean Mz'],
    ['Straight (through rock and gravel)', '33.2 m', '18.40', '0.681'],
    ['Model-planned (smooth ground only)', '39.2 m', '0.97 (−94.7 %)', '0.029'],
  ]),
  p(''),
  ...figure('fig1_model_demo.png', 6.5, 'Figure 4. Left: drone cost map (predicted vibration) and the two driven tracks. Right: measured vibration along each drive.'),
  p('This matches 8 planner drives earlier the same day (−95.4 %). The cost map under-predicts coarse rock (1.00 vs measured 1.53) and over-predicts the off-track ground (0.42 vs 0.03), but the ordering of surfaces is right, which is what the planner needs.'),

  // ---------- 6 plan status ----------
  h1('6. Status against the 7-step plan'),
  table([2900, 1500, 4960], [
    ['Step', 'Status', 'Evidence / what is missing'],
    ['1. Outcome labels from existing data', S('Done', PASS), 'results/20261001_outcome_labels_existing/'],
    ['2. Log missing signals (LiDAR, controls)', S('Done', PASS), 'results/20261001_step2_brake_logging/'],
    ['3. Simulator outcome captures', S('Done', PASS), '30 drives, 6 Oct (manifest in results/20261006_trajectory_captures_prep/runs/)'],
    ['4. Predictors (learned + geometric)', S('Done', PASS), 'scripts/trajectory_test.py, scripts/geometric_predictors.py'],
    ['5. Trajectory-level held-out test', S('Done', PASS), 'Section 4; results/20261006_trajectory_test/RESULTS.md'],
    ['6. Planner using all outputs', S('Not done', FAIL), 'Only the vibration-only planner has been driven. Multi-objective prototype exists (hard constraints, vibration/time, clearance/area/tilt terms) but has not been driven or tested. Weights are the user\'s choice.'],
    ['7. Real Jackal', S('Not done', FAIL), 'Needs field session 3: three speeds per lane, idle minute (energy baseline), slope pass, obstacle pass, ground speed from drone video. A human drives.'],
  ]),
  p(''),
  h2('6.1 Energy'),
  p('The simulator has no battery current. A wheel-energy signal was built from per-substep shaft and traction counters and tested against pre-registered physics checks (T0–T7) on 53 captures. It **failed**: for example, the slope test gave a mass ratio of 0.19 where physics requires 1.0, and the acceleration and frame-rate tests also failed. Terrain ordering held. No simulated energy is reported as energy (results/20261006_sprint/ENERGY_VERDICT.md). As the plan states, energy comes from verified battery voltage and current only, which means real Jackal data.'),

  // ---------- 7 paper ----------
  h1('7. Paper reproduction (Fortin et al., arXiv 2409.18253) — context'),
  table([3000, 1700, 4660], [
    ['Paper element', 'Status', 'Note'],
    ['Mz / Mω prediction from drone patches', S('Reproduced (sim)', PASS), 'ResNet18, DINOv2, DINOv3; tested on unseen track locations'],
    ['Drone vs front camera (Table I)', S('Reproduced (sim)', PASS), 'Strict new-location test: drone 0.403/0.417/0.407 vs front 0.549/0.543/0.528'],
    ['Cost map + planned path', S('Reproduced (sim)', PASS), '≈ −95 % vibration with 3 backbones'],
    ['Blur hurts (Fig. 4)', S('Not testable in sim', WARN), 'Earlier "blur helps" was a split leak; leak-free effect −0.010/+0.003/+0.017. The sim model learns surface identity only; no fine texture carries the label.'],
    ['Power Mp', S('Failed (sim)', FAIL), 'See 6.1'],
    ['Any result on real drone images', S('Not done', FAIL), 'No paired drone flight yet; real Jackal Mz/Mω labels exist (asphalt, grass)'],
  ]),
  p(''),
  p('One methodological finding affects all patch-level numbers: the paper\'s 5-fold split by patch puts the neighbouring patch from the same drive (80 % overlapping ground, near-identical label) into training. A no-image baseline that copies that neighbour\'s label beats the image model under this split. Only location- or drive-grouped splits are used as evidence in this report.'),

  // ---------- 8 problems ----------
  h1('8. Problems found and how they were handled'),
  table([2600, 3200, 3560], [
    ['Problem', 'Cause', 'Handling'],
    ['Scoring script would have matched no training drive', 'Label files name drives "to_H_lane_01"; reference file used capture-folder names', 'Fixed (drive_key) before any result was computed'],
    ['Image prediction undefined on one test drive', 'Last 1 m of one lane outside the drone survey', 'Amendment A1, written before any image-model error was seen: that segment uses the image-free head; sensitivity reported'],
    ['Area 15–24 % low', 'Partly scan spacing; tolerance set on a different area measurement', 'Open; verdict unchanged (FAIL)'],
    ['3 of 10 test drives stuck', 'Simulated Husky (500 kg, rear-wheel drive) stalls on rock at 0.5–0.7 m/s', 'Kept and flagged, as pre-registered'],
    ['Speed overshoot at low reference speed', 'Controller holds speed poorly below 0.6 m/s (ratio up to 1.76)', 'Recorded; affects time and speed-loss labels'],
    ['Demo video only 0.8 s', 'Window capture failed (X BadMatch) when the window changed', 'Recorder now captures the screen area and checks it is alive; demo to be re-recorded'],
    ['Pre-registration time written as ≈19:10', 'Typed estimate', 'Commit time 18:51:33 is authoritative; correction logged'],
  ]),

  // ---------- 9 next ----------
  h1('9. Next steps'),
  num('**Step 6 — multi-objective planner in simulation**: cost = weighted time, vibration, −area, with penalties for d_min below a margin and tilt; drive shortest vs vibration-only vs multi-objective in the same session. Needs a decision on the weights (or show the trade-off curve).'),
  num('**Area predictor**: recompute measured area with the diagnostic\'s definition, check survey coverage, then re-test on fresh held-out drives (the current verdict stays).'),
  num('**More held-out drives and a second held-out layout** to tighten the time and speed-loss intervals, and a predictor for stalling.'),
  num('**Field session 3 (real Jackal)**: drone flight over interleaved gravel and grass sites with cones every 5 m and UTC sync; three speeds; idle minute; slope and obstacle passes; robot geometry (centre-of-mass height, track width) for the tip angle. This unlocks real energy, real Table I and Step 7.'),
  num('**Energy in simulation** only after the root cause of the failed physics checks is fixed and a fresh pre-registered validation passes.'),

  // ---------- 10 reproducibility ----------
  h1('10. Files and reproducibility'),
  table([3600, 5760], [
    ['What', 'Where'],
    ['Pre-registration + amendment', 'results/20261006_trajectory_test/PREREGISTRATION.md'],
    ['Step log', 'results/20261006_trajectory_test/WORKLOG.md'],
    ['Results', 'results/20261006_trajectory_test/RESULTS.md; score_primary/, score_secondary/, score_primary_excl_lane01/'],
    ['Labels (30 new drives)', 'results/20261006_trajectory_test/labels_new/'],
    ['Captures', 'results/20261006_trajectory_captures_prep/runs/20261006_185148_capture_set/manifest.jsonl'],
    ['Scoring code', 'scripts/trajectory_test.py (refs, run); scripts/trajectory_outcomes.py; scripts/geometric_predictors.py'],
    ['Demo', 'results/20261006_model_demo/ (RESULTS.md, analysis/, run_demo.sh, rviz_view.py)'],
    ['Figures', 'results/20261006_week09_figures/ (make_figures.py)'],
    ['Commits', '824ac22 pre-registration; 4998238 scoring script; 2f858f9 scored test + demo; bf37b91 figures'],
  ]),
];

const doc = new Document({
  creator: 'mrknowZ', title: 'Trajectory-outcome model: status and held-out test (2026-10-06)',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 32, bold: true, color: ACCENT, font: 'Calibri' }, paragraph: { spacing: { before: 360, after: 160 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 26, bold: true, color: '2E5C8A', font: 'Calibri' }, paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: 'n', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: 'Trajectory-outcome model — 6 Oct 2026 — simulation results — page ', size: 16, color: '777777' }),
                 new TextRun({ children: [PageNumber.CURRENT], size: 16, color: '777777' })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log('wrote', OUT); });
