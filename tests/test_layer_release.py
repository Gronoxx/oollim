import json
from pathlib import Path
import numpy as np
from oollim_app.common import ROOT,imports_path
from oollim_app.engine import load_bundle

def test_layer_bundles_preserve_source_coefficients():
    imports_path()
    from pronunciation.fusion import UnifiedScorer
    paths=list((ROOT/'models/layer-options-v1').rglob('family.json'))
    assert len(paths)==70
    for path in paths+[ROOT/'models/current-leaders-v1/family.json']:
        cfg=load_bundle(path)
        assert cfg['feature_protocol']=='pinned-layers-v1'
        for c,name in cfg['heads'].items():
            head=UnifiedScorer(path.parent/name)
            assert head.width==sum(17 if b=='ipa' else 2048 for b in head.blocks)
            assert np.isfinite(head.predict_features(np.zeros((1,head.width)))).all()

def test_current_leaders_keep_old_accuracy_and_prosody():
    cfg=load_bundle(ROOT/'models/current-leaders-v1/family.json')
    assert cfg['construct_sources']=={
        'accuracy':{'family':'koreanocean','method':'1G-S','layers':'final'},
        'fluency':{'family':'aesopocean','method':'3RB-C','layers':'intermediate'},
        'prosody':{'family':'koreanocean','method':'5G-AMAE','layers':'final'},
    }
    old=ROOT/'models/selection-comparison-v1'
    for c,method in [('accuracy','spearman'),('prosody','historical_grid_damae')]:
        assert (ROOT/'models/current-leaders-v1'/f'{c}.npz').read_bytes()==(old/method/'koreanocean'/f'{c}.npz').read_bytes()
