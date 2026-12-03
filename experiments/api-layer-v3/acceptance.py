"""Authenticated public-recording acceptance test; never prints credentials."""
import json,base64,time,csv,io
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
base='http://100.79.147.115:8776';resources=Path('/home/speechtrain/interlanguage-xlsr/xlsr/resources');token=(resources/'stella-api-v1/client-token').read_text().strip()
def request(path,body=None,method=None,key='layer-v3-public-acceptance-001',auth=True):
 h={'User-Agent':'oollim-layer-profile-acceptance/3','Content-Type':'application/json','Idempotency-Key':key}
 if auth:h['Authorization']='Bearer '+token
 with urlopen(Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers=h,method=method),timeout=30) as r:return r.read()
def failcode(expected,*args,**kwargs):
 try:request(*args,**kwargs)
 except HTTPError as e:assert e.code==expected,(e.code,e.read());return True
 raise AssertionError('Expected HTTP error')
report={'unauthorized_rejected':failcode(401,'/v2/health',auth=False)}
health=json.loads(request('/v2/health'));assert health['profile']=='layer-leaders-v3';report['health']=health
r=next(r for r in json.loads((resources/'koreanocean-v1-inputs/speechocean.json').read_text()) if r['recording_id']=='000010011');audio=next((resources/'corpus/speechocean762/WAVE').rglob(r['recording_id']+'.WAV'))
body={'profile':'layer-leaders-v3','sample_language':'en-US','reference_text':r['reference_text'],'audio':{'name':'public-smoke.wav','content_base64':base64.b64encode(audio.read_bytes()).decode()}}
report['old_profile_rejected']=failcode(422,'/v2/utterance-evaluations',{**body,'profile':'qwk-leaders-v2'})
v=json.loads(request('/v2/utterance-evaluations',body));job=v['evaluation_id'];print('Public audio accepted; polling '+job,flush=True)
for _ in range(180):
 v=json.loads(request('/v2/utterance-evaluations/'+job))
 if v['state'] in ('completed','failed'):break
 time.sleep(2)
assert v['state']=='completed',v
assert json.loads(request('/v2/utterance-evaluations',body))['evaluation_id']==job
report['idempotency_conflict_rejected']=failcode(409,'/v2/utterance-evaluations',{**body,'reference_text':'Different text'})

result=v['result'];assert result['segmentation']=='none' and result['granularity']=='utterance'
rows=list(csv.DictReader(io.StringIO(request('/v2/utterance-evaluations/'+job+'/scores.csv').decode())));assert len(rows)==1
expected=json.loads(Path('/home/speechtrain/api-layer-v3/smoke.json').read_text())[0]['live_scores']
for d,s in expected.items():assert abs(result['utterance'][d+'_raw_score']-10*s)<1e-3
folder=Path('/home/speechtrain/api-layer-v3/jobs')/job;assert sorted(p.name for p in folder.iterdir())==['status.json']
report.update(completed=True,one_csv_row=True,inputs_removed=True,result=result)
request('/v2/utterance-evaluations/'+job,method='DELETE');report['delete_confirmed']=failcode(404,'/v2/utterance-evaluations/'+job)
Path('/home/speechtrain/api-layer-v3/acceptance.json').write_text(json.dumps(report,indent=2));print('ACCEPTANCE_PASSED',flush=True)
