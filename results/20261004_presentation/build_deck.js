// Weekly progress deck (2026-09-29 .. 10-04). Numbers come from deck_data.json (extracted from result files) and the
// chart images in results/20261004_charts/. Run from the repo root: node results/20261004_presentation/build_deck.js
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const path = require('path');
const SKILL = '/home/holetown/.claude/skills/synced/0ca1a1eb-7c5f-46f5-8cfd-b293591b05c2_970e5dfe-ccd1-4d96-bac1-9cfefa439e75/pptx';
const { applyTheme } = require(path.join(SKILL, 'scripts/apply_theme.js'));
const D = JSON.parse(fs.readFileSync('results/20261004_presentation/deck_data.json'));
const CH = 'results/20261004_charts';
const OUT = 'results/20261004_presentation/Weekly_Progress_2026-09-29_to_10-04.pptx';

const THEME = {
  name: 'Terrain Field', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '1F3B2D', lt2: 'EEF3EF', accent1: '2E7D5B', accent2: '1F618D',
            accent3: 'CA6F1E', accent4: '7F8C8D', accent5: 'B03A2E', accent6: 'D4AC0D', hlink: '1F618D', folHlink: '6C3483' },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'UAV-assisted terrain awareness - weekly progress';
const C = pres.SchemeColor;
const FOOT = 'UAV-assisted terrain awareness · week 29 Sep – 4 Oct 2026';

pres.defineSlideMaster({
  title: 'TITLE', background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 40, bold: true, color: C.background1, valign: 'bottom' }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 4.0, w: 11.7, h: 1.4, fontSize: 18, color: C.background2, valign: 'top' }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'SECTION', background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 38, bold: true, color: C.background1 }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 3.9, w: 11.7, h: 1.0, fontSize: 18, color: C.background2 }, text: '' } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.background2 },
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: HEX.lt1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.text2, valign: 'middle' }, text: '' } },
    { text: { text: FOOT, options: { x: 0.6, y: 6.95, w: 9, h: 0.35, fontSize: 10, color: C.accent4 } } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.accent4 },
});

const sec = (title, sub) => {
  pres.addSection({ title });
  const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: title });
  s.addText(title, { placeholder: 'title' });
  if (sub) s.addText(sub, { placeholder: 'body' });
  return s;
};
let curSec = 'Overview';
const content = (title) => { const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: curSec }); s.addText(title, { placeholder: 'title' }); return s; };
const caption = (s, text, y = 6.5) => s.addText(text, { x: 0.6, y, w: 12.1, h: 0.4, fontSize: 10, italic: true, color: C.accent4, isTextBox: true, margin: 0 });
const img = (s, file, x, y, w, h, name) => s.addImage({ path: path.join(CH, file), x, y, w, h, sizing: { type: 'contain', w, h }, objectName: name });
const bullets = (s, items, x, y, w, h, size = 15) => s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
  { x, y, w, h, fontSize: size, color: C.text1, paraSpaceAfter: 8, valign: 'top', isTextBox: true });
const card = (s, x, y, w, h, name, fill = C.background2) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill }, objectName: name });

// 1 Title
pres.addSection({ title: 'Overview' });
let s = pres.addSlide({ masterName: 'TITLE', sectionTitle: 'Overview' });
s.addText('UAV-assisted terrain awareness: weekly progress', { placeholder: 'title' });
s.addText('Reproducing Fortin et al. (ICRA 2025) in simulation and on the real Clearpath Jackal\n29 September – 4 October 2026', { placeholder: 'body' });

// 2 Three numbers
s = content('This week in three numbers');
const stats = [
  ['−87 to −99.7 %', 'less vibration on paths planned from drone cost maps', 'simulation · 4 sites', C.accent1],
  ['+19 to +27 %', 'drone more accurate than the front camera, once its camera is stabilised', 'simulation · all 12 comparisons', C.accent2],
  ['2.2×', 'more vibration on grass than on asphalt (+60 % motor energy)', 'real Jackal · first result, 1 site each', C.accent3],
];
stats.forEach(([big, what, where, col], i) => {
  const x = 0.6 + i * 4.15;
  card(s, x, 1.6, 3.85, 4.4, `stat card ${i + 1}`);
  s.addText(big, { x: x + 0.3, y: 1.9, w: 3.3, h: 1.3, fontSize: 40, bold: true, color: col, fontFace: THEME.headFontFace, isTextBox: true, margin: 0 });
  s.addText(what, { x: x + 0.3, y: 3.3, w: 3.3, h: 1.6, fontSize: 17, color: C.text1, valign: 'top', isTextBox: true, margin: 0 });
  s.addText(where, { x: x + 0.3, y: 5.2, w: 3.3, h: 0.5, fontSize: 13, italic: true, color: C.accent4, isTextBox: true, margin: 0 });
});
caption(s, 'Simulation = HERCULES / Unreal Engine 5.4 with a simulated Husky; real = Clearpath Jackal j100_0751.');

// 3 Method
s = content('The robot labels the ground it drives on');
const steps = [['Drone photo', 'nadir image of the area ahead'], ['1.5 m patches', 'cut along the driven path'],
  ['Robot labels', 'vibration Mz, bumpiness Mω, energy Mp'], ['Model', 'ResNet18 (paper) vs DINOv2 / DINOv3'], ['Cost map → path', 'planner avoids costly ground']];
steps.forEach(([h, t], i) => {
  const x = 0.6 + i * 2.5;
  card(s, x, 2.2, 2.15, 2.4, `step ${i + 1}`, i % 2 ? C.background2 : 'E3EDE6');
  s.addShape(pres.shapes.OVAL, { x: x + 0.78, y: 1.75, w: 0.6, h: 0.6, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: `step ${i + 1} number` });
  s.addText(String(i + 1), { x: x + 0.78, y: 1.75, w: 0.6, h: 0.6, fontSize: 16, bold: true, color: C.background1, align: 'center', valign: 'middle', isTextBox: true, margin: 0 });
  s.addText(h, { x: x + 0.15, y: 2.55, w: 1.85, h: 0.6, fontSize: 17, bold: true, color: C.text2, align: 'center', isTextBox: true, margin: 0 });
  s.addText(t, { x: x + 0.15, y: 3.2, w: 1.85, h: 1.2, fontSize: 14, color: C.text1, align: 'center', valign: 'top', isTextBox: true, margin: 0 });
  if (i < 4) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.18, y: 3.2, w: 0.3, h: 0.35, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: `arrow ${i + 1}` });
});
bullets(s, ['No human labels: the robot’s own IMU, wheel and battery sensors give each patch its cost.',
  'The paper’s question: is the drone’s top-down view better than the robot’s own front camera?'], 0.6, 5.0, 12.1, 1.3, 16);

// ---- Simulation
curSec = 'Simulation';
sec('Simulation', 'HERCULES simulator · Unreal Engine 5.4 · simulated Husky + drone · spawned rock / gravel / smooth ground');

s = content('Drone-map paths cut vibration by 87–99.7 %');
s.addChart(pres.charts.BAR, [
  { name: 'Straight path', labels: D.costmap.map(c => c.loc), values: D.costmap.map(c => c.straight) },
  { name: 'Planned on drone cost map', labels: D.costmap.map(c => c.loc), values: D.costmap.map(c => c.planned) },
], { x: 0.6, y: 1.4, w: 8.2, h: 5.0, barDir: 'col', barGrouping: 'clustered', chartColors: ['B03A2E', '2E7D5B'],
  showLegend: true, legendPos: 'b', legendFontSize: 12, legendFontFace: '+mn-lt', showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 11, dataLabelFormatCode: '0.0#',
  dataLabelFontFace: '+mn-lt', dataLabelColor: '1A1A1A', catAxisLabelFontSize: 12, catAxisLabelFontFace: '+mn-lt', catAxisLabelColor: '1A1A1A',
  valAxisLabelFontSize: 11, valAxisLabelFontFace: '+mn-lt', valAxisLabelColor: '7F8C8D', valGridLine: { color: 'DDDDDD', size: 0.5 }, catGridLine: { style: 'none' },
  showValAxisTitle: true, valAxisTitle: 'measured vibration (Mz × m)', valAxisTitleFontSize: 11, valAxisTitleFontFace: '+mn-lt', valAxisTitleColor: '7F8C8D',
  objectName: 'cost-map drive chart' });
card(s, 9.2, 1.6, 3.5, 4.6, 'commentary card');
bullets(s, ['Paper Fig. 5: reproduced at 4 different places.', 'Paths are only 3–44 % longer.', 'Field E was never seen in training.',
  'Each bar = mean of 3 drives.'], 9.4, 1.8, 3.1, 4.2, 15);
caption(s, 'Sources: results/20260930_costmap_drive_test, 20261002_second_location, 20261002_third_location, 20261002_paper_completion/e4_fig5.');

s = content('With a stabilised camera, the drone wins');
img(s, 'sim/S2_table1_drone_vs_front.png', 0.5, 1.3, 9.3, 5.1, 'Table I forest plot');
card(s, 10.0, 1.6, 2.8, 4.6, 'commentary card');
bullets(s, ['Body-fixed drone camera: front camera wins or ties.', 'Tilt-corrected: the gap shrinks.',
  'Stabilised camera: drone better in all 12 tests (+19 to +27 %) — the paper’s Table I.'], 10.15, 1.8, 2.55, 4.3, 14);
caption(s, 'Blue = drone reliably better, orange = front reliably better, grey = no reliable difference (95 % CI). Source: results/20261003_gimbal_experiment.');

s = content('Cause: the drone camera had no gimbal');
img(s, 'sim/S3_gimbal_registration_error.png', 0.5, 1.4, 7.4, 4.9, 'registration chart');
card(s, 8.3, 1.6, 4.4, 4.6, 'commentary card');
bullets(s, ['When the drone tilts, a body-fixed camera puts patches 2–3 m from where the robot drove.',
  'Software gimbal keeps the camera within 0.008° of straight down.', 'Placement error (p95): 2.2–2.6 m → 0.4–0.55 m.',
  '3 of 3 predictions written before training held.'], 8.5, 1.8, 4.0, 4.3, 15);
caption(s, 'Independent check: the robot’s yellow bumper detected in each drone frame. Source: results/20261003_gimbal_experiment/registration.');

s = content('Scorecard against the paper');
const rows = [
  ['Paper experiment', 'Our result (simulation)', 'Verdict'],
  ['Fig. 5 — maps → paths avoiding rough ground', '87–99.7 % less vibration at 4 sites', 'Reproduced'],
  ['Table I — drone better than front camera', 'True once the drone camera is stabilised (+19 to +27 %)', 'Reproduced (after fix)'],
  ['Fig. 3 — front camera good only nearby', 'DINO front reliably worse beyond ~5–6 m', 'Reproduced for DINO'],
  ['Fig. 4 — blur hurts the drone model', 'Blur helps (≈ −0.03 error)', 'Opposite — open'],
  ['Power Mp from images', 'Stand-in follows the speed controller; images do not predict it', 'Not yet — plugin added'],
];
const vcol = { 'Reproduced': 'D5ECDC', 'Reproduced (after fix)': 'D5ECDC', 'Reproduced for DINO': 'FCF3CF', 'Opposite — open': 'F5D5D1', 'Not yet — plugin added': 'F5D5D1' };
s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 2, fontSize: 15, color: i === 0 ? 'FFFFFF' : '1A1A1A',
  fill: { color: i === 0 ? '1F3B2D' : (j === 2 ? vcol[c] : (i % 2 ? 'FFFFFF' : 'F4F7F5')) }, valign: 'middle' } }))),
  { x: 0.6, y: 1.5, w: 12.1, colW: [4.4, 5.0, 2.7], rowH: 0.72, border: { type: 'solid', color: 'DDDDDD', pt: 0.75 }, objectName: 'scorecard table' });
caption(s, 'Details: results/20261002_paper_completion/FINAL_REPORT.md and results/20261003_gimbal_experiment.');

s = content('Two open questions in simulation');
img(s, 'sim/S5_blur_effect.png', 0.5, 1.4, 6.0, 3.9, 'blur chart');
img(s, 'sim/S6_power_proxy_vs_throttle.png', 6.8, 1.4, 6.0, 3.9, 'power proxy chart');
s.addText('Blur helps here, the paper says it hurts — not explained by camera tilt', { x: 0.6, y: 5.45, w: 5.9, h: 0.8, fontSize: 15, bold: true, color: C.text2, isTextBox: true, margin: 0 });
s.addText('The power stand-in is predicted by throttle alone — so we added real wheel-energy counters to the simulator', { x: 6.9, y: 5.45, w: 5.9, h: 0.8, fontSize: 15, bold: true, color: C.text2, isTextBox: true, margin: 0 });

// ---- Real robot
curSec = 'Real Jackal';
sec('Real Jackal', 'Clearpath Jackal j100_0751 · human-driven straight passes · two outdoor sessions');

s = content('Two outdoor sessions so far');
const sess = [
  ['Session 1 — asphalt road', '26 September 2026', ['3 straight passes, 50–58 m', '0.54 m/s (joystick 0.60)', '137 GB recording (on the robot only)', 'No drone']],
  ['Session 2 — grass slope', '4 October 2026', ['5 passes (3 full, 2 short)', 'Same speed, 0.54 m/s', '4.1 GB recording, backed up', 'Ended early: controller battery']],
];
sess.forEach(([h, d, items], i) => {
  const x = 0.6 + i * 6.15;
  card(s, x, 1.5, 5.85, 4.1, `session ${i + 1} card`);
  s.addText(h, { x: x + 0.3, y: 1.7, w: 5.3, h: 0.6, fontSize: 22, bold: true, color: C.text2, isTextBox: true, margin: 0, fontFace: THEME.headFontFace });
  s.addText(d, { x: x + 0.3, y: 2.3, w: 5.3, h: 0.4, fontSize: 14, italic: true, color: C.accent4, isTextBox: true, margin: 0 });
  bullets(s, items, x + 0.3, 2.85, 5.3, 2.6, 16);
});
caption(s, 'Both: IMU 50 Hz (vibration band 1–20 Hz), motor current 50 Hz, battery 1 Hz, LiDAR, front camera (level). Same code labels both sessions.', 5.85);

s = content('Grass shakes the robot 2.2× more than asphalt');
img(s, 'real/R1_labels_grass_vs_asphalt.png', 0.5, 1.4, 12.3, 4.4, 'grass vs asphalt boxplots');
caption(s, 'Each dot = one 2.5 m segment. Downhill/uphill from the IMU pitch. One asphalt road and one grass strip, on different days. Source: results/20261004_jackal_s1_s2_labels.', 6.0);

s = content('Grass costs vibration and energy; uphill, energy');
img(s, 'real/R2_surface_vs_slope_effects.png', 0.5, 1.4, 8.2, 4.9, 'surface vs slope chart');
card(s, 9.1, 1.6, 3.6, 4.6, 'commentary card');
bullets(s, ['Grass vs asphalt (same slope): Mz +0.33, Mω +0.13, motor energy ≈ +60 %.', 'Uphill vs downhill on grass: +113 J per 2.5 m, vibration unchanged.',
  'Both effects have 95 % intervals that exclude zero.'], 9.3, 1.8, 3.2, 4.3, 15);
caption(s, 'Source: results/20261004_jackal_s1_s2_labels/grass_vs_asphalt.json (bootstrap over 3-segment blocks).');

s = content('Every pass: battery power and vibration');
const pas = D.passes;
const colorOf = p => p.surface === 'Asphalt' ? '7F8C8D' : (p.dir === 'out' ? '58D68D' : '1E8449');
const barOpts = (x, title, fmt) => ({ x, y: 1.4, w: 6.0, h: 4.6, barDir: 'col', chartColors: pas.map(colorOf), showLegend: false, showTitle: true, title,
  titleFontSize: 15, titleFontFace: '+mn-lt', titleColor: '1F3B2D', showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 11, dataLabelFontFace: '+mn-lt',
  dataLabelColor: '1A1A1A', dataLabelFormatCode: fmt, catAxisLabelFontSize: 11, catAxisLabelFontFace: '+mn-lt', catAxisLabelColor: '1A1A1A', valAxisLabelFontSize: 11,
  valAxisLabelFontFace: '+mn-lt', valAxisLabelColor: '7F8C8D', valGridLine: { color: 'DDDDDD', size: 0.5 }, catGridLine: { style: 'none' } });
s.addChart(pres.charts.BAR, [{ name: 'Battery power (W)', labels: pas.map(p => p.name), values: pas.map(p => p.power) }], { ...barOpts(0.5, 'Battery power while driving (W)', '0'), objectName: 'power per pass' });
s.addChart(pres.charts.BAR, [{ name: 'Median Mz', labels: pas.map(p => p.name), values: pas.map(p => p.mz) }], { ...barOpts(6.8, 'Median vibration Mz', '0.00'), objectName: 'vibration per pass' });
caption(s, 'A = asphalt (grey), G = grass (light = downhill, dark = uphill). Battery power includes ≈ 60–63 W idle (computers).', 6.15);

s = content('What these results do not show yet');
const lim = [['One site per surface', 'asphalt and grass on different days — surface is mixed with site, day, battery and temperature'],
  ['No drone video', 'the paper’s main input is still missing on the real robot'], ['No gravel, one speed', 'only 0.54 m/s; the plan asks for 0.5 / 0.9 / 1.3 m/s'],
  ['Slip is invisible', 'wheel odometry cannot measure true speed loss'], ['Simulation ≠ reality', 'the simulated Husky is 500 kg and speed-capped at 0.85 m/s']];
lim.forEach(([h, t], i) => {
  const y = 1.45 + i * 1.0;
  s.addShape(pres.shapes.OVAL, { x: 0.7, y: y + 0.1, w: 0.55, h: 0.55, fill: { color: C.accent3 }, line: { color: C.accent3 }, objectName: `limit ${i + 1} icon` });
  s.addText('!', { x: 0.7, y: y + 0.1, w: 0.55, h: 0.55, fontSize: 18, bold: true, color: C.background1, align: 'center', valign: 'middle', isTextBox: true, margin: 0 });
  s.addText(h, { x: 1.5, y, w: 3.6, h: 0.75, fontSize: 18, bold: true, color: C.text2, valign: 'middle', isTextBox: true, margin: 0 });
  s.addText(t, { x: 5.2, y, w: 7.5, h: 0.75, fontSize: 15, color: C.text1, valign: 'middle', isTextBox: true, margin: 0 });
});

// ---- Problems
curSec = 'Problems and next steps';
sec('Problems and next steps', '19 problems found this week — the main ones, then what is left');

s = content('Main problems solved this week');
const prob = [['Problem', 'Cause', 'Fix'],
  ['Drone lost to the front camera', 'Drone camera body-fixed (no gimbal)', 'Software gimbal; placement 2.6 → 0.4 m'],
  ['Recordings failed sensor checks', 'GPU training slowed the simulator', 'Pause training while recording'],
  ['Power stand-in not learnable', 'It follows the speed controller', 'Wheel-energy counters in the plugin'],
  ['Plugin change could crash', 'Ran on a second (physics) thread', 'Game-thread guard, reviewed first'],
  ['Shadows read as rough ground', 'No shadows in training data', 'Measured; needs shadowed data'],
  ['Real IMU only 50 Hz', 'Robot hardware / driver', 'Vibration band 1–20 Hz (declared)'],
  ['Real battery only 1 Hz', 'MCU topic rate', '50 Hz motor current × voltage'],
  ['Session-2 LiDAR raw packets', 'Recorded as packets', 'Official Velodyne converter (2104 clouds)']];
s.addTable(prob.map((r, i) => r.map(c => ({ text: c, options: { bold: i === 0, fontSize: 14, color: i === 0 ? 'FFFFFF' : '1A1A1A',
  fill: { color: i === 0 ? '1F3B2D' : (i % 2 ? 'FFFFFF' : 'F4F7F5') }, valign: 'middle' } }))),
  { x: 0.6, y: 1.4, w: 12.1, colW: [3.9, 3.9, 4.3], rowH: 0.52, border: { type: 'solid', color: 'DDDDDD', pt: 0.75 }, objectName: 'problems table' });
caption(s, 'All 19, with evidence: docs/reports/WEEKLY_RECORD_2026-09-29_to_2026-10-04.md and docs/knowledge_base/.');

// LAST: what's left
s = content('What is left');
const prog = [['Paper experiments in simulation', 4, 6, 'Fig. 5, Table I, Fig. 3, transfer done · blur open · power pending'],
  ['Supervisor outputs on real data', 6, 10, 'time, energy, Mz, Mω, area, reference done · d_min, tip-over partial · speed loss, drone input missing'],
  ['Field data coverage', 2, 6, 'asphalt, grass done · gravel, drone, 0.9 m/s, 1.3 m/s missing'],
  ['Trajectory model on real data', 0, 1, 'needs drone images and ≥ 3 surfaces']];
prog.forEach(([label, done, total, note], i) => {
  const y = 1.45 + i * 0.95;
  s.addText(label, { x: 0.6, y, w: 4.4, h: 0.4, fontSize: 16, bold: true, color: C.text2, isTextBox: true, margin: 0 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: y + 0.05, w: 4.6, h: 0.32, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `progress ${i + 1} track` });
  if (done > 0) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: y + 0.05, w: 4.6 * done / total, h: 0.32, rectRadius: 0.08, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: `progress ${i + 1} bar` });
  s.addText(`${done} / ${total}`, { x: 9.85, y, w: 1.0, h: 0.4, fontSize: 16, bold: true, color: C.accent1, isTextBox: true, margin: 0 });
  s.addText(note, { x: 0.6, y: y + 0.42, w: 12.1, h: 0.4, fontSize: 12, italic: true, color: C.accent4, isTextBox: true, margin: 0 });
});
card(s, 0.6, 5.3, 12.1, 1.5, 'next steps card');
s.addText([
  { text: 'Next: ', options: { bold: true, color: C.text2 } },
  { text: '1. Field session 3 — gravel + 2nd sites, drone video with cones, 3 speeds, robot measurements.  2. Simulator power test (≈ 2 h).  ' },
  { text: '3. Back up the 137 GB session-1 recording.  4. Train the trajectory model once drone data exists.  5. Blur question; paper write-up.' },
], { x: 0.85, y: 5.4, w: 11.6, h: 1.3, fontSize: 15, color: C.text1, valign: 'middle', isTextBox: true, margin: 0 });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('wrote', OUT);
})();
