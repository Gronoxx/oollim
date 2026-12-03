"""Layer-aware whole-utterance API; versioned separately from final-layer service."""
import json,hashlib,gc,sys
from pathlib import Path
import numpy as np
PROFILE='layer-leaders-v3';CONTRACT='oollim-utterance-assessment-v1'
ROOT=Path(__file__).resolve().parents[1];BUNDLE=ROOT/'models/layer-leaders-v3'
sys.path.insert(0,str(ROOT/'speech'))
RESOURCES=ROOT/'speech/resources'
sys.path.insert(0,str(RESOURCES/'source/wanchichen-espnet-5b52d57'))

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_heads():
 manifest=json.loads((BUNDLE/'manifest.json').read_text())
 for name,h in manifest['files'].items():
  if Path(name).name!=name or sha(BUNDLE/name)!=h:raise ValueError('Model checksum mismatch')
 heads={}
 for d in ('accuracy','fluency','prosody'):
  with np.load(BUNDLE/(d+'.npz')) as z:heads[d]={k:z[k].copy() for k in z.files}
 return manifest,heads

def features(audio,reference,threads=4):
 # Shared by selected-head and grouped APIs: never load two encoder sets at once.
 import fcntl
 with (RESOURCES/'oollim-cpu-inference.lock').open('a') as guard:
  fcntl.flock(guard,fcntl.LOCK_EX)
  return _features(audio,reference,threads)

def _features(audio,reference,threads=4):
 import torch
 from pronunciation.encoders import XeusEncoder,XlsrEncoder,default_config
 from pronunciation.phonetic_encoder import PhoneticEncoder,phonetic_config
 from pronunciation.audio import read_audio
 from pronunciation.text_reference import text_to_phones,load_dictionary
 from pronunciation.phone_features import phone_evidence
 from pronunciation.inference_memory import install
 from oollim_app.common import OollimError
 manifest,_=load_heads()
 dictionary=RESOURCES/'text-reference-v1/cmudict.dict'
 if sha(dictionary)!=manifest['dictionary_sha256']:raise ValueError('Dictionary checksum mismatch')
 phones,coverage=text_to_phones(reference,load_dictionary(dictionary))
 if not coverage['complete']:raise OollimError('E_REFERENCE_VOCABULARY','Reference contains unknown words.','Check spelling and spell out numbers.')
 torch.set_num_threads(threads);wave=read_audio(audio);blocks={}
 def pool(x):return torch.cat((x.mean(0),torch.sqrt(x.var(0,unbiased=False)+1e-5))).float().cpu().numpy()
 cleanup=install()
 try:
  for e,cls in [('xeus',XeusEncoder),('xlsr',XlsrEncoder),('phoneticxeus',PhoneticEncoder)]:
   cfg=phonetic_config() if e=='phoneticxeus' else default_config(e);cfg.directory=str(RESOURCES/('xlsr-300m' if e=='xlsr' else e));model=cls(cfg).eval();hooks=[];captured={}
   if e!='xlsr':
    enc=model.encoder if e=='xeus' else model.recognizer.model.encoder
    def hook(module,args,out):
     value=out[0];value=value[0] if isinstance(value,tuple) else value;captured['intermediate']=value.detach().clone()
    hooks.append(enc.encoders[16].register_forward_hook(hook))
   else:
    def hook(module,args,out):captured['intermediate']=(out if isinstance(out,torch.Tensor) else out[0]).detach().clone()
    hooks.append(model.model.encoder.layers[15].register_forward_hook(hook))
   try:
    with torch.inference_mode():
     frames=model.encode_one(wave);n=len(frames);mid=captured['intermediate'];assert mid.shape==(1,n,1024)
     blocks[e+':baseline']=pool(frames);blocks[e+(':block16' if e=='xlsr' else ':block17')]=pool(mid[0])
     if e=='phoneticxeus':
      logits=model.phone_logits(frames).numpy();blocks['ipa'],status=phone_evidence(logits,model.vocabulary,model.blank_id,phones,len(wave)/16000)
      if not status['reference_complete']:raise ValueError('reference_vocabulary')
   finally:
    for h in hooks:h.remove()
   del model,frames,mid,captured;gc.collect()
 finally:cleanup.remove()
 assert all(np.isfinite(v).all() for v in blocks.values())
 return blocks

def predict(blocks):
 manifest,heads=load_heads();scores={}
 for j,d in enumerate(('accuracy','fluency','prosody')):
  h=heads[d];x=np.concatenate([blocks[b] for b in manifest['models'][d]['blocks']]);scores[d]=float((((x-h['scaler_mean'])/h['scaler_scale']*h['block_gain'])@h['coef']+h['intercept'])[j])
 return scores,manifest['models']

def result_table(scores,models,duration):
 row={}
 for d,score in scores.items():
  raw=score*10;bounded=min(100.,max(0.,raw));row.update({d+'_raw_score':raw,d+'_score':bounded,d+'_clipped':raw!=bounded})
 return dict(schema_version=CONTRACT,provider='oollim',profile=PROFILE,state='completed',granularity='utterance',segmentation='none',duration_seconds=duration,utterance=row,models=models,score_scale={'minimum':0,'maximum':100,'display':'clipped to 0..100','raw':'unclipped ridge prediction multiplied by 10'},method='whole_supplied_audio_with_supplied_reference',warnings=['Raw ridge predictions can exceed the display range.','No sentence splitting or word scores.','This layer profile has public-development validation; prior private evaluation results do not transfer automatically.'])

def run(folder,threads=4):
 folder=Path(folder);decoded=folder/'decoded.wav';duration=decode(folder/'upload',decoded);blocks=features(decoded,(folder/'reference.txt').read_text(),threads);scores,models=predict(blocks);return result_table(scores,models,duration)

def decode(source,destination):
 import subprocess,shutil
 from oollim_app.common import OollimError
 def get_ffmpeg_exe():
  path=shutil.which("ffmpeg")
  if not path and (RESOURCES/"stella-api-bin/ffmpeg").is_file():path=str(RESOURCES/"stella-api-bin/ffmpeg")
  if not path:raise OollimError("E_FFMPEG", "FFmpeg is not installed.", "Install FFmpeg on the API host.")
  return path
 import soundfile as sf
 args=[get_ffmpeg_exe(),'-nostdin','-hide_banner','-loglevel','error','-protocol_whitelist','file,pipe','-format_whitelist','wav,mp3,flac,ogg,mov,matroska,webm,aac,aiff,asf,amr','-i',str(source),'-map','0:a:0','-vn','-t','121','-c:a','pcm_f32le','-fs','134217728','-f','wav','-y',str(destination)]
 try:result=subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=90)
 except subprocess.TimeoutExpired as exc:raise OollimError('E_DECODE_TIMEOUT','FFmpeg did not finish decoding within 90 seconds.','Check that this is a local readable file; try exporting it as WAV.') from exc
 if result.returncode:
  detail=result.stderr.decode('utf-8',errors='replace')[-1800:]
  noaudio='matches no streams' in detail.lower() or 'does not contain any stream' in detail.lower()
  raise OollimError('E_NO_AUDIO_STREAM' if noaudio else 'E_DECODE',('No audio track was found.' if noaudio else 'FFmpeg could not decode the file.')+' '+detail,'Supply a file containing an audio track, or re-export damaged/unsupported media as WAV.')
 info=sf.info(destination);duration=info.frames/info.samplerate
 if destination.stat().st_size>=134152192:raise OollimError('E_DECODE_SIZE','Decoded audio exceeds the safe buffer size.','Export mono or stereo audio before retrying.')
 if not .25<=duration<=120:raise OollimError('E_DURATION',f'Audio duration is {duration:.2f} seconds; supported range is 0.25–120 seconds.','Supply a recording within this range; oollim does not silently trim or split it.')
 if not 1<=info.channels<=8:raise OollimError('E_CHANNELS',f'Audio has {info.channels} channels.','Export mono or stereo audio.')
 return duration
