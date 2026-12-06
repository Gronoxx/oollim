"""One extraction, matched old/new family comparisons; no private model fitting."""
import hashlib,json
from pathlib import Path
from functools import lru_cache
import numpy as np
from service_v3.utterance_scoring import features,decode
ROOT=Path(__file__).resolve().parents[1];BUNDLE=ROOT/'models/layer-family-comparison-v1'
PROFILE='layer-family-comparison-v1';CONTRACT='oollim-representation-comparison-v1'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
@lru_cache(maxsize=1)
def load_heads():
 manifest=json.loads((BUNDLE/'manifest.json').read_text());heads={}
 for name,digest in manifest['files'].items():
  p=(BUNDLE/name).resolve()
  if not p.is_relative_to(BUNDLE.resolve()) or sha(p)!=digest:raise ValueError('Comparison bundle checksum mismatch')
 for row in manifest['configurations']:
  for d in ('accuracy','fluency'):
   p=row['heads'][d]['file']
   if p not in manifest['files']:raise ValueError('Unverified scoring head')
   if p not in heads:
    with np.load(BUNDLE/p,allow_pickle=False) as z:heads[p]={k:z[k].copy() for k in z.files}
 assert len(manifest['configurations'])==70
 return manifest,heads

def profile_info():
 m,_=load_heads();return {'profile':PROFILE,'schema_version':CONTRACT,'bundle_sha256':sha(BUNDLE/'manifest.json'),'configurations':m['configurations'],'score_scale':'0..100','constructs':['accuracy','fluency']}

def predict(blocks):
 m,heads=load_heads();rows=[]
 for cfg in m['configurations']:
  row={k:cfg[k] for k in ('configuration','representation','family','method')}
  for j,d in enumerate(('accuracy','fluency')):
   info=cfg['heads'][d];h=heads[info['file']];x=np.concatenate([blocks[b] for b in info['blocks']]);raw=float((((x-h['scaler_mean'])/h['scaler_scale']*h['block_gain'])@h['coef']+h['intercept'])[j])*10
   if not np.isfinite(raw):raise ValueError('Nonfinite prediction')
   row.update({d+'_raw_score':raw,d+'_score':min(100.,max(0.,raw)),d+'_clipped':not 0<=raw<=100,d+'_checkpoint_sha256':info['checkpoint_sha256']})
  rows.append(row)
 return rows

def run(folder,threads=4):
 folder=Path(folder);duration=decode(folder/'upload',folder/'decoded.wav');blocks=features(folder/'decoded.wav',(folder/'reference.txt').read_text(),threads)
 return {'schema_version':CONTRACT,'profile':PROFILE,'state':'completed','granularity':'utterance','segmentation':'none','duration_seconds':duration,'bundle_sha256':sha(BUNDLE/'manifest.json'),'scores':predict(blocks),'score_scale':{'minimum':0,'maximum':100,'raw':'unclipped ridge prediction multiplied by 10','display':'clipped 0..100'},'warnings':['Only accuracy and fluency are compared; prosody is unchanged.','Private evaluation data is not used for training or selection.']}
