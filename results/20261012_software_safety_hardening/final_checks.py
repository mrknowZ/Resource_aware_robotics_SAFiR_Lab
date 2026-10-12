"""Bounded source/evidence checks; writes only this audit folder."""
import ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).parent
before=json.loads((O/'starting_hashes.json').read_text())
names=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()
changed=[]
for name in names:
 p=Path(name)
 if name.startswith('graphify-out/'):continue
 if name in before and (not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=before[name]):changed.append(name)
new=['ml/costmap/feasibility.py','ml/costmap/test_feasibility.py','ml/data_readiness/boundaries.py','ml/data_readiness/model_provenance.py','ml/energy/status.py','scripts/field/output_safety.py','scripts/tests/test_safety_data_boundaries.py','scripts/tests/test_model_provenance_boundary.py','docs/knowledge_base/software_safety_hardening.md']
python_files=[p for p in changed+new if p.endswith('.py')]
for name in python_files:ast.parse(Path(name).read_text(),filename=name)
scientific=[p for p in changed if p.startswith(('datasets/','experiments/','models/','results/'))]
assert not scientific,scientific
b=json.loads((O/'golden_before.json').read_text());a=json.loads((O/'golden_final.json').read_text())
assert b['checks']==a['checks'] and b['hashes']==a['hashes']
# Recompute the bounded golden references at handoff, not every multi-GB raw asset.
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in b['hashes'].items())
for script,args in [('overlay_labels_on_frames.py',['missing','missing',str(O/'sentinel_overlay')]),('tt_mosaic.py',[str(O/'sentinel_mosaic.png'),'missing','--n0','0','--n1','1','--e0','0','--e1','1'])]:
 target=Path(args[2] if script.startswith('overlay') else args[0])
 if script.startswith('overlay'):target.mkdir(exist_ok=True)
 else:target.write_text('fixture sentinel')
 r=subprocess.run([sys.executable,'scripts/'+script,*args],capture_output=True,text=True,timeout=15)
 assert r.returncode and 'refusing to overwrite' in r.stderr,(script,r.stderr)
 if target.is_file():assert target.read_text()=='fixture sentinel'
rx=re.compile(r'write_text\(|write_bytes\(|json.dump\(|yaml.(?:safe_)?dump\(|savefig\(|np.save|torch.save\(|\.to_csv\(|cv2.imwrite\(|shutil.copy|copyfile\(|\.save\(|open\([^\n]*[\x27\x22][wax][b]?[\x27\x22]')
p=O/'writer_inventory.csv';rows=list(csv.DictReader(p.open()))
for row in rows:row['writer_lines']=','.join(str(i) for i,l in enumerate(Path(row['path']).read_text().splitlines(),1) if rx.search(l))
with p.open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
report=dict(python_syntax_files=len(python_files),golden_hashes_current=len(b['hashes']),golden_checks_equal=True,changed_historical_scientific_files=scientific,final_cli_sentinel_checks=2,changed_from_start=changed,new_source_docs=new)
(O/'FINAL_CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Files changed','', 'Compared with starting_hashes.json, not merely HEAD: prior audit changes were already present. No commits/pushes. All task artifacts are in results/20261012_software_safety_hardening/.','', '## Existing source/documents changed in this continuation','']
lines += ['- `'+p+'`' for p in changed]
lines += ['', '## New source/documents','']+['- `'+p+'`' for p in new]
lines += ['', '## Generated/evidence outputs','', '- `graphify-out/`: regenerated offline graph, source hashes, cache and wiki artifacts; generated deletions/replacements are not research-data deletion.', '- `results/20261012_software_safety_hardening/`: all requested reports, writer inventory, provenance sidecar, logs, golden/replay scripts and JSON; tmp_* and sentinel_* are explicitly synthetic test artifacts.', '', '## Preservation','', '- No historical tracked scientific file differs from the starting snapshot among Git-changed paths. All 88 golden reference hashes were rechecked at handoff.', '- Existing previous-audit source/config/docs changes remain; starting.patch records them. The earlier results/20261011_code_health_audit folder was not targeted by this work.', '- No calibration values, raw data, trained weights, datasets or recorded split files were modified. No full raw-corpus rehash was performed.']
(O/'FILES_CHANGED.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({k:v for k,v in report.items() if not isinstance(v,list)},indent=2))
