import sys,os,json,time
from pathlib import Path
import numpy as np
import argparse
parser=argparse.ArgumentParser(description='Public-audio runtime parity extraction; no training or private ratings.')
parser.add_argument('--app-root',type=Path,default=Path(__file__).resolve().parents[1])
parser.add_argument('--mode',choices=['baseline','cache','sdpa'],required=True)
parser.add_argument('--audio',type=Path,required=True)
parser.add_argument('--reference',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();ROOT=args.app_root.resolve();args.output.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(ROOT))
from oollim_app.common import imports_path,RESOURCES
imports_path()
import torch
from pronunciation.inference_memory import install
from oollim_app.attention_runtime import AttentionRuntime
from oollim_app.verification import install_encoder_cache,inference_verification
from contextlib import nullcontext
mode=args.mode;torch.set_num_threads(4);torch.set_num_interop_threads(4)
if mode!='baseline':install_encoder_cache()
from pronunciation.fusion import UnifiedScorer
cleanup=install()
meta=json.loads((ROOT/'configs/extractor.json').read_text())
audio=args.audio;text=args.reference.read_text(encoding='utf-8-sig')
ctx=AttentionRuntime() if mode=='sdpa' else nullcontext()
blocks={};started=time.monotonic()
with (inference_verification() if mode!='baseline' else nullcontext()), ctx as opt:
 for selected in (['xeus'],['xlsr'],['phoneticxeus','ipa']):
  model=UnifiedScorer.__new__(UnifiedScorer);model.metadata=meta;model.blocks=selected;model.widths=meta['block_widths'];model.width=sum(model.widths[n] for n in selected)
  x,status=model.extract(audio,text,RESOURCES);offset=0
  for name in selected:blocks[name]=x[:,offset:offset+model.widths[name]];offset+=model.widths[name]
  print(mode,selected,'extracted',round(time.monotonic()-started,2),flush=True)
 scores={}
 for bundle in sorted((ROOT/'models').rglob('family.json')):
  cfg=json.loads(bundle.read_text())
  for j,d in enumerate(('accuracy','fluency','prosody')):
   h=UnifiedScorer(bundle.parent/cfg['heads'][d]);x=np.concatenate([blocks[n] for n in h.blocks],axis=1)
   scores[str(bundle.relative_to(ROOT))+'/'+d]=float(h.predict_features(x)[0,j])
 report={'mode':mode,'seconds':time.monotonic()-started,'scores':scores,'attention_calls':getattr(opt,'calls',0),'attention_instances':getattr(opt,'patched',0)}
np.savez(args.output/f'{mode}.npz',**blocks)
(args.output/f'{mode}.json').write_text(json.dumps(report,indent=2))
cleanup.remove();print(mode,'finished',len(scores),flush=True)
