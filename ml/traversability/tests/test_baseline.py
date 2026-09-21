import json

import pytest
import torch

from ml.aerial_features.fixture import make_fixture
from ml.aerial_features.pipeline import build
from ml.traversability.baseline import (Patches, evaluate, load_manifest, model,
                                        normalization, train)


def test_normalization_train_only():
    rows=[{'split':'train','Mz':2},{'split':'train','Mz':4},{'split':'test','Mz':1000}]
    assert normalization(rows,'Mz')=={'min':2,'max':4,'constant':3}
    rows[1]['Mz']=2
    with pytest.raises(ValueError):normalization(rows,'Mz')


def test_model_scalar_output_and_gradient():
    torch.set_num_threads(2);net=model();x=torch.zeros(2,3,32,32)
    out=net(x);assert out.shape==(2,1);assert ((out>=0)&(out<=1)).all()
    out.sum().backward();assert net.fc[0].weight.grad is not None


def test_fixture_training_evaluation_and_integrity(tmp_path, monkeypatch):
    torch.set_num_threads(2)
    config=make_fixture(tmp_path/'source');build(config,tmp_path/'patches')
    path=tmp_path/'patches/dataset.json'
    with pytest.raises(ValueError,match='fixtures'):load_manifest(path)
    run=tmp_path/'training'
    original = Patches.__getitem__
    def guarded(self, i):
        assert self.rows[i]['split'] != 'test', 'training accessed held-out test pixels'
        return original(self, i)
    with monkeypatch.context() as m:
        m.setattr(Patches, '__getitem__', guarded)
        train(path,run,epochs=1,batch_size=4,pixels=32,allow_fixture=True)
    assert not (run/'metrics.json').exists()  # training does not evaluate test
    result=evaluate(path,run/'best.pt',tmp_path/'evaluation',allow_fixture=True)
    assert result['classification']=='fixture_only'
    assert result['overall']['resnet18']['n']>=2
    data=json.loads(path.read_text());row=data['samples'][0]
    patch=path.parent/row['image'];patch.write_bytes(b'corrupt')
    ds=Patches(path,[row],'Mz',normalization(data['samples'],'Mz'),32)
    with pytest.raises(ValueError,match='hash'):ds[0]
    path.write_text(path.read_text()+' ')
    with pytest.raises(ValueError,match='changed'):evaluate(path,run/'best.pt',tmp_path/'changed',allow_fixture=True)
