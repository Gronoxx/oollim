import hashlib
import importlib
import os
from pathlib import Path
import sys
import pytest
import torch
from oollim_app.verification import sha256, _cache
from oollim_app.attention_runtime import AttentionRuntime, MODULES, CLASSES

@pytest.mark.skipif(os.name=="nt", reason="Windows uses inference-scoped read locks; tested separately")
def test_digest_reuse_and_invalidation(tmp_path, monkeypatch):
    p=tmp_path/'asset';p.write_bytes(b'first')
    real=hashlib.sha256; calls=[]
    def counted(*a,**k):calls.append(1);return real(*a,**k)
    monkeypatch.setattr(hashlib,'sha256',counted)
    a=sha256(p);assert sha256(p)==a and len(calls)==1
    timestamp=p.stat().st_mtime_ns
    p.write_bytes(b'other');os.utime(p,ns=(timestamp,timestamp))
    assert sha256(p)!=a and len(calls)==2
    replacement=tmp_path/'new';replacement.write_bytes(b'third');replacement.replace(p)
    assert sha256(p)==real(b'third').hexdigest()
    p.unlink()
    with pytest.raises(FileNotFoundError):sha256(p)

@pytest.fixture(scope='module')
def sources():
    root=Path(os.environ.get('OOLLIM_TEST_RESOURCES','speech/resources')).resolve()
    esp=root/'source/wanchichen-espnet-5b52d57'
    if not (esp/'espnet').exists():pytest.skip('Pinned sources not installed')
    sys.path[:0]=[str(esp),str(root/'phoneticxeus')]
    return [importlib.import_module(name) for name in MODULES]

@pytest.mark.parametrize('kind',CLASSES)
@pytest.mark.parametrize('mask_kind',['none','padding','query','all_masked'])
@pytest.mark.parametrize('source_index',[0,1])
def test_attention_parity(sources,kind,mask_kind,source_index):
    torch.manual_seed(12)
    cls=getattr(sources[source_index],kind)
    layer=cls(2,8,.2).eval(); x=torch.randn(2,9,8)
    mask=None
    if mask_kind!='none':
        mask=torch.ones(2,9 if mask_kind=='query' else 1,9,dtype=torch.bool)
        mask[:,:,-2:]=False
        if mask_kind=='all_masked':mask[0]=False
    args=(x,x,x,mask) if kind=='MultiHeadedAttention' else (x,x,x,torch.randn(1,9 if kind.startswith('Legacy') else 17,8),mask)
    with torch.no_grad():expected=layer(*args)
    original=layer.forward
    with AttentionRuntime() as opt:
        opt.patch(layer)
        with torch.no_grad():actual=layer(*args)
        torch.testing.assert_close(actual,expected,rtol=1e-5,atol=1e-6)
        assert opt.calls==1 and layer.attn is None
        layer.train();layer(*args).sum().backward()
        assert opt.calls==1
    assert layer.forward==original

def test_new_instances_and_parent_hook(sources):
    with AttentionRuntime() as opt:
        for _ in range(10):
            layer=sources[1].MultiHeadedAttention(2,8,0).eval()
            class Parent(torch.nn.Module):
                def __init__(self):super().__init__();self.attention=layer
                def forward(self,x):return self.attention(x,x,x,None)
            with torch.no_grad():Parent().eval()(torch.randn(1,5,8))
        assert opt.calls==10 and opt.patched==10

def test_release_payload_contains_optimizations():
    import json
    root=Path(__file__).resolve().parents[1]
    names=json.loads((root/'packaging/source-files.json').read_text())
    assert all((root/name).is_file() for name in names)
    assert {'oollim_app/verification.py','oollim_app/attention_runtime.py'} <= set(names)

@pytest.mark.skipif(os.name!='nt', reason='Native Windows sharing semantics')
def test_windows_readlock_acceptance():
    import subprocess
    root=Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable,str(root/'packaging/verify_windows_cache.py'),str(root)],check=True)
