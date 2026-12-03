import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
import sys,json,hashlib,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE.parent/'xlsr-layers-v1'))
from common import *
from reproduce.train import ALPHAS,HISTORICAL_ALPHAS
BASEWORK=Path('/home/speechtrain');FW=BASEWORK/'family-layer-v1';TW=BASEWORK/'layer-transfer-v1';SW=BASEWORK/'all-encoder-layers-v1';XW=BASEWORK/'xlsr-layers-v1'
CHOICES={'accuracy':('koreanocean',['speechocean','korean'],['xeus:baseline','xlsr:block16','phoneticxeus:block17','ipa']),'fluency':('aesopocean',['speechocean','aesop'],['xeus:block17','xlsr:block16'])}

def load_features():
 cs={n:corpus(n) for n in ['speechocean','korean','aesop']};fp=json.loads((FW/'protocol.json').read_text());tp=json.loads((TW/'protocol.json').read_text());tags=[hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest() for p in [fp,tp]];features={}
 for n,c in cs.items():
  features[n]={'ipa':c['features']['ipa']}
  for e in ['xeus','xlsr','phoneticxeus']:
   keys=['baseline']+(['block16'] if e=='xlsr' else ['block17'])
   if n=='speechocean':
    p=XW/'extraction/speechocean-pooled.npz' if e=='xlsr' else SW/e/'pooled.npz';assert digest(p)==tp['source_features'][e]
    with np.load(p) as z:
     assert list(z['recording_ids'])==[r['recording_id'] for r in c['rows']]
     for k in keys:features[n][e+':'+k]=z[k].copy()
   else:
    values=[]
    for r in c['rows']:
     tag=tags[1] if r['split']=='validation' else tags[0];key=hashlib.sha256((tag+e+r['audio_sha256']).encode()).hexdigest();p=(TW/n/e if r['split']=='validation' else FW/'features'/n/e)/(key+'.npz');rec=json.loads(p.with_suffix('.json').read_text());assert rec['protocol']==tag and rec['sha256']==digest(p)
     with np.load(p) as z:values.append({k:z[k].copy() for k in keys})
    for k in keys:features[n][e+':'+k]=np.stack([v[k] for v in values])
 return cs,features

def main(out):
 out.mkdir(parents=True,exist_ok=True);cs,features=load_features();results=[]
 immutable(out/'training-protocol.json',{'version':'layer-leaders-v3','source':digest(__file__),'family_cache_protocol':digest(FW/'protocol.json'),'selection':'same included-corpus development Spearman recipe as v2; accuracy1G-S; fluency3RB-C','private_used':False})
 for j,d in [(0,'accuracy'),(1,'fluency')]:
  family,names,blocks=CHOICES[d];raw={n:np.concatenate([f[b] for b in blocks],1) for n,f in features.items()};x=np.concatenate([raw[n][cs[n]['train']] for n in names]);y=np.concatenate([cs[n]['targets'][cs[n]['train']] for n in names]);w=np.concatenate([np.full(cs[n]['train'].sum(),1/len(names)/cs[n]['train'].sum()) for n in names]);basegain=np.concatenate([np.full(features[names[0]][b].shape[1],np.sqrt(2048/features[names[0]][b].shape[1])) for b in blocks]);candidates=[];paths={}
  def fit(alphas,ratio):
   gain=basegain.copy()
   if ratio!=1:gain[:2048]*=ratio**.25;gain[2048:]*=ratio**-.25
   mean,scale,intercept,coefs=weighted_fit(x,y,w,alphas,gain)
   for alpha,coef in coefs.items():
    pred={n:((raw[n][~c['train']]-mean)/scale*gain)@coef+intercept for n,c in cs.items()};scores=[metrics(cs[n]['targets'][~cs[n]['train'],j],pred[n][:,j]) for n in names];r={'alpha':alpha,'ratio':ratio,'spearman':float(np.mean([s['spearman'] for s in scores])),'mae':float(np.mean([s['mae'] for s in scores]))};candidates.append(r);paths[alpha,ratio]=(dict(coef=coef,intercept=intercept,scaler_mean=mean,scaler_scale=scale,block_gain=gain),pred)
  def choose(rows):return max(rows,key=lambda r:(r['spearman'],-r['mae'],r['ratio']==1,r['alpha']))
  if d=='accuracy':fit(ALPHAS,1);best=choose(candidates)
  else:
   wide=sorted(set([float(10**v) for v in np.arange(-6,3.01,.5)]+ALPHAS+HISTORICAL_ALPHAS));fit(wide,1);center=choose(candidates)['alpha'];fine=set(float(v) for v in center*np.logspace(-.5,.5,9));fit(sorted(fine-set(wide)),1);refined=choose(candidates)
   for ratio in [.25,4.]:fit(wide,ratio)
   best=choose([r for r in candidates if r['alpha'] in wide]+[refined])
  h,pred=paths[best['alpha'],best['ratio']];p=out/(d+'.npz');np.savez(p,**h);save(p.with_suffix('.json'),{'version':'layer-leaders-v3','construct':d,'family':family,'selection':'spearman' if d=='accuracy' else 'banded_3ratio_spearman','blocks':blocks,'selected':best,'checkpoint_sha256':digest(p)});save(out/(d+'-selection.json'),candidates)
  np.savez(out/(d+'-public-dev.npz'),**{n:pred[n][:,j] for n in cs})
  for n,c in cs.items():results.append({'construct':d,'family':family,'corpus':n,**metrics(c['targets'][~c['train'],j],pred[n][:,j])})
  print(d,best,flush=True)
 save(out/'metrics.json',results);print('TRAINING_COMPLETE',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
