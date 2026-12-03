import json,threading,time,base64
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import pytest
from service_comparison.utterance_api import Jobs,Server
from service_comparison.utterance_scoring import PROFILE,CONTRACT,load_heads,profile_info

def test_all_bundles_and_counts():
 m,h=load_heads();assert len(m['configurations'])==70
 assert len({c['configuration'] for c in m['configurations']})==70
 assert all(c['heads'][d]['file'] in h for c in m['configurations'] for d in ('accuracy','fluency'))
 assert profile_info()['bundle_sha256']=='af03f07434f4c83659ab8fa27d87a42146f2ca9132ef0e36a30c47ad13516d77'

def test_grouped_routes_replay_csv_and_cleanup(tmp_path):
 calls=[]
 def runner(folder):
  calls.append((folder/'reference.txt').read_text())
  return {'state':'completed','schema_version':CONTRACT,'profile':PROFILE,'scores':[{'configuration':str(i),'accuracy_raw_score':80,'fluency_raw_score':70} for i in range(70)]}
 jobs=Jobs(tmp_path,runner);server=Server(('127.0.0.1',0),jobs,'test-token');threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_address[1])
 def call(path,body=None,auth=True):
  h={'Content-Type':'application/json','Idempotency-Key':'test-grouped-001'}
  if auth:h['Authorization']='Bearer test-token'
  with urlopen(Request(base+path,headers=h,data=json.dumps(body).encode() if body is not None else None)) as r:return r.read()
 try:
  with pytest.raises(HTTPError) as e:call('/v3/health',auth=False)
  assert e.value.code==401
  assert json.loads(call('/v3/profile'))['profile']==PROFILE
  body={'profile':PROFILE,'reference_text':'A complete recording.','audio':{'content_base64':base64.b64encode(b'fixture').decode()}}
  with pytest.raises(HTTPError) as e:call('/v3/representation-evaluations',{**body,'profile':'layer-leaders-v3'})
  assert e.value.code==422
  v=json.loads(call('/v3/representation-evaluations',body));job=v['evaluation_id']
  for _ in range(100):
   v=json.loads(call('/v3/representation-evaluations/'+job))
   if v['state']=='completed':break
   time.sleep(.01)
  assert v['state']=='completed' and len(calls)==1
  assert len(call('/v3/representation-evaluations/'+job+'/scores.csv').decode().splitlines())==71
  assert json.loads(call('/v3/representation-evaluations',body))['evaluation_id']==job
  with pytest.raises(HTTPError) as e:call('/v3/representation-evaluations',{**body,'reference_text':'Changed'})
  assert e.value.code==409
  assert [p.name for p in (tmp_path/job).iterdir()]==['status.json']
 finally:server.shutdown();server.server_close();jobs.pool.shutdown()

def test_shared_encoder_lock(tmp_path,monkeypatch):
 import fcntl
 from service_v3 import utterance_scoring as s
 monkeypatch.setattr(s,'RESOURCES',tmp_path);called=threading.Event();monkeypatch.setattr(s,'_features',lambda *args:called.set())
 with (tmp_path/'oollim-cpu-inference.lock').open('a') as guard:
  fcntl.flock(guard,fcntl.LOCK_EX);thread=threading.Thread(target=s.features,args=('audio','text'));thread.start()
  try:assert not called.wait(.05)
  finally:fcntl.flock(guard,fcntl.LOCK_UN)
  thread.join(2);assert called.is_set() and not thread.is_alive()

def test_mae_selection_remains_accuracy_anchored():
 import importlib.util
 from pathlib import Path
 p=Path(__file__).resolve().parents[1]/'experiments/layer-family-v1/train.py';spec=importlib.util.spec_from_file_location('family_training',p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 a={'alpha':1.,'ratio':1,'metrics':[{'spearman':.5,'mae':1},{'spearman':.3,'mae':5}]};b={'alpha':10.,'ratio':1,'metrics':[{'spearman':.5,'mae':2},{'spearman':.9,'mae':1}]}
 assert module.choose([a,b],'accuracy_mae',1)==a
 assert module.choose([a,b],'spearman',1)==b
