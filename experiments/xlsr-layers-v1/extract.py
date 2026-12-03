import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
import argparse,fcntl,hashlib,io,json,resource,time,zipfile
from pathlib import Path
from common import *
import torch,transformers
from pronunciation.encoders import default_config,XlsrEncoder,FrameBatch
from pronunciation.scoring import masked_pool
from pronunciation.audio import read_audio,batch_audio


def pool(frames):
 frames=frames.detach().float();n=len(frames)
 fb=FrameBatch(frames[None],torch.tensor([n],device=frames.device),torch.ones((1,n),device=frames.device,dtype=torch.bool),16000,320,400)
 return masked_pool(fb)[0].cpu().numpy()


def instrument(model,wave,layers):
 captured={};hooks=[]
 for number in layers:
  def capture(module,args,out,k=number):
   captured[k]=(out if isinstance(out,torch.Tensor) else out[0]).detach()
  hooks.append(model.model.encoder.layers[number-1].register_forward_hook(capture))
 try:
  x=(wave-wave.mean())/torch.sqrt(wave.var(unbiased=False)+1e-7)
  out=model.model(x[None],attention_mask=torch.ones_like(x[None],dtype=torch.long),output_hidden_states=True)
  assert len(out.hidden_states)==25
  vectors={'baseline':pool(out.hidden_states[-1][0])}
  differences={}
  for k in layers:
   assert captured[k].shape==out.hidden_states[k].shape
   differences[str(k)]=float((captured[k]-out.hidden_states[k]).abs().max())
   vectors['block'+str(k)]=pool(captured[k][0])
  assert all(v.shape==(2048,) and np.isfinite(v).all() for v in vectors.values())
  return vectors,{'valid_frames':len(out.hidden_states[-1][0]),'hidden_state_count':len(out.hidden_states),'block_vs_hidden_state_max_error':differences,'last_hidden_vs_baseline':float((out.last_hidden_state-out.hidden_states[-1]).abs().max())}
 finally:
  for h in hooks:h.remove()


def audio_rows(name,c):
 if name=='speechocean':
  paths={p.stem:p for p in (BASE/'resources/corpus/speechocean762/WAVE').rglob('*.WAV')}
  return {r['recording_id']:dict(path=str(paths[r['recording_id']])) for r in c['rows']}
 if name=='aesop':
  rows=json.loads((BASE/'resources/seven-families-v1/aesop-manifest.json').read_text())
  return {r['speaker_id']:dict(path=str(BASE/r['path'])) for r in rows}
 rows=json.loads((BASE/'resources/koreanocean-v1/korean-manifest.json').read_text())
 return {r['recording_id']:dict(member=r['audio_member']) for r in rows}


def run(a):
 assert not (a.smoke and a.cross), 'Cross-corpus smoke is not supported; preserve development-only rows'
 work=a.work;out=work/'extraction';out.mkdir(parents=True,exist_ok=True)
 guard=(out/'worker.lock').open('a');fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert transformers.__version__=='5.19.0',transformers.__version__
 assert json.loads((work/'baseline.json').read_text())['passed']
 torch.set_num_threads(2);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 device='cuda' if torch.cuda.is_available() else 'cpu'
 if device=='cuda':torch.cuda.set_per_process_memory_fraction(.4);torch.cuda.reset_peak_memory_stats()
 cfg=default_config('xlsr');cfg.directory=str(BASE/'resources/xlsr-300m');model=XlsrEncoder(cfg).eval().to(device)
 assert len(model.model.encoder.layers)==24 and model.output_dim==1024
 layers=list(LAYERS);names=['speechocean'];locked={}
 if a.cross:
  decision=json.loads((work/'comparison/decision.json').read_text());locked=decision['nominated']
  if not locked:print('No nominated layers; no cross-corpus extraction.');return
  layers=sorted({int(v.replace('block','')) for v in locked.values()});names=['korean','aesop']
 protocol={'version':'xlsr-layers-v1','checkpoint':cfg.__dict__,'verified_asset_hashes':{n:digest(Path(cfg.directory)/n) for n in ['config.json','pytorch_model.bin']},'source':{str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),Path(__file__).with_name('common.py'),Path(__file__).with_name('PROTOCOL.md'),ROOT/'speech/pronunciation/encoders.py',ROOT/'speech/pronunciation/scoring.py',ROOT/'speech/pronunciation/audio.py']},'torch':torch.__version__,'transformers':transformers.__version__,'device':device,'layers':layers,'pool':'masked_mean_std_population_epsilon1e-5','dtype':'float32','preprocess':'mono-resample-poly-v1 + utterance variance epsilon1e-7','manifests':{n:digest(CACHE/n/'manifest.json') for n in names},'scope':'development-only' if a.cross else 'speechocean-train-development','locked':locked}
 immutable(out/('cross-protocol.json' if a.cross else 'protocol.json'),protocol)
 tag=hashlib.sha256(json.dumps(protocol,sort_keys=True).encode()).hexdigest();smokes=[];start=time.monotonic();active_total=0.;archive=None
 try:
  for name in names:
   c=corpus(name);locations=audio_rows(name,c);indices=[i for i,r in enumerate(c['rows']) if not a.cross or r['split']=='validation']
   if a.smoke:indices=[0,int(np.flatnonzero(~c['train'])[0]),len(c['rows'])-1]
   stored={};lengths=[]
   if name=='korean':archive=zipfile.ZipFile(BASE/'resources/dropbox-download-v3/TS_PRN_en_NA_NA.zip')
   for step,i in enumerate(indices,1):
    r=c['rows'][i];key=hashlib.sha256((tag+name+r['recording_id']+r['audio_sha256']).encode()).hexdigest();p=out/name/(key+'.npz');receipt=p.with_suffix('.json')
    if receipt.exists() and not a.smoke:
     rec=json.loads(receipt.read_text());assert rec['protocol']==tag and digest(p)==rec['sha256']
     with np.load(p) as z:vectors={k:z[k].copy() for k in z.files}
    else:
     loc=locations[r['recording_id']];data=archive.read(loc['member']) if 'member' in loc else Path(loc['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==r['audio_sha256']
     wave=read_audio(io.BytesIO(data)).to(device);duration=len(wave)/16000
     assert .025<=duration<=120,('duration',duration)
     with (BASE/'resources/gpu-training.lock').open('a') as gpu:
      fcntl.flock(gpu,fcntl.LOCK_EX);began=time.monotonic()
      with torch.inference_mode():
       vectors,mapping=instrument(model,wave,layers)
       if a.smoke:
        original=model(batch_audio([wave]));original.validate();old=masked_pool(original)[0].cpu().numpy()
        err=float(abs(old-vectors['baseline']).max());assert err<=1e-6,err
        cached_error=float(abs(c['features']['xlsr'][i]-vectors['baseline']).max());np.testing.assert_allclose(vectors['baseline'],c['features']['xlsr'][i],atol=1e-3,rtol=1e-5)
        assert original.lengths.tolist()==[mapping['valid_frames']]
        for k in layers:
         if k!=24:assert mapping['block_vs_hidden_state_max_error'][str(k)]<=1e-6,mapping
        # Test the unchanged adapter's padding masks on unequal-length public audio.
        variable=model(batch_audio([wave,wave[:max(800,len(wave)//2)]]));variable.validate()
        separate_half=model(batch_audio([wave[:max(800,len(wave)//2)]]))
        torch.testing.assert_close(masked_pool(variable)[0],masked_pool(original)[0],rtol=0,atol=1e-6)
        torch.testing.assert_close(masked_pool(variable)[1],masked_pool(separate_half)[0],rtol=0,atol=1e-6)
        with np.load(work/'archived-refit.npz') as h:
         x0=np.r_[c['features']['xeus'][i],c['features']['xlsr'][i]][None]
         x1=np.r_[c['features']['xeus'][i],vectors['baseline']][None]
         score_error=float(abs(predict(h,x0)-predict(h,x1)).max());assert score_error<=1e-4,score_error
        smokes.append(dict(recording_id=r['recording_id'],feature_error=err,cache_feature_error=cached_error,prediction_error=score_error,variable_lengths=variable.lengths.tolist(),**mapping))
      if device=='cuda':torch.cuda.synchronize()
      seconds=time.monotonic()-began;fcntl.flock(gpu,fcntl.LOCK_UN)
     active_total+=seconds
     rec={'protocol':tag,'recording_id':r['recording_id'],'audio_sha256':r['audio_sha256'],'duration':duration,'seconds':seconds,**mapping}
     if not a.smoke:
      p.parent.mkdir(exist_ok=True);temp=p.with_suffix('.tmp')
      with temp.open('wb') as f:np.savez(f,**vectors)
      temp.replace(p);rec['sha256']=digest(p);save(receipt,rec)
     if device=='cuda':time.sleep(seconds)
    stored[r['recording_id']]=vectors;lengths.append(rec['valid_frames'])
    if step%50==0 or step==len(indices):
     status=dict(stage='smoke' if a.smoke else 'extracting',corpus=name,completed=step,total=len(indices),elapsed=time.monotonic()-start,active_seconds=active_total,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cuda_peak_allocated=torch.cuda.max_memory_allocated() if device=='cuda' else 0,cuda_peak_reserved=torch.cuda.max_memory_reserved() if device=='cuda' else 0)
     save(out/'status.json',status);print(json.dumps(status),flush=True)
   if not a.smoke:
    ids=[c['rows'][i]['recording_id'] for i in indices];dest=out/(name+'-pooled.npz');temp=dest.with_suffix('.tmp')
    with temp.open('wb') as f:np.savez(f,recording_ids=np.array(ids),valid_frames=np.array(lengths),**{k:np.stack([stored[r][k] for r in ids]) for k in next(iter(stored.values()))})
    temp.replace(dest)
   if archive:archive.close();archive=None
  if a.smoke:save(work/'smoke.json',dict(passed=True,checks=smokes,**status))
  else:save(out/('cross-complete.json' if a.cross else 'complete.json'),dict(passed=True,**status))
 finally:
  if archive:archive.close()

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--smoke',action='store_true');p.add_argument('--cross',action='store_true');a=p.parse_args()
 try:run(a)
 except Exception as e:save(a.work/'failure.json',{'stage':'extract','error':str(e)});raise
