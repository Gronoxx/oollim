"""Native Windows read-lock acceptance; no model downloads required."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from oollim_app import verification as v
assert os.name == 'nt'
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'asset';p.write_bytes(b'first');stamp=p.stat().st_mtime_ns
    with v.inference_verification():
        first=v.sha256(p)
        real=v.hashlib.sha256
        def forbidden(*a, **k):raise AssertionError('Unchanged locked asset rehashed')
        v.hashlib.sha256=forbidden
        try:assert v.sha256(p)==first
        finally:v.hashlib.sha256=real
        assert p.read_bytes()==b'first' # ordinary readers remain compatible
        for action in (lambda:p.write_bytes(b'other'), lambda:p.unlink()):
            try:action()
            except PermissionError:pass
            else:raise AssertionError('Locked file could be modified/deleted')
        q=Path(tmp)/'replacement';q.write_bytes(b'third')
        try:q.replace(p)
        except PermissionError:pass
        else:raise AssertionError('Locked file could be replaced')
        with v.inference_verification():assert v.sha256(p)==first
        assert p in v._windows_streams
    assert not v._windows_streams
    p.write_bytes(b'other');os.utime(p,ns=(stamp,stamp))
    assert v.sha256(p)==hashlib.sha256(b'other').hexdigest()!=first
    q.replace(p);assert v.sha256(p)==hashlib.sha256(b'third').hexdigest()
    try:
        with v.inference_verification():
            v.sha256(p)
            raise RuntimeError('exercise exception cleanup')
    except RuntimeError:pass
    assert not v._windows_streams
    p.unlink()
    # Temporary installation files can be renamed after ordinary verification.
    q.write_bytes(b'install');v.sha256(q);q.replace(p)
    with v.inference_verification():
        for i in range(140):
            f=Path(tmp)/str(i);f.write_bytes(b'x');v.sha256(f)
        assert len(v._windows_streams)<=128
    assert not v._windows_streams
print('PASS: checksum reuse, reader compatibility, write/delete/replace blocking, post-release invalidation, nested/exception cleanup, installer rename, handle bound')
