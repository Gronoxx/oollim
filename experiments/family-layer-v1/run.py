import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import sys,importlib.util,hashlib,json,time,fcntl,zipfile,io,argparse,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transfer',HERE.parent/'layer-transfer-v1/run.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
from common import *
from reproduce.train import FAMILIES,ALPHAS
from compare import interval
import torch
NAMES=('speechocean','korean','aesop');ENCODERS=t.ENCODERS;TARGETS=t.TARGETS

def main(a):
 w=a.work;w.mkdir(parents=True,exist_ok=True);lock=(w/'worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);start=time.monotonic();torch.set_num_threads(2)
 corpora={n:corpus(n) for n in NAMES};decisions=json.loads((a.source/'comparison/decisions.json').read_text());needed={'xlsr':['baseline','block16'],'xeus':['baseline','block17'],'phoneticxeus':['baseline','block15','block17']}
 oldproto=json.loads((a.transfer/'protocol.json').read_text());oldtag=hashlib.sha256(json.dumps(oldproto,sort_keys=True).encode()).hexdigest()
 sources=[Path(__file__),HERE/'PROTOCOL.md',HERE.parent/'layer-transfer-v1/run.py',HERE.parent/'all-encoder-layers-v1/extract.py',HERE.parent/'xlsr-layers-v1/extract.py',HERE.parent/'xlsr-layers-v1/common.py',HERE.parent/'xlsr-layers-v1/compare.py',ROOT/'reproduce/train.py']+list((ROOT/'speech/pronunciation').glob('*.py'))
 proto={'version':'family-layer-v1','manifests':{n:c['manifest_sha256'] for n,c in corpora.items()},'sources':{str(p.relative_to(ROOT)):digest(p) for p in sources},'decisions':decisions,'transfer_protocol':digest(a.transfer/'protocol.json'),'models':{e:(t.phonetic_config() if e=='phoneticxeus' else t.default_config(e)).__dict__ for e in ENCODERS}}
 immutable(w/'protocol.json',proto);tag=hashlib.sha256(json.dumps(proto,sort_keys=True).encode()).hexdigest();features={}
 for name,c in corpora.items():
  features[name]={};locations=t.xmod.audio_rows(name,c);archive=zipfile.ZipFile(BASE/'resources/dropbox-download-v3/TS_PRN_en_NA_NA.zip') if name=='korean' else None
  for e in ENCODERS:
   if name=='speechocean':
    p=a.xlsr_work/'extraction/speechocean-pooled.npz' if e=='xlsr' else a.source/e/'pooled.npz'
    with np.load(p) as z:
     assert list(z['recording_ids'])==[r['recording_id'] for r in c['rows']]
     features[name][e]={k:z[k].copy() for k in needed[e]}
    continue
   out=w/'features'/name/e;out.mkdir(parents=True,exist_ok=True);model=None;allv=[]
   for step,r in enumerate(c['rows'],1):
    key=hashlib.sha256((tag+e+r['audio_sha256']).encode()).hexdigest();p=out/(key+'.npz');rp=p.with_suffix('.json')
    if r['split']=='validation':
     oldkey=hashlib.sha256((oldtag+e+r['audio_sha256']).encode()).hexdigest();p=a.transfer/name/e/(oldkey+'.npz');rec=json.loads(p.with_suffix('.json').read_text());assert rec['protocol']==oldtag and rec['sha256']==digest(p)
     with np.load(p) as z:v={k:z[k].copy() for k in needed[e]}
    elif rp.exists():
     rec=json.loads(rp.read_text());assert rec['protocol']==tag and rec['sha256']==digest(p)
     with np.load(p) as z:v={k:z[k].copy() for k in needed[e]}
    else:
     if model is None:
      cfg=t.phonetic_config() if e=='phoneticxeus' else t.default_config(e);cfg.directory=str(BASE/'resources'/('xlsr-300m' if e=='xlsr' else e));model={'xlsr':t.XlsrEncoder,'xeus':t.XeusEncoder,'phoneticxeus':t.PhoneticEncoder}[e](cfg).eval()
     loc=locations[r['recording_id']];data=archive.read(loc['member']) if archive else Path(loc['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==r['audio_sha256'];wave=t.read_audio(io.BytesIO(data));assert 400<=len(wave)<=120*16000
     with torch.inference_mode():v,_=t.xmod.instrument(model,wave,[16]) if e=='xlsr' else t.emod.instrument(model,wave)
     v={k:v[k] for k in needed[e]};tmp=p.with_suffix('.tmp')
     with tmp.open('wb') as f:np.savez(f,**v)
     tmp.replace(p);save(rp,{'protocol':tag,'sha256':digest(p)})
    assert all(x.shape==(2048,) and np.isfinite(x).all() for x in v.values());allv.append(v)
    if step%25==0 or step==len(c['rows']):
     status={'stage':'extract','corpus':name,'encoder':e,'completed':step,'total':len(c['rows']),'elapsed_seconds':time.monotonic()-start};save(w/'status.json',status);print(json.dumps(status),flush=True)
   features[name][e]={k:np.stack([v[k] for v in allv]) for k in needed[e]};del model
  if archive:archive.close()
 # Freeze namespaced speaker folds within original training sets.
 folds={}
 for name,c in corpora.items():
  speakers=np.array([r['speaker_id'] for r in c['rows']]);ids=np.flatnonzero(c['train']);groups=np.unique(speakers[ids]);np.random.default_rng(20261202).shuffle(groups)
  folds[name]=[(ids[~np.isin(speakers[ids],g)],ids[np.isin(speakers[ids],g)]) for g in np.array_split(groups,3)]
  assert all(not set(speakers[tr])&set(speakers[va]) for tr,va in folds[name])
 save(w/'folds.json',{n:[{'train':tr.tolist(),'validation':va.tolist()} for tr,va in fs] for n,fs in folds.items()})
 rows=[];headroot=w/'heads';headroot.mkdir(exist_ok=True)
 for family,names in FAMILIES.items():
  for j,d in enumerate(TARGETS):
   labels={'previous':'xeus:baseline+phoneticxeus:baseline+ipa' if j==0 else 'xlsr:baseline+xeus:baseline','new':next(r['best_configuration'] for r in decisions if r['construct']==d)};predictions={}
   for kind,label in labels.items():
    pieces=label.split('+');ipa=pieces[-1]=='ipa';blocks=[p.split(':') for p in pieces if p!='ipa'];raw={n:np.concatenate([features[n][e][k] for e,k in blocks]+([c['features']['ipa']] if ipa else []),1) for n,c in corpora.items()};gain=np.r_[np.ones(2048*len(blocks)),np.full(17,np.sqrt(2048/17))] if ipa else np.ones(2048*len(blocks));hp=headroot/(family+'-'+d+'-'+kind+'.npz');mp=hp.with_suffix('.json')
    def fitsets(sets,alphas):
     xx=np.concatenate([raw[n][sets[n]] for n in names]);yy=np.concatenate([corpora[n]['targets'][sets[n],j] for n in names]);weights=np.concatenate([np.full(len(sets[n]),1/len(names)/len(sets[n])) for n in names]);return weighted_fit(xx,yy,weights,alphas,gain)
    if mp.exists():
     meta=json.loads(mp.read_text());assert meta['protocol']==tag and meta['sha256']==digest(hp)
     with np.load(hp) as z:h={k:z[k].copy() for k in z.files}
    else:
     cv={alpha:[] for alpha in ALPHAS}
     for fold in range(3):
      mean,scale,intercept,coefs=fitsets({n:folds[n][fold][0] for n in names},ALPHAS)
      for n in names:
       ix=folds[n][fold][1];z=(raw[n][ix]-mean)/scale*gain
       for alpha in ALPHAS:cv[alpha].append(metrics(corpora[n]['targets'][ix,j],(z@coefs[alpha]+intercept)[:,0]))
     alpha=max(ALPHAS,key=lambda a:(np.mean([r['spearman'] for r in cv[a]]),-np.mean([r['mae'] for r in cv[a]]),a));mean,scale,intercept,coefs=fitsets({n:np.flatnonzero(corpora[n]['train']) for n in names},[alpha]);h={'coef':coefs[alpha],'intercept':intercept,'scaler_mean':mean,'scaler_scale':scale,'block_gain':gain};np.savez(hp,**h);save(mp,{'protocol':tag,'sha256':digest(hp),'alpha':alpha,'label':label,'cv':cv})
    predictions[kind]={n:predict(h,raw[n][~c['train']])[:,0] for n,c in corpora.items()};print(json.dumps({'stage':'head_complete','family':family,'construct':d,'kind':kind,'elapsed_seconds':time.monotonic()-start}),flush=True)
   for n,c in corpora.items():
    ix=np.flatnonzero(~c['train']);y=c['targets'][ix,j];old=predictions['previous'][n];new=predictions['new'][n];bm=metrics(y,old);nm=metrics(y,new);speakers=np.array([c['rows'][i]['speaker_id'] for i in ix]);rows.append({'family':family,'evaluation_corpus':n,'included_in_training':n in names,'construct':d,'n':len(ix),'previous_mae':bm['mae'],'new_mae':nm['mae'],'error_reduction_percent':100*(bm['mae']-nm['mae'])/bm['mae'],'previous_spearman':bm['spearman'],'new_spearman':nm['spearman'],**interval(y,old,new,speakers)})
   save(w/'metrics.json',rows)
 with (w/'metrics.csv').open('w') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 assert len(rows)==63
 save(w/'complete.json',{'passed':True,'comparisons':63,'heads':42,'elapsed_seconds':time.monotonic()-start});print('FAMILY_LAYER_COMPLETE',flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--transfer',type=Path,required=True);p.add_argument('--xlsr-work',type=Path,required=True);a=p.parse_args()
 try:main(a)
 except Exception as e:save(a.work/'failure.json',{'error':repr(e)});raise
