import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
import sys,itertools,json,hashlib,time,csv,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'xlsr-layers-v1'))
from common import *
from compare import interval
ENCODERS=('xlsr','xeus','phoneticxeus');TARGETS=('accuracy','fluency','prosody');ALPHAS=(.001,.01,.1,1.,10.,100.)

def main(a):
 start=time.monotonic();work=a.work;out=work/'comparison';out.mkdir(exist_ok=True);c=corpus('speechocean');mask=c['train'];train=np.flatnonzero(mask);dev=np.flatnonzero(~mask);y=c['targets'];speakers=np.array([r['speaker_id'] for r in c['rows']]);ids=[r['recording_id'] for r in c['rows']]
 assert (len(train),len(dev))==(2000,500)
 features={};sources={}
 for e in ENCODERS:
  p=a.xlsr_work/'extraction/speechocean-pooled.npz' if e=='xlsr' else work/e/'pooled.npz'
  sources[e]=digest(p)
  with np.load(p) as z:
   assert list(z['recording_ids'])==ids
   features[e]={k:z[k].astype(float) for k in z.files if k not in ('recording_ids','valid_frames')}
  assert all(v.shape==(2500,2048) and np.isfinite(v).all() for v in features[e].values())
 groups=np.unique(speakers[train]);np.random.default_rng(20261202).shuffle(groups);groups=np.array_split(groups,3)
 folds=[(train[~np.isin(speakers[train],g)],train[np.isin(speakers[train],g)]) for g in groups]
 assert all(not set(speakers[t])&set(speakers[v]) for t,v in folds)
 protocol={'version':'all-encoder-layers-v1','manifest':c['manifest_sha256'],'features':sources,'sources':{p.name:digest(p) for p in [Path(__file__),HERE/'PROTOCOL.md',HERE/'extract.py',ROOT/'reproduce/train.py',HERE.parent/'xlsr-layers-v1/common.py',HERE.parent/'xlsr-layers-v1/compare.py']},'fold_speakers':[g.tolist() for g in groups],'alphas':ALPHAS,'selection':'mean training-fold Spearman, MAE, larger alpha; public dev evaluation only'}
 immutable(out/'protocol.json',protocol)
 # Reproduce archived cache controls before any new selections.
 baseline_checks=[]
 for j,d in enumerate(TARGETS):
  base=ROOT/'models/selection-comparison-v1/spearman/speechocean';meta=json.loads((base/(d+'.json')).read_text());blocks=meta['blocks'];alpha=meta['training']['alpha'];x=np.concatenate([c['features'][b] for b in blocks],1);gain=np.concatenate([np.full(c['features'][b].shape[1],np.sqrt(2048/c['features'][b].shape[1])) for b in blocks])
  mean,scale,intercept,coefs=weighted_fit(x[mask],y[mask],np.full(mask.sum(),1/mask.sum()),[alpha],gain)
  pred=((x[dev]-mean)/scale*gain)@coefs[alpha]+intercept
  with np.load(base/(d+'.npz')) as h:delta=float(abs(predict(h,x[dev])-pred).max())
  assert delta<1e-7,delta
  baseline_checks.append({'construct':d,'max_refit_error':delta,**metrics(y[dev,j],pred[:,j])})
 save(out/'archived-baseline.json',baseline_checks)
 calls=0
 def evaluate(spec,ipa):
  nonlocal calls
  label='+'.join(e+':'+k for e,k in spec)+('+ipa' if ipa else '')
  key=hashlib.sha256(label.encode()).hexdigest();jp=out/(key+'.json');npz=out/(key+'.npz')
  if jp.exists():
   r=json.loads(jp.read_text());assert r['label']==label and digest(npz)==r['predictions_sha256']
   with np.load(npz) as z:return r,z['prediction'].copy()
  arrays=[features[e][k] for e,k in spec]+([c['features']['ipa']] if ipa else []);x=np.concatenate(arrays,1);gain=np.concatenate([np.full(v.shape[1],np.sqrt(2048/v.shape[1])) for v in arrays]);cv={alpha:[] for alpha in ALPHAS}
  for t,v in folds:
   mean,scale,intercept,coefs=weighted_fit(x[t],y[t],np.full(len(t),1/len(t)),ALPHAS,gain);z=(x[v]-mean)/scale*gain
   for alpha in ALPHAS:
    pred=z@coefs[alpha]+intercept;cv[alpha].append([metrics(y[v,j],pred[:,j]) for j in range(3)])
  cvmean={alpha:[{'spearman':float(np.mean([s[j]['spearman'] for s in cv[alpha]])),'mae':float(np.mean([s[j]['mae'] for s in cv[alpha]]))} for j in range(3)] for alpha in ALPHAS}
  chosen=[max(ALPHAS,key=lambda alpha:(cvmean[alpha][j]['spearman'],-cvmean[alpha][j]['mae'],alpha)) for j in range(3)]
  mean,scale,intercept,coefs=weighted_fit(x[train],y[train],np.full(len(train),1/len(train)),sorted(set(chosen)),gain);z=(x[dev]-mean)/scale*gain
  pred=np.stack([(z@coefs[chosen[j]]+intercept)[:,j] for j in range(3)],1)
  with npz.open('wb') as f:np.savez(f,prediction=pred)
  r={'label':label,'spec':spec,'ipa':ipa,'alphas':chosen,'cv_selected':[cvmean[chosen[j]][j] for j in range(3)],'cv_grid':cvmean,'predictions_sha256':digest(npz)};save(jp,r);calls+=1
  print(json.dumps({'stage':'ridge','completed_new_fits':calls,'configuration':label,'elapsed_seconds':time.monotonic()-start}),flush=True)
  return r,pred
 shortlist={};stage1=[]
 for e in ENCODERS:
  results=[]
  for layer in features[e]:
   result,_=evaluate([(e,layer)],False);results.append((layer,result))
  shortlist[e]={}
  for j,d in enumerate(TARGETS):
   choices=[(k,r) for k,r in results if k!='baseline']
   layer,r=max(choices,key=lambda kr:(kr[1]['cv_selected'][j]['spearman'],-kr[1]['cv_selected'][j]['mae'],-int(kr[0][5:])))
   shortlist[e][d]=layer
   for k,r in results:stage1.append({'encoder':e,'construct':d,'layer':k,'alpha':r['alphas'][j],**r['cv_selected'][j]})
 save(out/'shortlist.json',{'selection_uses':'training speakers only','layers':shortlist,'scores':stage1})
 rows=[];preds={};incumbents={};candidate_specs=[]
 for j,d in enumerate(TARGETS):
  inc=[('xeus','baseline'),('phoneticxeus','baseline')] if j==0 else [('xlsr','baseline'),('xeus','baseline')]
  _,incumbents[d]=evaluate(inc,j==0)
  for n in range(1,4):
   for encoders in itertools.combinations(ENCODERS,n):
    for ipa in [False,True]:
     final=[(e,'baseline') for e in encoders];_,control=evaluate(final,ipa)
     for layers in itertools.product(*[('baseline',shortlist[e][d]) for e in encoders]):
      spec=list(zip(encoders,layers));r,pred=evaluate(spec,ipa);s=metrics(y[dev,j],pred[:,j]);b=metrics(y[dev,j],control[:,j]);ci=interval(y[dev,j],control[:,j],pred[:,j],speakers[dev])
      row={'construct':d,'configuration':r['label'],'alpha':r['alphas'][j],'spearman':s['spearman'],'mae':s['mae'],'n':len(dev),'speakers':len(set(speakers[dev])),'delta_spearman_vs_matched_final':s['spearman']-b['spearman'],'delta_mae_vs_matched_final':s['mae']-b['mae'],**ci};rows.append(row);preds[(d,r['label'])]=pred[:,j]
  print(json.dumps({'stage':'construct_complete','construct':d,'rows':len(rows)}),flush=True)
 decisions=[]
 for j,d in enumerate(TARGETS):
  best=max((r for r in rows if r['construct']==d),key=lambda r:(r['spearman'],-r['mae']));base=incumbents[d][:,j];m=metrics(y[dev,j],base);ci=interval(y[dev,j],base,preds[(d,best['configuration'])],speakers[dev]);delta=best['spearman']-m['spearman'];dmae=best['mae']-m['mae']
  decisions.append({'construct':d,'best_configuration':best['configuration'],'spearman':best['spearman'],'mae':best['mae'],'incumbent':m,'delta_spearman':delta,'delta_mae':dmae,**ci,'nominate_for_cross_corpus':delta>=.01 and dmae<=.05 and ci['delta_spearman_low']>0})
 save(out/'metrics.json',rows);save(out/'decisions.json',decisions)
 with (out/'metrics.csv').open('w') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 save(out/'complete.json',{'passed':True,'rows':len(rows),'elapsed_seconds':time.monotonic()-start,'private_or_test_data_used':False});print(json.dumps(decisions),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--xlsr-work',type=Path,required=True);a=p.parse_args()
 try:main(a)
 except Exception as e:save(a.work/'sweep-failure.json',{'error':repr(e)});raise
