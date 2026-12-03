"""Aggregate old/new layer heads without exporting private recordings or identifiers."""
import argparse,csv,io,json,zipfile
from pathlib import Path
import numpy as np
from paired import metrics
FAMILIES=('speechocean','korean','aesop','koreanocean','aesopocean','koreanaesop','aesopkoreanocean')
RULES=('1G-S','1G-AMAE','5G-AMAE','3RB-C','3RB-A')
def rows(path,name):
 with zipfile.ZipFile(path) as z:return list(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))))
def main():
 a=argparse.ArgumentParser();a.add_argument('layers');a.add_argument('selection');a.add_argument('grid');a.add_argument('output',type=Path);a.add_argument('--draws',type=int,default=2000);v=a.parse_args()
 lr=rows(v.layers,'stella_layer_evaluation/stella305_layers.csv');sr=rows(v.selection,'stella305_all_selections.csv');gr=rows(v.grid,'grid_evaluation/scored_dataset.csv')
 lookup=[{r['URL']:r for r in rr} for rr in (sr,gr)]
 assert len(lr)==305 and len({r['URL'] for r in lr})==305
 records=[]
 for c in ('Accuracy','Fluency','Prosody'):
  h=np.array([[float(r[f'h{i}-{c}Score']) for i in (1,2,3)] for r in lr]);names=[('Azure','--','--')];cols=[np.array([float(r[f'm-{c}Score']) for r in lr])]
  for f in FAMILIES:
   for rule in RULES:
    for rep in (('old','new') if c!='Prosody' else ('old',)):
     if c!='Prosody':col=[float(r[f'{rep}__{rule}__{f}-{c}Score']) for r in lr]
     else:
      source=lookup[0] if rule in RULES[:3] else lookup[1]
      prefix={'1G-S':'spearman','1G-AMAE':'damae','5G-AMAE':'historical_grid_damae','3RB-C':'banded__spearman','3RB-A':'banded__accuracy_mae'}[rule]
      col=[]
      for row in lr:
       r=source[row['URL']]
       assert all(float(r[f'h{i}-{c}Score'])==float(row[f'h{i}-{c}Score']) for i in (1,2,3))
       col.append(float(r[f'{prefix}__{f}-{c}Score100']))
     names.append((f,rule,rep));cols.append(np.array(col))
  p=np.stack(cols,axis=1);point=metrics(h[None],p[None])[0];boot=[];rng=np.random.default_rng(42)
  for start in range(0,v.draws,100):
   idx=rng.integers(len(lr),size=(min(100,v.draws-start),len(lr)));boot.append(metrics(h[idx],p[idx]))
  ci=np.quantile(np.concatenate(boot),[.025,.975],axis=0)
  for j,(family,rule,rep) in enumerate([('Human consensus','--','--')]+names):
   row={'construct':c,'family':family,'rule':rule,'representation':rep,'n':305}
   for k,metric in enumerate(('spearman','qwk','mae')):
    row[metric]=float(point[j,k]);row[metric+'_low']=float(ci[0,j,k]);row[metric+'_high']=float(ci[1,j,k])
   records.append(row)
  print(c,'complete',flush=True)
 v.output.parent.mkdir(parents=True,exist_ok=True)
 with v.output.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
if __name__=='__main__':main()
