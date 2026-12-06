"""Validate grouped live scores against public cached representations and v3 heads."""
import sys,json,csv,io,hashlib
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from service_comparison.utterance_scoring import predict,load_heads
base=Path('/home/speechtrain');work=base/'layer-family-v1';state=json.loads((work/'client-smoke/results-final/requests/1publicSmokeRecording00001.json').read_text());response=state['response'];cache=base/'encoder-candidates-v1/cache/speechocean';rows=json.loads((cache/'manifest.json').read_text())['rows'];i=next(i for i,r in enumerate(rows) if r['recording_id']=='000010011');blocks={}
for e,p in {'xeus':base/'all-encoder-layers-v1/xeus/pooled.npz','xlsr':base/'xlsr-layers-v1/extraction/speechocean-pooled.npz','phoneticxeus':base/'all-encoder-layers-v1/phoneticxeus/pooled.npz'}.items():
 with np.load(p) as z:
  assert str(z['recording_ids'][i])=='000010011'
  for key in ('baseline','block16' if e=='xlsr' else 'block17'):blocks[e+':'+key]=z[key][i]
with np.load(cache/'features.npz') as z:blocks['ipa']=z['ipa'][i]
expected={r['configuration']:r for r in predict(blocks)};actual=response['result']['scores'];errors=[abs(r[d+'_raw_score']-expected[r['configuration']][d+'_raw_score']) for r in actual for d in ('accuracy','fluency')];assert max(errors)<.001,max(errors)
manifest,heads=load_heads();modelmatches={}
for d,key in [('accuracy','new__1G-S__koreanocean'),('fluency','new__3RB-C__aesopocean')]:
 cfg=next(c for c in manifest['configurations'] if c['configuration']==key);h=heads[cfg['heads'][d]['file']]
 with np.load(ROOT/'models/layer-leaders-v3'/(d+'.npz')) as z:modelmatches[d]=max(float(np.max(np.abs(h[k]-z[k]))) for k in z.files)
 assert modelmatches[d]<1e-10
resources=base/'interlanguage-xlsr/xlsr/resources';token=(resources/'stella-api-v1/client-token').read_text().strip();url='http://100.79.147.115:8778'
def req(path,method='GET',auth=True):
 h={'User-Agent':'oollim-public-grouped-validation/1'}
 if auth:h['Authorization']='Bearer '+token
 with urlopen(Request(url+path,headers=h,method=method),timeout=30) as r:return r.read()
try:req('/v3/health',auth=False);raise AssertionError('Missing authentication')
except HTTPError as e:assert e.code==401
job=state['evaluation_id'];csvrows=list(csv.DictReader(io.StringIO(req('/v3/representation-evaluations/'+job+'/scores.csv').decode())));assert len(csvrows)==70
assert [p.name for p in (work/'jobs'/job).iterdir()]==['status.json']
report={'passed':True,'public_recording':'000010011','configurations':70,'scores':140,'max_live_cached_error_0_100':max(errors),'selected_v3_coefficient_max_difference':modelmatches,'csv_rows':len(csvrows),'authentication_checked':True,'inputs_removed':True,'bundle_sha256':response['result']['bundle_sha256']}
for folder in ('results','results-final'):
 s=json.loads((work/'client-smoke'/folder/'requests/1publicSmokeRecording00001.json').read_text());req('/v3/representation-evaluations/'+s['evaluation_id'],method='DELETE')
report['smoke_jobs_deleted']=True;(work/'acceptance.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
