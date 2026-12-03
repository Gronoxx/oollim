import json
from pathlib import Path
from oollim_app.profiles import (CONSTRUCTS,CURRENT_LEADERS,construct_bundle_path,
                                 compose_profile,current_leaders_path)
from oollim_app.common import sha
from oollim_app.engine import load_bundle

def test_custom_profile_preserves_exact_weights_and_stable_identity(tmp_path):
    sources={c:construct_bundle_path(c,*CURRENT_LEADERS[c]) for c in CONSTRUCTS}
    first=compose_profile(sources,tmp_path/'first')
    second=compose_profile(sources,tmp_path/'second')
    assert first.read_bytes()==second.read_bytes()
    cfg=load_bundle(first)
    assert cfg['feature_protocol']=='pinned-layers-v1'
    for c,source in sources.items():
        original=load_bundle(source)
        assert sha(first.parent/cfg['heads'][c])==original['files'][original['heads'][c]]
        assert cfg['constructs'][c]['model_version']==original['model_version']
    assert load_bundle(current_leaders_path())['heads'].keys()==cfg['heads'].keys()

def test_custom_profile_requires_all_constructs(tmp_path):
    import pytest
    with pytest.raises(ValueError,match='requires accuracy'):
        compose_profile({'accuracy':current_leaders_path()},tmp_path)

def test_prosody_rejects_untrained_intermediate_layers():
    import pytest
    with pytest.raises(ValueError,match='trained'):
        construct_bundle_path('prosody','korean','1G-S','new')
