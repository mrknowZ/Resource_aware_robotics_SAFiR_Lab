"""Explicit fixture-only dataset/output/energy boundaries."""
import json
import numpy as np
import pytest
from ml.aerial_features.pipeline import validate_splits


def sample(pid='p', split='train'):
    return dict(patch_id=pid, site_id='s'+pid, run_id='r'+pid, source_image_sha256='h'+pid,
                domain='fixture', split=split, Mz=.3)


def test_duplicate_sample_within_same_split_rejected():
    with pytest.raises(ValueError, match='duplicate'):
        validate_splits([sample(), sample()])


@pytest.mark.parametrize('roles', [('train','test'),('train','val'),('val','test')])
def test_group_overlap_rejected(roles):
    a,b=sample('a',roles[0]),sample('b',roles[1]); b['run_id']=a['run_id']
    with pytest.raises(ValueError):
        validate_splits([a,b])


@pytest.mark.parametrize('target', [np.nan,np.inf,None])
def test_nonfinite_targets_rejected(target):
    from ml.data_readiness.boundaries import validate_samples
    r=sample();r['Mz']=target
    with pytest.raises(ValueError):validate_samples([r],metric='Mz')


def test_missing_target_group_and_empty_fold():
    from ml.data_readiness.boundaries import validate_samples, validate_folds
    for key in ('Mz','run_id','patch_id'):
        r=sample();del r[key]
        with pytest.raises(ValueError):validate_samples([r],metric='Mz')
    with pytest.raises(ValueError):validate_folds([dict(train_keys=['a'],val_keys=['b'],test_keys=[])])
    with pytest.raises(ValueError):validate_folds([dict(train_keys=['a','a'],val_keys=['b'],test_keys=['c'])])


def test_output_overwrite_requires_explicit_flag(tmp_path):
    from scripts.field.output_safety import guard_outputs
    p=tmp_path/'old.json';p.write_text('old')
    with pytest.raises(FileExistsError):guard_outputs([p])
    assert p.read_text()=='old'
    guard_outputs([p],overwrite=True)
    assert p.read_text()=='old'  # authorization never deletes an existing artifact


def test_energy_status_and_idle_once():
    from ml.energy.status import energy_record, subtract_idle
    e=energy_record(100.,'terminal_VI_estimate')
    assert e['status']=='terminal_VI_estimate' and not e['validated']
    d=subtract_idle(e,2.,10.)
    assert d['joules']==80. and d['idle_subtracted'] and not d['validated']
    with pytest.raises(ValueError):subtract_idle(d,2.,10.)
    with pytest.raises(ValueError):energy_record(100.,'validated_measurement')
    assert not energy_record(5.,'motor_proxy')['validated']


@pytest.mark.parametrize('script,args,is_dir', [
    ('make_block_folds.py',['missing','OUTPUT'],False),
    ('lidar_patch_features.py',['--lidar','missing','--tables','missing','--labels','missing','--out','OUTPUT'],False),
    ('build_fused_view_dataset.py',['missing','missing','OUTPUT'],True),
])
def test_active_cli_refuses_existing_output_before_input_io(tmp_path,script,args,is_dir):
    import subprocess,sys
    from pathlib import Path
    output=tmp_path/'evidence'
    if is_dir:output.mkdir()
    else:output.write_text('original')
    result=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'field'/script),
                           *[str(output) if x=='OUTPUT' else x for x in args]],capture_output=True,text=True,timeout=10)
    assert result.returncode and 'refusing to overwrite' in result.stderr
    if not is_dir:assert output.read_text()=='original'


def test_explicit_overwrite_cli(tmp_path):
    import subprocess,sys
    from pathlib import Path
    src=tmp_path/'fixture.json';out=tmp_path/'folds.json'
    src.write_text(json.dumps({'domain':'fixture','samples':[sample(str(i)) for i in range(6)]}))
    out.write_text('old')
    cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'field/make_block_folds.py'),str(src),str(out),'--k','3','--overwrite']
    result=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
    assert result.returncode==0,result.stderr
    assert len(json.loads(out.read_text()))==3 and 'EXPLICIT --overwrite' in result.stderr


def test_explicit_fold_rejects_missing_group():
    from scripts.paper_protocol_cv import make_explicit_folds
    with pytest.raises(ValueError):
        make_explicit_folds([dict(patch_id='a'),dict(patch_id='b')],
                            [dict(test=['r'])], 'run_id', 0, .1)


def test_pair_builder_duplicate_is_rejected(tmp_path):
    import subprocess,sys
    from pathlib import Path
    src=tmp_path/'src';src.mkdir()
    (src/'dataset.json').write_text(json.dumps(dict(domain='fixture',samples=[sample(),sample()])))
    (src/'front_views.json').write_text(json.dumps(dict(views={})))
    p=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'field/build_paired_view_datasets.py'),str(src),str(tmp_path/'out')],capture_output=True,text=True,timeout=10)
    assert p.returncode and 'duplicate' in p.stderr


def test_block_fold_builder_refuses_empty_test_group(tmp_path):
    import subprocess,sys
    from pathlib import Path
    src=tmp_path/'fixture.json';out=tmp_path/'folds.json'
    src.write_text(json.dumps({'domain':'fixture','samples':[sample('a'),sample('b')]}))
    p=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'field/make_block_folds.py'),str(src),str(out),'--k','3'],capture_output=True,text=True,timeout=10)
    assert p.returncode and not out.exists()
