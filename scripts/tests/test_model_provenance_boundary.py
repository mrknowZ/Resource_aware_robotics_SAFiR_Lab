"""Provenance fixtures: monkeypatched loader, no downloads or training."""
from types import SimpleNamespace
import pytest


def test_dinov3_revision_is_forwarded_offline(monkeypatch):
    from ml.dinov3 import features as f
    called={}
    class Net:
        config=SimpleNamespace(_commit_hash='resolved-fixture-revision')
        def eval(self):return self
        def parameters(self):return []
    def load(name,**kwargs):called.update(name=name,**kwargs);return Net()
    monkeypatch.setattr(f.AutoModel,'from_pretrained',load)
    net=f.load_backbone(revision='fixture-revision')
    assert called['revision']=='fixture-revision' and called['local_files_only'] is True
    assert net._safir_provenance['resolved_revision']=='resolved-fixture-revision'


@pytest.mark.parametrize('name,dim',[('resnet18',512),('dinov2',384),('dinov3',384)])
def test_model_records_are_explicit(name,dim):
    from ml.data_readiness.model_provenance import model_record
    r=model_record(name,checkpoint=None,preprocessing='fixture preprocessing',pixels=32)
    assert r['embedding_size']==dim and r['head']==[dim,256,64,1]
    assert r['source'] and r['preprocessing']=='fixture preprocessing'
    assert r['checkpoint'] is None and r['revision_status']=='unrecorded'
