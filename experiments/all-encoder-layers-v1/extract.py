import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import sys,json,time,hashlib,fcntl,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'xlsr-layers-v1'))
from common import *
sys.path.insert(0,str(BASE/"resources/source/wanchichen-espnet-5b52d57"))
import torch
from pronunciation.encoders import default_config,XeusEncoder
from pronunciation.phonetic_encoder import PhoneticEncoder,phonetic_config
from pronunciation.audio import read_audio,batch_audio
from pronunciation.scoring import masked_pool
LAYERS=(6,10,11,13,15,17,19)

def pooled(frames):
 return torch.cat((frames.mean(0),torch.sqrt(frames.var(0,unbiased=False)+1e-5))).detach().float().cpu().numpy()

def instrument(model,wave):
 enc=model.encoder if isinstance(model,XeusEncoder) else model.recognizer.model.encoder
 assert len(enc.encoders)==19
 captured={};hooks=[]
 for k in LAYERS:
  def hook(module,args,out,k=k):
   value=out[0]
   if isinstance(value,tuple):value=value[0]
   captured[k]=value.detach().clone()
  hooks.append(enc.encoders[k-1].register_forward_hook(hook))
 try:
  frames=model.encode_one(wave)
  n=len(frames);v={'baseline':pooled(frames)}
  for k,t in captured.items():
   assert t.ndim==3 and t.shape[0]==1 and t.shape[1]==n and t.shape[2]==1024,(k,t.shape,n)
   v['block'+str(k)]=pooled(t[0,:n])
  assert len(v)==8 and all(x.shape==(2048,) and np.isfinite(x).all() for x in v.values())
  return v,n
 finally:
  for h in hooks:h.remove()

def main(a):
 work=a.work;out=work/a.encoder;out.mkdir(parents=True,exist_ok=True)
 lock=(out/'worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 c=corpus('speechocean');torch.set_num_threads(2)
 device='cuda' if torch.cuda.is_available() else 'cpu'
 if device=='cuda':torch.cuda.set_per_process_memory_fraction(.4);torch.cuda.reset_peak_memory_stats()
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 cfg=default_config('xeus') if a.encoder=='xeus' else phonetic_config()
 cfg.directory=str(BASE/'resources'/a.encoder)
 model=(XeusEncoder(cfg) if a.encoder=='xeus' else PhoneticEncoder(cfg)).eval().to(device)
 proto={'version':'all-encoder-layers-v1','encoder':cfg.__dict__,'layers':LAYERS,'manifest':c['manifest_sha256'],'torch':torch.__version__,'device':device,'source':{str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),HERE/'PROTOCOL.md',ROOT/'speech/pronunciation/encoders.py',ROOT/'speech/pronunciation/phonetic.py',ROOT/'speech/pronunciation/phonetic_encoder.py',ROOT/'speech/pronunciation/audio.py',ROOT/'speech/pronunciation/scoring.py',HERE.parent/'xlsr-layers-v1/common.py']}}
 immutable(out/'protocol.json',proto);tag=hashlib.sha256(json.dumps(proto,sort_keys=True).encode()).hexdigest()
 paths={p.stem:p for p in (BASE/'resources/corpus/speechocean762/WAVE').rglob('*.WAV')}
 ix=[0,int(np.flatnonzero(~c['train'])[0]),len(c['rows'])-1] if a.smoke else list(range(len(c['rows'])))
 collected=[];checks=[];start=time.monotonic()
 meta=json.loads((ROOT/'models/selection-comparison-v1/spearman/speechocean/accuracy.json').read_text())
 with np.load(ROOT/'models/selection-comparison-v1/spearman/speechocean/accuracy.npz') as z:head={k:z[k].copy() for k in z.files}
 for step,i in enumerate(ix,1):
  r=c['rows'][i];key=hashlib.sha256((tag+r['recording_id']+r['audio_sha256']).encode()).hexdigest();p=out/(key+'.npz');receipt=p.with_suffix('.json')
  if not a.smoke and receipt.exists():
   rec=json.loads(receipt.read_text());assert rec['protocol']==tag and digest(p)==rec['sha256']
   with np.load(p) as z:v={k:z[k].copy() for k in z.files}
   assert set(v)=={'baseline',*('block'+str(k) for k in LAYERS)} and rec['valid_frames']>0
   assert all(x.shape==(2048,) and np.isfinite(x).all() for x in v.values())
  else:
   path=paths[r['recording_id']];assert digest(path)==r['audio_sha256'];wave=read_audio(path).to(device);assert 400<=len(wave)<=120*16000
   with (BASE/'resources/gpu-training.lock').open('a') as gpu:
    fcntl.flock(gpu,fcntl.LOCK_EX);began=time.monotonic()
    with torch.inference_mode():
     v,n=instrument(model,wave)
     if a.smoke:
      plain=model(batch_audio([wave]));plain.validate();original=masked_pool(plain)[0].cpu().numpy()
      np.testing.assert_allclose(v['baseline'],original,atol=1e-6,rtol=0)
      np.testing.assert_allclose(v['baseline'],c['features'][a.encoder][i],atol=1e-3,rtol=1e-5)
      x0=np.concatenate([c['features'][b][i] for b in meta['blocks']])[None]
      x1=np.concatenate([v['baseline'] if b==a.encoder else c['features'][b][i] for b in meta['blocks']])[None]
      delta=float(abs(predict(head,x0)-predict(head,x1)).max());assert delta<=1e-4,delta
      half=wave[:max(800,len(wave)//2)];batch=model(batch_audio([wave,half]));batch.validate();solo=model(batch_audio([half]))
      torch.testing.assert_close(masked_pool(batch)[0],masked_pool(plain)[0],atol=1e-6,rtol=0)
      torch.testing.assert_close(masked_pool(batch)[1],masked_pool(solo)[0],atol=1e-6,rtol=0)
      checks.append({'row':i,'valid_frames':n,'max_feature_error':float(abs(v['baseline']-c['features'][a.encoder][i]).max()),'max_score_error':delta})
    if device=='cuda':torch.cuda.synchronize()
    active=time.monotonic()-began;fcntl.flock(gpu,fcntl.LOCK_UN)
   if device=='cuda':time.sleep(active)
   if not a.smoke:
    temp=p.with_suffix('.tmp')
    with temp.open('wb') as f:np.savez(f,**v)
    temp.replace(p);save(receipt,{'protocol':tag,'sha256':digest(p),'audio_sha256':r['audio_sha256'],'valid_frames':n})
  collected.append(v)
  if step%25==0 or step==len(ix):
   status={'encoder':a.encoder,'stage':'smoke' if a.smoke else 'extract','completed':step,'total':len(ix),'elapsed_seconds':time.monotonic()-start,'gpu_peak_bytes':torch.cuda.max_memory_allocated() if device=='cuda' else 0};save(out/'status.json',status);print(json.dumps(status),flush=True)
 if a.smoke:save(out/'smoke.json',{'passed':True,'checks':checks})
 else:
  dest=out/'pooled.npz';tmp=dest.with_suffix('.tmp')
  with tmp.open('wb') as f:np.savez(f,recording_ids=np.array([r['recording_id'] for r in c['rows']]),**{k:np.stack([v[k] for v in collected]) for k in collected[0]})
  tmp.replace(dest);save(out/'complete.json',{'passed':True,'sha256':digest(dest),**status})

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--encoder',choices=['xeus','phoneticxeus'],required=True);p.add_argument('--smoke',action='store_true');a=p.parse_args()
 try:main(a)
 except Exception as e:save(a.work/(a.encoder+'-failure.json'),{'error':repr(e)});raise
