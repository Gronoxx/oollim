import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import sys,importlib.util,argparse,json,hashlib,fcntl,io,zipfile,time,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'xlsr-layers-v1'))
from common import *
from compare import interval

def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
xmod=module('xlsr_extract',HERE.parent/'xlsr-layers-v1/extract.py')
emod=module('other_extract',HERE.parent/'all-encoder-layers-v1/extract.py')
import torch
from pronunciation.encoders import default_config,XlsrEncoder,XeusEncoder
from pronunciation.phonetic_encoder import PhoneticEncoder,phonetic_config
from pronunciation.audio import read_audio
TARGETS=('accuracy','fluency','prosody');ENCODERS=('xlsr','xeus','phoneticxeus')

def main(a):
 work=a.work;work.mkdir(parents=True,exist_ok=True);guard=(work/'worker.lock').open('a');fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
 torch.set_num_threads(2);start=time.monotonic();c=corpus('speechocean');ids=[r['recording_id'] for r in c['rows']];sources={};features={}
 for e in ENCODERS:
  p=a.xlsr_work/'extraction/speechocean-pooled.npz' if e=='xlsr' else a.source/e/'pooled.npz';sources[e]=digest(p)
  with np.load(p) as z:
   assert list(z['recording_ids'])==ids
   features[e]={k:z[k].copy() for k in z.files if k not in ('recording_ids','valid_frames')}
 decisions=json.loads((a.source/'comparison/decisions.json').read_text());headset={};specs={};speechpred={}
 def matrix(c,feats,spec,ipa):
  return np.concatenate([feats[e][k] for e,k in spec]+([c['features']['ipa']] if ipa else []),1)
 for j,d in enumerate(TARGETS):
  old='xeus:baseline+phoneticxeus:baseline+ipa' if j==0 else 'xlsr:baseline+xeus:baseline'
  new=next(r['best_configuration'] for r in decisions if r['construct']==d)
  for kind,label in [('previous',old),('new',new)]:
   key=hashlib.sha256(label.encode()).hexdigest();meta=json.loads((a.source/'comparison'/(key+'.json')).read_text());spec=meta['spec'];ipa=meta['ipa'];alpha=meta['alphas'][j];x=matrix(c,features,spec,ipa);gain=np.concatenate([np.ones(2048) for _ in spec]+([np.full(17,np.sqrt(2048/17))] if ipa else []));m=c['train']
   mean,scale,intercept,coefs=weighted_fit(x[m],c['targets'][m],np.full(m.sum(),1/m.sum()),[alpha],gain);h=dict(coef=coefs[alpha],intercept=intercept,scaler_mean=mean,scaler_scale=scale,block_gain=gain);pred=predict(h,x[~m])[:,j]
   with np.load(a.source/'comparison'/(key+'.npz')) as z:assert float(abs(pred-z['prediction'][:,j]).max())<1e-7
   headset[d,kind]=h;specs[d,kind]=(spec,ipa);speechpred[d,kind]=pred
   hp=work/(d+'-'+kind+'-head.npz')
   if hp.exists():
    with np.load(hp) as z:
     for k,v in h.items():np.testing.assert_array_equal(z[k],v)
   else:np.savez(hp,**h)
 proto={'version':'layer-transfer-v1','selection_sha256':digest(a.source/'comparison/decisions.json'),'source_features':sources,'manifests':{n:corpus(n)['manifest_sha256'] for n in ['speechocean','korean','aesop']},'sources':{str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),HERE/'PROTOCOL.md',HERE.parent/'xlsr-layers-v1/extract.py',HERE.parent/'all-encoder-layers-v1/extract.py',ROOT/'speech/pronunciation/audio.py',ROOT/'speech/pronunciation/encoders.py',ROOT/'speech/pronunciation/phonetic.py']},'torch':torch.__version__,'device':'cpu','heads':{d+':'+k:digest(work/(d+'-'+k+'-head.npz')) for d,k in headset}}
 immutable(work/'protocol.json',proto);tag=hashlib.sha256(json.dumps(proto,sort_keys=True).encode()).hexdigest();rows=[]
 def report(name,c,preds):
  ix=np.flatnonzero(~c['train']);speakers=np.array([c['rows'][i]['speaker_id'] for i in ix]);y=c['targets'][ix]
  for j,d in enumerate(TARGETS):
   old=preds[d,'previous'];new=preds[d,'new'];bm=metrics(y[:,j],old);nm=metrics(y[:,j],new)
   rows.append({'corpus':name,'construct':d,'n':len(ix),'speakers':len(set(speakers)),'previous_mae':bm['mae'],'new_mae':nm['mae'],'error_reduction_percent':100*(bm['mae']-nm['mae'])/bm['mae'],'previous_spearman':bm['spearman'],'new_spearman':nm['spearman'],**interval(y[:,j],old,new,speakers)})
  save(work/'metrics.json',rows)
 report('speechocean',c,speechpred)
 for name in ['korean','aesop']:
  c=corpus(name);indices=np.flatnonzero(~c['train']);loc=xmod.audio_rows(name,c);archive=zipfile.ZipFile(BASE/'resources/dropbox-download-v3/TS_PRN_en_NA_NA.zip') if name=='korean' else None;feats={}
  for e in ENCODERS:
   cfg=phonetic_config() if e=='phoneticxeus' else default_config(e);cfg.directory=str(BASE/'resources'/('xlsr-300m' if e=='xlsr' else e));model={'xlsr':XlsrEncoder,'xeus':XeusEncoder,'phoneticxeus':PhoneticEncoder}[e](cfg).eval();vectors=[];out=work/name/e;out.mkdir(parents=True,exist_ok=True)
   for step,i in enumerate(indices,1):
    r=c['rows'][i];key=hashlib.sha256((tag+e+r['audio_sha256']).encode()).hexdigest();p=out/(key+'.npz');receipt=p.with_suffix('.json')
    if receipt.exists():
     rec=json.loads(receipt.read_text());assert rec['protocol']==tag and rec['sha256']==digest(p)
     with np.load(p) as z:v={k:z[k].copy() for k in z.files}
    else:
     location=loc[r['recording_id']];data=archive.read(location['member']) if archive else Path(location['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==r['audio_sha256'];wave=read_audio(io.BytesIO(data));assert 400<=len(wave)<=120*16000
     with torch.inference_mode():v,info=xmod.instrument(model,wave,[16,24]) if e=='xlsr' else emod.instrument(model,wave)
     tmp=p.with_suffix('.tmp')
     with tmp.open('wb') as f:np.savez(f,**v)
     tmp.replace(p);save(receipt,{'protocol':tag,'sha256':digest(p),'final_cache_max_error':float(abs(v['baseline']-c['features'][e][i]).max())})
    assert all(x.shape==(2048,) and np.isfinite(x).all() for x in v.values());vectors.append(v)
    if step%10==0 or step==len(indices):
     status={'corpus':name,'encoder':e,'completed':step,'total':len(indices),'elapsed_seconds':time.monotonic()-start};save(work/'status.json',status);print(json.dumps(status),flush=True)
   feats[e]={k:np.stack([v[k] for v in vectors]) for k in vectors[0]};del model
  if archive:archive.close()
  cc=dict(c,features={k:v[indices] for k,v in c['features'].items()});preds={}
  for j,d in enumerate(TARGETS):
   for kind in ['previous','new']:
    spec,ipa=specs[d,kind];preds[d,kind]=predict(headset[d,kind],matrix(cc,feats,spec,ipa))[:,j]
  report(name,c,preds)
 with (work/'metrics.csv').open('w') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 save(work/'complete.json',{'passed':True,'rows':len(rows),'elapsed_seconds':time.monotonic()-start});print('LAYER_TRANSFER_COMPLETE',flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--xlsr-work',type=Path,required=True);a=p.parse_args()
 try:main(a)
 except Exception as e:save(a.work/'failure.json',{'error':repr(e)});raise
