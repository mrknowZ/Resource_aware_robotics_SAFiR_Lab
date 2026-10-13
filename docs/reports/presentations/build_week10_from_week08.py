import copy
from pptx import Presentation
from pptx.util import Emu
from PIL import Image
from lxml import etree
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'

p = Presentation('struct2.pptx'); S = list(p.slides)

def shp(slide, name):
    m = [s for s in slide.shapes if s.name == name]; assert len(m) == 1, (name, [s.name for s in slide.shapes]); return m[0]

def set_text(sh, lines):
    tf = sh.text_frame; ps = tf.paragraphs; txb = tf._txBody
    while len(tf.paragraphs) < len(lines):
        txb.append(copy.deepcopy(tf.paragraphs[-1]._p))
    for par, line in zip(tf.paragraphs, lines):
        runs = par.runs
        if not runs:
            par.add_run()
            runs = par.runs
        runs[0].text = line
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    for par in tf.paragraphs[len(lines):]:
        txb.remove(par._p)

def set_pic(slide, sh, path):
    _, rId = slide.part.get_or_add_image_part(path)
    blip = sh._element.find('.//' + NS + 'blip'); blip.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', rId)
    src = sh._element.find('.//' + NS + 'srcRect')
    if src is not None:
        src.getparent().remove(src)
    w, h = Image.open(path).size; bx, by, bw, bh = sh.left, sh.top, sh.width, sh.height
    s = min(bw / w, bh / h); nw, nh = int(w * s), int(h * s)
    sh.left, sh.top, sh.width, sh.height = bx + (bw - nw) // 2, by + (bh - nh) // 2, nw, nh

def set_table(sh, data, widths=None):
    tbl = sh.table._tbl; grid = tbl.find(NS + 'tblGrid'); cols = grid.findall(NS + 'gridCol')
    nc = len(data[0]); total = sum(int(c.get('w')) for c in cols)
    while len(cols) < nc:
        grid.append(copy.deepcopy(cols[-1])); [tr.append(copy.deepcopy(tr.findall(NS + 'tc')[-1])) for tr in tbl.findall(NS + 'tr')]; cols = grid.findall(NS + 'gridCol')
    while len(cols) > nc:
        grid.remove(cols[-1]); [tr.remove(tr.findall(NS + 'tc')[-1]) for tr in tbl.findall(NS + 'tr')]; cols = grid.findall(NS + 'gridCol')
    trs = tbl.findall(NS + 'tr')
    while len(trs) < len(data):
        tbl.append(copy.deepcopy(trs[-1])); trs = tbl.findall(NS + 'tr')
    while len(trs) > len(data):
        tbl.remove(trs[-1]); trs = tbl.findall(NS + 'tr')
    widths = widths or [1 / nc] * nc
    for c, f in zip(cols, widths):
        c.set('w', str(int(total * f)))
    T = sh.table
    def rpr(r, c):
        x = T.cell(r, c).text_frame._txBody.find('.//' + NS + 'rPr'); return copy.deepcopy(x) if x is not None else None
    ref = {'head': rpr(0, 1), 'first': rpr(1, 0), 'body': rpr(1, 1)}
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            set_text(T.cell(r, c), [val])
            want = ref['head'] if r == 0 else (ref['first'] if c == 0 else ref['body'])
            for run in T.cell(r, c).text_frame._txBody.iter(NS + 'r'):
                old = run.find(NS + 'rPr')
                if old is not None:
                    run.remove(old)
                if want is not None:
                    run.insert(0, copy.deepcopy(want))

def title(slide, t):
    set_text(shp(slide, 'Text 0'), [t])

def page(slide, n):
    for s in slide.shapes:
        if s.has_text_frame and s.text_frame.text.strip().isdigit() and s.left > Emu(914400 * 12):
            set_text(s, [str(n)])


IN = 914400
def box(sh, x=None, y=None, w=None, hh=None):
    if x is not None: sh.left = Emu(int(IN * x))
    if y is not None: sh.top = Emu(int(IN * y))
    if w is not None: sh.width = Emu(int(IN * w))
    if hh is not None: sh.height = Emu(int(IN * hh))

# 1 cover
set_text(shp(S[0], 'Text 6'), ['13-Oct-2026'])
# 2 outline
set_text(shp(S[1], 'Text 1'), ['1. Simulation: recap and corrections', '2. Real data and the SAFiR dataset', '3. Camera and drone vs robot camera',
                               '4. Models and energy', '5. Choosing a path', '6. Next steps'])
# 3 sim recap
s = S[2]; title(s, 'Simulation: what works'); set_pic(s, shp(s, 'Picture 79'), 'img/sim_mz.png')
set_text(shp(s, 'Text 2'), ['Drone beats camera: +19 to +27 %', 'Unseen field: 12 / 12 drives', 'Paths avoid rough ground'])
# 4 sim corrections
s = S[3]; title(s, 'Simulation: what we corrected')
set_table(shp(s, 'Table 79'), [['', 'Before', 'Now'],
                               ['Blur (paper Fig. 4)', 'Blur helps', 'No effect: it was a data leak'],
                               ['Test split', 'Random patches', 'By location'],
                               ['What the model learns', 'Roughness', 'Mostly surface type'],
                               ['Power Mp', 'Throttle stand-in', 'Not possible in simulation']], [0.28, 0.3, 0.42])
set_text(shp(s, 'Text 2'), ['Same checks used on real data'])
# 5 real world
s = S[4]; title(s, 'Real world: Jackal + drone')
set_text(shp(s, 'Text 2'), ['Same 1.5 m spot: robot camera and drone'])
set_pic(s, shp(s, 'Picture 161'), 'img/front_annot.jpg'); set_pic(s, shp(s, 'Picture 162'), 'img/drone_annot.jpg')
set_text(shp(s, 'TextBox 9'), ['3', 'sessions', '']); set_text(shp(s, 'TextBox 10'), ['2 cm', 'alignment', '']); set_text(shp(s, 'TextBox 8'), ['887', 'paired spots', ''])
# 6 dataset
s = S[5]; title(s, 'SAFiR dataset: one folder')
set_table(shp(s, 'Table 79'), [['Folder', 'Contents', 'Count'],
                               ['robot', 'Sensor readings', '4 recordings'],
                               ['front', 'Robot camera frames', '91 962'],
                               ['drone', 'Video frames (1 per s)', '1 313'],
                               ['patches', 'Drone + front pairs', '887'],
                               ['labels', 'Mz, Mω, Mp per 1.5 m', '2 068'],
                               ['dino', 'DINOv2 / v3 features', 'every frame']], [0.25, 0.47, 0.28])
set_pic(s, shp(s, 'Picture 80'), 'img/drone_gravel.jpg')
box(shp(s, 'Text 2'), y=5.25, hh=1.0); set_text(shp(s, 'Text 2'), ['Every patch can be checked by eye'])
set_text(shp(s, 'TextBox 81'), ['datasets/20261012_SAFIR_dataset (7.8 GB)'])
# 7 labels
s = S[6]; title(s, 'Labels per surface'); set_pic(s, shp(s, 'Picture 79'), 'img/by_surface.png')
set_text(shp(s, 'Text 2'), ['Grass: bumpiest', 'Gravel: most vibration', 'Energy follows slope'])
# 8 camera mount
s = S[7]; title(s, 'Camera height and tilt'); set_pic(s, shp(s, 'Picture 79'), 'img/chess.png')
set_text(shp(s, 'Text 2'), ['From depth: 0.452 m, 3.7° up', 'Check: A4 board upright at 0.6 m', 'Test: ±2 mm, ±0.3°'])
# 9 two cameras
s = S[8]; title(s, 'Same spot, two cameras'); set_pic(s, shp(s, 'Picture 79'), 'img/pairs.jpg')
set_text(shp(s, 'Text 2'), ['Drone: sharp', 'Front: smeared (camera 0.45 m high)'])
# 10 real Table I
s = S[9]; title(s, 'Real: drone vs robot camera'); set_pic(s, shp(s, 'Picture 79'), 'img/dvf.png')
set_text(shp(s, 'Text 2'), ['No reliable difference', 'Drone better: energy on grass (+10 %)', 'Paper +21 %, ours −1 %'])
# 11 models
s = S[10]; title(s, 'Real: which model is best')
set_table(shp(s, 'Table 79'), [['Test (error, lower = better)', 'ResNet18', 'DINOv2', 'DINOv3'],
                               ['Patch, same site: Mz', '0.195', '0.207', '0.206'],
                               ['Whole frame, same site: Mz', '0.173', '0.157', '0.166'],
                               ['New field: Mz', '0.207', '0.274', '0.270'],
                               ['New field: Mω', '0.043', '0.035', '0.034']], [0.4, 0.2, 0.2, 0.2])
set_text(shp(s, 'Text 2'), ['No model wins everywhere'])
# 12 DINO groups
s = S[11]; title(s, 'DINO: appearance groups'); set_pic(s, shp(s, 'Picture 79'), 'img/clusters.png')
set_text(shp(s, 'Text 2'), ['8 groups, no labels', 'Same day: DINOv3 groups help', 'Other days: no gain'])
# 13 energy per path
s = S[12]; title(s, 'Energy (Mp) per path'); set_pic(s, shp(s, 'Picture 79'), 'img/batt_bars.png')
set_text(shp(s, 'Text 2'), ['Per path: 3–9 % error', 'Per 1.5 m patch: too coarse (1 Hz battery)'])
# 14 how the planner chooses
s = S[13]; title(s, 'How the planner chooses')
for ch, tb, a, b in (('Chevron 79', 'TextBox 80', 'Candidates', '6 routes per image'), ('Chevron 81', 'TextBox 82', 'Score', 'Mz, Mω, energy, length'),
                     ('Chevron 83', 'TextBox 84', 'Pareto', 'Drop beaten routes'), ('Chevron 85', 'TextBox 86', 'Mission', 'Weights pick one')):
    set_text(shp(s, ch), [a]); set_text(shp(s, tb), [b])
set_pic(s, shp(s, 'Picture 87'), 'img/mw_map.png'); set_pic(s, shp(s, 'Picture 90'), 'img/choice.png')
set_text(shp(s, 'TextBox 88'), ['Predicted Mω map']); set_text(shp(s, 'TextBox 91'), ['Chosen route'])
# 15 path result
s = S[14]; title(s, 'Real: choosing one path'); sh_ = shp(s, 'Picture 79'); box(sh_, y=1.15, hh=5.7); set_pic(s, sh_, 'img/choice.png')
set_text(shp(s, 'Text 2'), ['−17 % bumpiness', 'Same length (19.7 m)', 'One surface: keep shortest'])
# 16 professor's list
s = S[15]; title(s, "Professor's list: status")
set_table(shp(s, 'Table 79'), [['Output', 'Status', 'Note'],
                               ['Time', 'Done', 'Route time ≈ 1 % error'],
                               ['Energy', 'Partly', 'Per path 3–9 % error'],
                               ['Mz, Mω', 'Done', 'Mω works on a new field'],
                               ['Speed loss ΔV', 'Not yet', 'Needs drone track'],
                               ['Area', 'Label only', 'From LiDAR'],
                               ['Risk', 'Label only', 'No obstacle pass yet']], [0.28, 0.22, 0.5])
box(shp(s, 'Text 2'), y=5.9); set_text(shp(s, 'Text 2'), ['Biggest gap: one speed only'])
# 17 sim vs real
s = S[16]; title(s, 'Simulation vs real')
set_table(shp(s, 'Table 79'), [['', 'Simulation (Husky)', 'Real Jackal'],
                               ['Drone vs camera', '+19 to +27 %', '−1 % (no difference)'],
                               ['Safer paths', '12 / 12 drives', '−17 % bumpiness (offline)'],
                               ['Power Mp', 'Not possible', 'Per path: 3–9 % error'],
                               ['New place', 'Works', 'Mω yes, Mz no']], [0.24, 0.38, 0.38])
set_text(shp(s, 'Text 2'), ['Real: one day, one speed'])
# 18 next steps
s = S[17]; title(s, 'Next steps')
for ch, tb, a, b in (('Chevron 79', 'TextBox 80', 'Chessboard', 'Camera height + tilt'), ('Chevron 81', 'TextBox 82', 'Field day', 'Speeds + tall grass'),
                     ('Chevron 83', 'TextBox 84', 'New outputs', 'Speed loss, area, risk'), ('Chevron 85', 'TextBox 86', 'Report', 'By 23 Oct')):
    set_text(shp(s, ch), [a]); set_text(shp(s, tb), [b])
set_pic(s, shp(s, 'Picture 87'), 'img/chess.png'); set_pic(s, shp(s, 'Picture 90'), 'img/drone_gravel.jpg')
set_text(shp(s, 'TextBox 88'), ['Print + measure']); set_text(shp(s, 'TextBox 91'), ['Field day: drive + measure'])
for i, sl in enumerate(S, 1):
    page(sl, i)
p.save('Ali_sher_Week_10.pptx'); print('saved')
