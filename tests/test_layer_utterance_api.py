import json,threading,time,base64
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import pytest
from service_v3.utterance_scoring import result_table,CONTRACT,PROFILE
from service_v3.utterance_api import Jobs,Server,ApiError

def test_no_splitting_or_rescaling():
    r=result_table(dict(accuracy=10.3,fluency=8.,prosody=7.),{},12.)
    assert r['utterance']['accuracy_raw_score']==103
    assert r['utterance']['accuracy_score']==100 and r['utterance']['accuracy_clipped']
    assert r['segmentation']=='none' and 'sentences' not in r and 'words' not in r

def test_versioned_route_and_recovery(tmp_path):
    calls=[]
    def runner(folder):
        calls.append((folder/'reference.txt').read_text())
        return result_table(dict(accuracy=8.,fluency=7.,prosody=6.),{},2.)
    jobs=Jobs(tmp_path,runner);server=Server(('127.0.0.1',0),jobs,'test-token');threading.Thread(target=server.serve_forever,daemon=True).start()
    base='http://127.0.0.1:'+str(server.server_address[1])
    def call(path,body=None):
        req=Request(base+path,headers={'Authorization':'Bearer test-token','Content-Type':'application/json','Idempotency-Key':'synthetic-test'},data=json.dumps(body).encode() if body else None)
        with urlopen(req) as response:return response.read()
    try:
        assert json.loads(call('/v2/health'))['schema_version']==CONTRACT
        with pytest.raises(HTTPError) as e:call('/v1/evaluations')
        assert e.value.code==404
        body=dict(reference_text='Two sentences. Stay together.',audio={'content_base64':base64.b64encode(b'public fixture').decode()})
        v=json.loads(call('/v2/utterance-evaluations',body));job=v['evaluation_id']
        for _ in range(100):
            v=json.loads(call('/v2/utterance-evaluations/'+job))
            if v['state']=='completed':break
            time.sleep(.01)
        assert v['state']=='completed' and len(calls)==1 and calls[0]==body['reference_text']
        assert json.loads(call('/v2/utterance-evaluations',body))['replayed']
        assert len(call('/v2/utterance-evaluations/'+job+'/scores.csv').decode().splitlines())==2
        assert [p.name for p in (tmp_path/job).iterdir()]==['status.json']
    finally:server.shutdown();server.server_close();jobs.pool.shutdown()

def test_profile_bundle_and_preserved_prosody():
    from service_v3.utterance_scoring import load_heads
    import numpy as np
    m,h=load_heads()
    assert m['models']['prosody']['checkpoint_sha256']=='fb1ea2b78a76f00182b8c424f3c8f753c43e84ce39248a99fd5364900246a037'
    assert m['models']['accuracy']['family']=='koreanocean'
    assert m['models']['fluency']['family']=='aesopocean'
    assert m['models']['accuracy']['blocks']==['xeus:baseline','xlsr:block16','phoneticxeus:block17','ipa']
    assert m['models']['fluency']['blocks']==['xeus:block17','xlsr:block16']
    for d,v in h.items():
        assert all(np.isfinite(x).all() for x in v.values())
        assert v['coef'].shape==(len(v['scaler_mean']),3)
