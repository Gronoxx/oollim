import importlib.util,json
from pathlib import Path
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('layer_client',ROOT/'handoff/layer-family-comparison-v1/evaluate_stella_layers.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)

def test_drive_matching_and_empty_rows(tmp_path):
 rid='1abcdEFGH_0123456789-xyz';url='https://drive.google.com/file/d/'+rid+'/view?usp=sharing'
 assert c.drive_id(url)==rid and c.drive_id('https://drive.google.com/open?id='+rid)==rid
 (tmp_path/('name with spaces_'+rid+'.mp4')).write_bytes(b'audio')
 assert len(c.match_audio(tmp_path,[rid]))==1
 (tmp_path/(rid+'.wav')).write_bytes(b'other')
 with pytest.raises(ValueError,match='More than one'):c.match_audio(tmp_path,[rid])

def test_statistics_pairing_and_scale():
 h=np.array([0.,20,40,60,80,100]);speakers=['a','a','b','c','d','d']
 r=c.compare_scores(h,h,h,speakers,bootstrap=100,comparisons=1)
 assert r['n']==6 and r['n_speakers']==4
 assert r['metrics']['new']=={'spearman':1.,'qwk':1.,'mae':0.}
 for k in r['deltas']:assert r['deltas'][k]==0 and r['bootstrap'][k]['ci_95']==[0,0]
 assert c._qwk(np.array([0.,100]),np.array([100.,0]))==-1.
 r=c.compare_scores([0,50,100,np.nan],[0,50,100,90],[-1,50,101,90],['a','b','c','d'],bootstrap=10)
 assert r['n']==3 and r['excluded']==1 and r['clipping_counts']['new']['total']==2
 assert r['metrics']['new']['qwk']==1 and r['metrics']['new']['mae']==pytest.approx(2/3)

def fake_profile_result(digest):
 profile={'configurations':[]};rows=[]
 for key in c.CONFIGS:
  rep,m,f=key.split('__');cfg={'configuration':key,'representation':rep,'family':f,'method':m,'heads':{d:{'checkpoint_sha256':'abc'} for d in ('accuracy','fluency')}};profile['configurations'].append(cfg)
  row={k:v for k,v in cfg.items() if k!='heads'}
  for d in ('accuracy','fluency'):row.update({d+'_raw_score':80.,d+'_score':80.,d+'_clipped':False,d+'_checkpoint_sha256':'abc'})
  rows.append(row)
 response={'state':'completed','evaluation_id':'a'*32,'input_sha256':digest,'result':{'profile':c.PROFILE,'schema_version':c.CONTRACT,'bundle_sha256':c.EXPECTED_BUNDLE,'segmentation':'none','scores':rows}}
 return profile,response

def test_resume_persists_id_before_poll_and_reuses_completed(tmp_path):
 audio=tmp_path/'input.wav';audio.write_bytes(b'fixture');reference='hello';digest=c.fingerprint(audio,reference);profile,response=fake_profile_result(digest);statefile=tmp_path/'state.json';calls=[]
 class Client:
  base='http://127.0.0.1:8778'
  def call(self,path,body=None,key=None):
   calls.append((path,body))
   if body is not None:return {k:response[k] for k in ('state','evaluation_id','input_sha256')}
   assert json.loads(statefile.read_text())['evaluation_id']=='a'*32
   return response
 c.obtain(Client(),audio,reference,statefile,profile)
 assert len(calls)==2
 c.obtain(Client(),audio,reference,statefile,profile)
 assert len(calls)==2
 audio.write_bytes(b'changed')
 with pytest.raises(ValueError,match='different audio'):c.obtain(Client(),audio,reference,statefile,profile)

def test_wrong_job_is_rejected():
 p,r=fake_profile_result('digest')
 with pytest.raises(ValueError,match='identity mismatch'):c.validate_result(r,{'input_sha256':'different','evaluation_id':'a'*32},p)

def test_client_lock(tmp_path):
 first=c.acquire_lock(tmp_path)
 try:
  with pytest.raises(ValueError,match='Another client'):c.acquire_lock(tmp_path)
 finally:first.close()

def test_expired_job_is_not_resubmitted(tmp_path):
 from urllib.error import HTTPError
 audio=tmp_path/'in.wav';audio.write_bytes(b'x');digest=c.fingerprint(audio,'hello');p,_=fake_profile_result(digest);f=tmp_path/'state.json';c.atomic(f,{'drive_id':'state','input_sha256':digest,'bundle_sha256':c.EXPECTED_BUNDLE,'base_url':'http://127.0.0.1:8778','idempotency_key':'key','evaluation_id':'a'*32,'state':'running'})
 class Client:
  base='http://127.0.0.1:8778'
  def call(self,path,body=None,key=None):
   assert body is None
   raise HTTPError(path,404,'expired',{},None)
 assert c.obtain(Client(),audio,'hello',f,p)['state']=='expired'
 assert c.obtain(Client(),audio,'hello',f,p)['state']=='expired'


def test_id_prefix_does_not_match_another_id(tmp_path):
 rid='1abcdEFGH0123456789xyz'
 (tmp_path/('prefix_'+rid+'MORE.wav')).write_bytes(b'x')
 assert c.match_audio(tmp_path,[rid])=={}

def test_misplaced_saved_result_rejected(tmp_path):
 audio=tmp_path/'in.wav';audio.write_bytes(b'x');digest=c.fingerprint(audio,'hello');profile,response=fake_profile_result(digest);f=tmp_path/'other.json'
 c.atomic(f,{'drive_id':'wrong','input_sha256':digest,'bundle_sha256':c.EXPECTED_BUNDLE,'base_url':'http://127.0.0.1:8778','evaluation_id':'a'*32,'state':'completed','response':response})
 class Client:base='http://127.0.0.1:8778'
 with pytest.raises(ValueError):c.obtain(Client(),audio,'hello',f,profile)

def test_csv_ignores_empty_and_nan_rows(tmp_path):
 fields=['URL']+[f'h{i}-{co}Score' for i in (1,2,3) for co in c.LEADERS]
 row={k:'80' for k in fields};row['URL']='https://drive.google.com/file/d/1abcdefghij0123456789/view'
 f=tmp_path/'input.csv';c.csvwrite(f,[row,{},dict.fromkeys(fields,'NaN')],fields)
 rows,ids,_=c.load_rows(f);assert len(rows)==len(ids)==1

def test_statistics_exports_complete_tables(tmp_path,monkeypatch):
 from types import SimpleNamespace
 original=c.compare_scores
 def quick(*args,**kwargs):kwargs['bootstrap']=30;return original(*args,**kwargs)
 monkeypatch.setattr(c,'compare_scores',quick)
 rows=[];ids=[];values={}
 for i in range(8):
  rid='speaker'+str(i);ids.append(rid);rows.append({f'h{j}-{co}Score':str(30+i*7+j) for co in c.LEADERS for j in (1,2,3)})
  values[rid]={config:{co.lower()+'_raw_score':float(30+i*7+(2 if config.startswith('new') else 8)) for co in c.LEADERS} for config in c.CONFIGS}
 args=SimpleNamespace(speaker_column=None,bootstrap=100,seed=42)
 c.statistics(rows,ids,values,tmp_path,args)
 import csv
 for name,count in [('matched_comparisons.csv',70),('against_previous_leaders.csv',70),('previous_leaders_comparison.csv',2)]:
  with (tmp_path/name).open(encoding='utf-8-sig') as f:out=list(csv.DictReader(f))
  assert len(out)==count and all(int(r['N'])==8 for r in out)
 assert len(json.loads((tmp_path/'paired_statistics.json').read_text()))==140
