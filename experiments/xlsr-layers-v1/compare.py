import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
import argparse,csv,json,time
from pathlib import Path
from common import *
from scipy.stats import spearmanr


def interval(y,base,candidate,speakers):
 rng=np.random.default_rng(20261201);groups=[np.flatnonzero(speakers==s) for s in np.unique(speakers)];values=[]
 for _ in range(2000):
  ix=np.concatenate([groups[k] for k in rng.integers(len(groups),size=len(groups))])
  if np.ptp(y[ix])==0 or np.ptp(base[ix])==0 or np.ptp(candidate[ix])==0:continue
  values.append((spearmanr(y[ix],candidate[ix]).statistic-spearmanr(y[ix],base[ix]).statistic,float(np.mean(abs(y[ix]-candidate[ix]))-np.mean(abs(y[ix]-base[ix])))))
 assert len(values)>=1900
 q=np.quantile(values,[.025,.975],axis=0)
 return {'delta_spearman_low':float(q[0,0]),'delta_spearman_high':float(q[1,0]),'delta_mae_low':float(q[0,1]),'delta_mae_high':float(q[1,1]),'bootstrap_valid':len(values)}


def rows_for(name,c,ids,features,heads):
 lookup={r['recording_id']:i for i,r in enumerate(c['rows'])};ix=np.array([lookup[s] for s in ids]);assert all(c['rows'][i]['split']=='validation' for i in ix)
 speakers=np.array([c['rows'][i]['speaker_id'] for i in ix]);y=c['targets'][ix];predictions={}
 for k,h in heads.items():predictions[k]=predict(h,np.concatenate([c['features']['xeus'][ix],features[k]],1))
 rows=[]
 for k,pred in predictions.items():
  for j,d in [(1,'fluency'),(2,'prosody')]:
   base=predictions['baseline'][:,j];s=metrics(y[:,j],pred[:,j]);b=metrics(y[:,j],base)
   ci=interval(y[:,j],base,pred[:,j],speakers) if k!='baseline' else dict(delta_spearman_low=0.,delta_spearman_high=0.,delta_mae_low=0.,delta_mae_high=0.,bootstrap_valid=2000)
   rows.append(dict(corpus=name,construct=d,layer=k,n=s['n'],speakers=len(np.unique(speakers)),coverage=1.,failures=0,spearman=s['spearman'],mae=s['mae'],delta_spearman=s['spearman']-b['spearman'],delta_mae=s['mae']-b['mae'],**ci))
 return rows,predictions


def main(a):
 work=a.work;out=work/'comparison';out.mkdir(exist_ok=True);start=time.monotonic();rows=[];heads={}
 if not a.cross:
  c=corpus('speechocean');m=c['train'];ids=[r['recording_id'] for r in c['rows']]
  with np.load(work/'extraction/speechocean-pooled.npz') as z:
   assert list(z['recording_ids'])==ids
   features={k:z[k].copy() for k in ['baseline']+['block'+str(n) for n in LAYERS]}
  for k,v in features.items():
   heads[k]=fit(np.concatenate([c['features']['xeus'],v],1),c['targets'],m);np.savez(out/(k+'-head.npz'),**heads[k])
  rows,preds=rows_for('speechocean',c,list(np.array(ids)[~m]),{k:v[~m] for k,v in features.items()},heads)
  old=json.loads((work/'baseline.json').read_text())['metrics']
  for r in rows:
   if r['layer']=='baseline':
    original=next(s for s in old if s['construct']==r['construct']);assert abs(r['spearman']-original['spearman'])<1e-4 and abs(r['mae']-original['mae'])<1e-4,(r,original)
  nominated={}
  for d in TARGETS:
   eligible=[r for r in rows if r['construct']==d and r['layer']!='baseline' and r['delta_spearman']>=.01 and r['delta_mae']<=.05 and r['delta_spearman_low']>0]
   if eligible:nominated[d]=max(eligible,key=lambda r:(r['spearman'],-r['mae'],-int(r['layer'][5:])))['layer']
  save(out/'decision.json',dict(nominated=nominated,rule='delta rho>=.01; MAE increase<=.05; exploratory paired lower bound>0; full coverage',status='cross-corpus required' if nominated else 'keep baseline',private_or_test_data_used=False))
  with (out/'development-predictions.npz').open('wb') as f:np.savez(f,**preds)
 else:
  decision=json.loads((out/'decision.json').read_text());nominated=decision['nominated']
  if not nominated:return
  for k in {'baseline',*nominated.values()}:
   with np.load(out/(k+'-head.npz')) as z:heads[k]={n:z[n].copy() for n in z.files}
  for name in ['korean','aesop']:
   c=corpus(name)
   with np.load(work/'extraction'/(name+'-pooled.npz')) as z:
    ids=list(z['recording_ids']);assert set(ids)=={r['recording_id'] for r in c['rows'] if r['split']=='validation'}
    features={k:z[k].copy() for k in heads}
   rr,_=rows_for(name,c,ids,features,heads);rows.extend(r for r in rr if r['layer']=='baseline' or nominated.get(r['construct'])==r['layer'])
  regressions=[r for r in rows if r['layer']!='baseline' and (r['delta_spearman']<-.01 or r['delta_mae']>.05)]
  decision['cross_corpus_status']='defer: regression guardrail triggered' if regressions else 'nominate for separately locked evaluation';decision['cross_corpus_mode']='fixed SpeechOcean head transfer; no refitting';decision['regressions']=regressions;save(out/'decision.json',decision)
 stem='cross-corpus' if a.cross else 'metrics';save(out/(stem+'.json'),rows)
 with (out/(stem+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 save(out/(stem+'-runtime.json'),{'fitting_and_bootstrap_seconds':time.monotonic()-start})
 lines=['# XLS-R layer development ablation','', 'Public development only; paired speaker intervals are exploratory. Raw scores; MAE on 0–10.','', '| Corpus | Construct | Layer | N | Speakers | Spearman | Δ rho | MAE | Δ rho 95% interval |','|---|---|---|---:|---:|---:|---:|---:|---|']
 for r in rows:lines.append(f"| {r['corpus']} | {r['construct']} | {r['layer']} | {r['n']} | {r['speakers']} | {r['spearman']:.5f} | {r['delta_spearman']:+.5f} | {r['mae']:.5f} | [{r['delta_spearman_low']:+.5f}, {r['delta_spearman_high']:+.5f}] |")
 (out/(stem+'.md')).write_text('\n'.join(lines)+'\n');print(json.dumps(json.loads((out/'decision.json').read_text())),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--cross',action='store_true');main(p.parse_args())
