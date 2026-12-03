import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
import argparse,time,json
from pathlib import Path
from common import *
p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);args=p.parse_args();work=args.work;work.mkdir(parents=True,exist_ok=True)
c=corpus('speechocean');m=c['train'];assert (int(m.sum()),int((~m).sum()))==(2000,500)
x=np.concatenate([c['features'][k] for k in ('xeus','xlsr')],1)
start=time.monotonic();h=fit(x,c['targets'],m);pred=predict(h,x[~m]);report=[]
archive=json.loads((ROOT/'results/seven-families-v1.json').read_text())
for j,d in enumerate(('accuracy','fluency','prosody')):
 if d not in TARGETS:continue
 base=ROOT/'models/selection-comparison-v1/spearman/speechocean'
 meta=json.loads((base/(d+'.json')).read_text());assert meta['training']['alpha']==1 and meta['blocks']==['xeus','xlsr']
 with np.load(base/(d+'.npz')) as z:old=predict(z,x[~m])[:,j]
 delta=float(abs(old-pred[:,j]).max());assert delta<1e-7,delta
 score=metrics(c['targets'][~m,j],pred[:,j]);row=next(r for r in archive if r['family']=='speechocean' and r['construct']==d and r['evaluation_corpus']=='speechocean')
 assert abs(score['spearman']-row['spearman'])<1e-7 and abs(score['mae']-row['mae'])<1e-7,(score,row)
 report.append(dict(construct=d,**score,refit_prediction_max_error=delta))
np.savez(work/'archived-refit.npz',**h)
save(work/'baseline.json',dict(passed=True,manifest_sha256=c['manifest_sha256'],train_n=int(m.sum()),dev_n=int((~m).sum()),train_speakers=len({r['speaker_id'] for r in c['rows'] if r['split']=='train'}),dev_speakers=len({r['speaker_id'] for r in c['rows'] if r['split']=='validation'}),metrics=report,fit_seconds=time.monotonic()-start))
print(json.dumps(report),flush=True)
