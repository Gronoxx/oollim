"""Public-audio live extraction versus immutable experiment feature caches."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
import sys,json,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from service_v3.utterance_scoring import features,predict,RESOURCES,decode
work=Path('/home/speechtrain/api-layer-v3');cache=Path('/home/speechtrain/encoder-candidates-v1/cache/speechocean')
rows=json.loads((cache/'manifest.json').read_text())['rows'];texts={r['recording_id']:r['reference_text'] for r in json.loads((RESOURCES/'koreanocean-v1-inputs/speechocean.json').read_text())};paths={p.stem:p for p in (RESOURCES/'corpus/speechocean762/WAVE').rglob('*.WAV')}
sources={'xeus':Path('/home/speechtrain/all-encoder-layers-v1/xeus/pooled.npz'),'phoneticxeus':Path('/home/speechtrain/all-encoder-layers-v1/phoneticxeus/pooled.npz'),'xlsr':Path('/home/speechtrain/xlsr-layers-v1/extraction/speechocean-pooled.npz')}
report=[]
for i in [i for i,r in enumerate(rows) if r['split']=='validation'][:3]:
 r=rows[i];rid=r['recording_id'];t=time.monotonic();decoded=work/'smoke.wav';duration=decode(paths[rid],decoded);live=features(decoded,texts[rid]);expected={}
 for e,p in sources.items():
  with np.load(p) as z:
   assert str(z['recording_ids'][i])==rid
   for k in ['baseline','block16' if e=='xlsr' else 'block17']:expected[e+':'+k]=z[k][i]
 with np.load(cache/'features.npz') as z:expected['ipa']=z['ipa'][i]
 actual,_=predict(live);prior,_=predict(expected);diff={d:abs(actual[d]-prior[d]) for d in actual};errors={k:float(np.max(np.abs(live[k]-v))) for k,v in expected.items()}
 row={'recording_id':rid,'duration':duration,'seconds':time.monotonic()-t,'live_scores':actual,'cached_scores':prior,'score_absolute_difference':diff,'feature_max_absolute_difference':errors,'passed':max(diff.values())<1e-4}
 report.append(row);(work/'smoke.json').write_text(json.dumps(report,indent=2));print(json.dumps(row),flush=True)
 assert row['passed'], 'Live/cached score mismatch'
decoded.unlink();print('SMOKE_PASSED',flush=True)
