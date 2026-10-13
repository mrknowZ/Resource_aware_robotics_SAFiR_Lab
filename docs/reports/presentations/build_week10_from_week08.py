import copy
from pptx import Presentation
from pptx.util import Emu
from PIL import Image
from lxml import etree
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'

p = Presentation('struct.pptx'); S = list(p.slides)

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

# 1 cover
set_text(shp(S[0], 'Text 6'), ['13-Oct-2026'])
# 2 outline
set_text(shp(S[1], 'Text 1'), ['1. Simulation results', '2. Real data', '3. Drone vs robot camera', '4. Which model', '5. Choosing a path', '6. Next steps'])
# 3, 4 simulation (Week 8 results, kept)
title(S[2], 'Simulation: drone vs robot camera')
title(S[3], 'Simulation: safer paths')
# 5 real data
s = S[4]; title(s, 'Real world: Jackal + drone')
set_text(shp(s, 'Text 2'), ['Session 3: drone + robot'])
for nm, img, x in (('Picture 161', 'img/drone.jpg', 0.6), ('Picture 162', 'img/drone_gravel.jpg', 6.9)):
    sh_ = shp(s, nm); sh_.left, sh_.top, sh_.width, sh_.height = Emu(int(914400 * x)), Emu(int(914400 * 1.8)), Emu(int(914400 * 6.0)), Emu(int(914400 * 3.375)); set_pic(s, sh_, img)
set_text(shp(s, 'TextBox 9'), ['3', 'sessions', '']); set_text(shp(s, 'TextBox 10'), ['2 cm', 'alignment', '']); set_text(shp(s, 'TextBox 8'), ['887', 'paired spots', ''])
# 6 labels per surface
s = S[5]; title(s, 'Real result: labels per surface'); set_pic(s, shp(s, 'Picture 79'), 'img/by_surface.png')
set_text(shp(s, 'Text 2'), ['Grass: bumpiest', 'Gravel: most vibration', 'Energy follows slope'])
# 7 two cameras
s = S[6]; title(s, 'Same spot, two cameras'); set_pic(s, shp(s, 'Picture 79'), 'img/pairs.jpg')
set_text(shp(s, 'Text 2'), ['Drone: sharp', 'Front: smeared (camera 0.45 m high)'])
# 8 real Table I
s = S[7]; title(s, 'Real result: drone vs robot camera'); set_pic(s, shp(s, 'Picture 79'), 'img/dvf.png')
set_text(shp(s, 'Text 2'), ['No reliable difference', 'Drone better: energy on grass (+10 %)', 'Paper +21 %, ours −1 %'])
# 9 models
s = S[8]; title(s, 'Real result: which model is best')
set_table(shp(s, 'Table 79'), [['Test (error, lower = better)', 'ResNet18', 'DINOv2', 'DINOv3'],
                               ['Patch, same site: Mz', '0.195', '0.207', '0.206'],
                               ['Whole frame, same site: Mz', '0.173', '0.157', '0.166'],
                               ['New field: Mz', '0.207', '0.274', '0.270'],
                               ['New field: Mω', '0.043', '0.035', '0.034'],
                               ['Energy per path (% error)', '6.5', '3.2', '3.9']], [0.4, 0.2, 0.2, 0.2])
set_text(shp(s, 'Text 2'), ['No model wins everywhere'])
# 10 path choice
s = S[9]; title(s, 'Real: choosing one path'); sh_ = shp(s, 'Picture 79'); sh_.top, sh_.height = Emu(int(914400 * 1.15)), Emu(int(914400 * 5.7)); set_pic(s, sh_, 'img/choice.png')
set_text(shp(s, 'Text 2'), ['−17 % bumpiness', 'Same length (19.7 m)', 'One surface: keep shortest'])
# 11 sim vs real
s = S[10]; title(s, 'Simulation vs real')
set_table(shp(s, 'Table 79'), [['', 'Simulation (Husky)', 'Real Jackal'],
                               ['Drone vs camera', '+19 to +27 %', '−1 % (no difference)'],
                               ['Safer paths', '12 / 12 drives', '−17 % bumpiness (offline)'],
                               ['Power Mp', 'Not possible', 'Per path: 3–9 % error'],
                               ['New place', 'Works', 'Mω yes, Mz no']], [0.24, 0.38, 0.38])
set_text(shp(s, 'Text 2'), ['Real: one day, one speed'])
# 12 next steps
s = S[11]; title(s, 'Next steps')
for ch, tb, a, b in (('Chevron 79', 'TextBox 80', 'Chessboard', 'Camera height + tilt'), ('Chevron 81', 'TextBox 82', 'Field day', 'Speeds + tall grass'),
                     ('Chevron 83', 'TextBox 84', 'New outputs', 'Speed loss, area, risk'), ('Chevron 85', 'TextBox 86', 'Report', 'By 23 Oct')):
    set_text(shp(s, ch), [a]); set_text(shp(s, tb), [b])
set_pic(s, shp(s, 'Picture 87'), 'img/choice.png')
set_text(shp(s, 'TextBox 88'), ['Today: offline route']); set_text(shp(s, 'TextBox 91'), ['Goal: drive + measure'])
for i, sl in enumerate(S, 1):
    page(sl, i)
p.save('Ali_sher_Week_10.pptx'); print('saved')
