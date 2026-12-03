"""Matched two-rater reference analysis; raw private rows stay in memory."""
import csv,io,json,zipfile,argparse
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

def metrics(h,p):
 # h: bootstrap x recordings x raters; p: bootstrap x recordings x systems.
 b,n,_=h.shape;m=p.shape[2];out=np.zeros((b,m+1,3))
 hr=rankdata(h,axis=1);pr=rankdata(p,axis=1)
 def rho(a,z):
  a=a-a.mean(1,keepdims=True);z=z-z.mean(1,keepdims=True)
  return (a*z).sum(1)/np.sqrt((a*a).sum(1)*(z*z).sum(1))
 for j in range(3):
  ref=(h.sum(2)-h[:,:,j])/2;rr=rankdata(ref,axis=1);y=np.floor(ref+.5)
  for k in range(m+1):
   x=h[:,:,j] if k==0 else p[:,:,k-1];r=hr[:,:,j] if k==0 else pr[:,:,k-1]
   a=np.floor(np.clip(x,0,100)+.5);den=np.var(a,axis=1)+np.var(y,axis=1)+(a.mean(1)-y.mean(1))**2
   out[:,k,0]+=rho(r,rr)/3;out[:,k,1]+=(1-np.mean((a-y)**2,axis=1)/den)/3;out[:,k,2]+=np.mean(abs(x-ref),axis=1)/3
 return out

def run(archive,out,draws=20000,seed=42):
 with zipfile.ZipFile(archive) as z:rows=list(csv.DictReader(io.StringIO(z.read('stella_layer_evaluation/stella305_layers.csv').decode('utf-8-sig'))))
 assert len(rows)==305 and len({r['URL'] for r in rows})==305
 result={'reference':'mean of separate comparisons against three two-rater means','draws':draws,'seed':seed,'adjusted_comparisons':12,'constructs':{}}
 for c,tag in [('Accuracy','1G-S__koreanocean'),('Fluency','3RB-C__aesopocean')]:
  h=np.array([[float(r[f'h{i}-{c}Score']) for i in (1,2,3)] for r in rows]);p=np.array([[float(r[f'{rep}__{tag}-{c}Score']) for rep in ('old','new')] for r in rows]);point=metrics(h[None],p[None])[0];boot=[];rng=np.random.default_rng(seed)
  for start in range(0,draws,256):
   idx=rng.integers(len(rows),size=(min(256,draws-start),len(rows)));boot.append(metrics(h[idx],p[idx]))
  boot=np.concatenate(boot);entry={'points':{name:dict(zip(['spearman','qwk','mae'],map(float,point[i]))) for i,name in enumerate(['human','old','new'])},'contrasts':{}}
  for name,a,b in [('new_minus_old',2,1),('new_minus_human',2,0)]:
   delta=boot[:,a]-boot[:,b];entry['contrasts'][name]={metric:{'difference':float(point[a,j]-point[b,j]),'ci95':np.quantile(delta[:,j],[.025,.975]).tolist(),'adjusted_ci':np.quantile(delta[:,j],[.025/12,1-.025/12]).tolist()} for j,metric in enumerate(['spearman','qwk','mae'])}
  result['constructs'][c]=entry;print(c,json.dumps(entry),flush=True)
 out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('archive');a.add_argument('output',type=Path);a.add_argument('--draws',type=int,default=20000);a.add_argument('--seed',type=int,default=42);v=a.parse_args();run(v.archive,v.output,v.draws,v.seed)
