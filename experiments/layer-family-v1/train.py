"""Public-only matched layer-family refits; immutable protocol, resumable groups."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='4'
import sys,json,argparse,itertools,fcntl,time,importlib.util
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/xlsr-layers-v1'))
from common import immutable
from reproduce import train as t
spec=importlib.util.spec_from_file_location('layer_inputs',ROOT/'experiments/api-layer-v3/train.py');inputs=importlib.util.module_from_spec(spec);spec.loader.exec_module(inputs)
METHODS={'1G-S':'spearman','1G-AMAE':'damae','5G-AMAE':'historical_grid_damae','3RB-C':'banded_3ratio_spearman','3RB-A':'banded_3ratio_accuracy_mae'}
BLOCKS={'accuracy':['xeus:baseline','xlsr:block16','phoneticxeus:block17','ipa'],'fluency':['xeus:block17','xlsr:block16']}
WIDE=sorted(set([float(10**v) for v in np.arange(-6,3.01,.5)]+t.ALPHAS+t.HISTORICAL_ALPHAS))
def choose(rows,rule,j):
 k=j if rule=='spearman' else 0
 if rule=='spearman':return max(rows,key=lambda r:(r['metrics'][k]['spearman'],-r['metrics'][k]['mae'],r['ratio']==1,r['alpha']))
 return min(rows,key=lambda r:(r['metrics'][0]['mae'],r['ratio']!=1,-r['alpha']))
def run(out):
 out.mkdir(parents=True,exist_ok=True);lock=(out/'worker.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 cs,features=inputs.load_features()
 for a,b in itertools.combinations(cs,2):assert not {r['audio_sha256'] for r in cs[a]['rows']} & {r['audio_sha256'] for r in cs[b]['rows']}
 protocol={'version':'layer-family-comparison-v1','code_sha256':t.digest(__file__),'input_loader_sha256':t.digest(inputs.__file__),'inputs':{n:c['manifest_sha256'] for n,c in cs.items()},'methods':METHODS,'blocks':BLOCKS,'whole_order_grid':t.ALPHAS,'five_grid_normalized':t.HISTORICAL_ALPHAS,'banded_wide':WIDE,'ratios':[.25,1,4],'accuracy_banded':'refined scalar ridge, matching original 3RB accuracy recipe','private_used':False}
 immutable(out/'protocol.json',protocol);allrows=[]
 for family,names in t.FAMILIES.items():
  for j,d in enumerate(('accuracy','fluency')):
   receipt=out/'completed'/(family+'-'+d+'.json')
   if receipt.exists():
    done=json.loads(receipt.read_text());assert all(t.digest(out/p)==sha for p,sha in done['files'].items());allrows.extend(done['metrics']);continue
   started=time.monotonic();print(f'Fitting {family} / {d}',flush=True);t.save(out/'status.json',{'state':'fitting','family':family,'construct':d,'completed_groups':len(list((out/'completed').glob('*.json'))),'total_groups':14})
   blocks=BLOCKS[d];raw={n:np.concatenate([features[n][b] for b in blocks],1) for n in cs};x=np.concatenate([raw[n][cs[n]['train']] for n in names]);y=np.concatenate([cs[n]['targets'][cs[n]['train']] for n in names]);w=np.concatenate([np.full(cs[n]['train'].sum(),1/len(names)/cs[n]['train'].sum()) for n in names]);gain0=np.concatenate([np.full(features[names[0]][b].shape[1],np.sqrt(2048/features[names[0]][b].shape[1])) for b in blocks]);candidates=[];heads={}
   def fit(alphas,ratio):
    gain=gain0.copy();gain[:2048]*=ratio**.25;gain[2048:]*=ratio**-.25
    mean,scale,intercept,coefs=t.weighted_fit(x,y,w,alphas,gain)
    for alpha,coef in coefs.items():
     pred={n:((raw[n][~c['train']]-mean)/scale*gain)@coef+intercept for n,c in cs.items()};scores=[]
     for k in range(3):
      values=[t.metrics(cs[n]['targets'][~cs[n]['train'],k],pred[n][:,k]) for n in names];assert all(v['spearman'] is not None for v in values)
      scores.append({metric:float(np.mean([v[metric] for v in values])) for metric in ('spearman','mae')})
     candidates.append({'alpha':alpha,'ratio':ratio,'metrics':scores});heads[alpha,ratio]=(dict(coef=coef,intercept=intercept,scaler_mean=mean,scaler_scale=scale,block_gain=gain),pred)
   fit(WIDE,1);best={}
   for name,grid,rule in [('1G-S',t.ALPHAS,'spearman'),('1G-AMAE',t.ALPHAS,'accuracy_mae'),('5G-AMAE',t.HISTORICAL_ALPHAS,'accuracy_mae')]:best[name]=choose([r for r in candidates if r['alpha'] in grid],rule,j)
   centers={rule:choose(candidates,rule,j)['alpha'] for rule in ('spearman','accuracy_mae')};fine=set(v for center in centers.values() for v in center*np.logspace(-.5,.5,9));fit(sorted(fine-set(WIDE)),1)
   refined={rule:choose([r for r in candidates if r['alpha'] in set(WIDE)|set(centers[rule]*np.logspace(-.5,.5,9))],rule,j) for rule in centers}
   if d=='fluency':
    for ratio in (.25,4):fit(WIDE,ratio)
   for method,rule in [('3RB-C','spearman'),('3RB-A','accuracy_mae')]:best[method]=choose([r for r in candidates if r['alpha'] in WIDE]+[refined[rule]],rule,j) if d=='fluency' else refined[rule]
   artifacts={};rows=[]
   for method,selected in best.items():
    head,pred=heads[selected['alpha'],selected['ratio']];p=out/'new'/method/family/(d+'.npz');p.parent.mkdir(parents=True,exist_ok=True);np.savez(p,**head)
    meta=json.loads((ROOT/'configs/extractor.json').read_text());meta.update(version='layer-family-comparison-v1',model_version='layer-family-v1__'+method+'__'+family+'__'+d,family=family,construct=d,selection=METHODS[method],method=method,blocks=blocks,representation_layers={b.split(':')[0]:b.split(':')[1] for b in blocks if ':' in b},selected=selected,checkpoint_sha256=t.digest(p),protocol_sha256=t.digest(out/'protocol.json'),target_scale='0..10 endpoint-mapped corpus labels');t.save(p.with_suffix('.json'),meta)
    for f in (p,p.with_suffix('.json')):artifacts[str(f.relative_to(out))]=t.digest(f)
    for n,c in cs.items():rows.append({'family':family,'method':method,'construct':d,'corpus':n,**t.metrics(c['targets'][~c['train'],j],pred[n][:,j])})
   t.save(out/'candidates'/(family+'-'+d+'.json'),candidates);t.save(receipt,{'files':artifacts,'metrics':rows,'seconds':time.monotonic()-started});allrows.extend(rows);t.save(out/'metrics.json',allrows);print(f'Completed {family} / {d}: {time.monotonic()-started:.0f}s',flush=True)
 t.save(out/'metrics.json',allrows);t.save(out/'status.json',{'state':'completed','heads':70,'groups':14});print('TRAINING_COMPLETE',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
