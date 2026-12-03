"""Render current two-rater layer leaders from public aggregate results only."""
import argparse,csv
from pathlib import Path
CONSTRUCTS=('Accuracy','Fluency','Prosody')
METRICS=('spearman','qwk','mae')
def select(rows,tolerance=.001):
 out=[]
 for c in CONSTRUCTS:
  panel=[r for r in rows if r['construct']==c];models=[r for r in panel if r['representation']!='--']
  expected=35 if c=='Prosody' else 70
  if len(models)!=expected or len({(r['family'],r['rule'],r['representation']) for r in models})!=expected:raise ValueError('Incomplete model comparison')
  if any(int(r['n'])!=305 for r in panel):raise ValueError('Expected matched 305-recording cohort')
  best={m:(min if m=='mae' else max)(float(r[m]) for r in models) for m in METRICS}
  chosen=[r for r in panel if r['representation']=='--' or any(abs(float(r[m])-best[m])<=tolerance for m in METRICS)]
  chosen.sort(key=lambda r:(0 if r['family']=='Human consensus' else 1 if r['family']=='Azure' else 2,r['family'],r['rule']))
  for r in chosen:
   r=dict(r)
   for m in METRICS:r[m+'_leader']=r['representation']!='--' and abs(float(r[m])-best[m])<=tolerance
   out.append(r)
 return out

def render(source,output):
 with Path(source).open(newline='') as f:chosen=select(list(csv.DictReader(f)))
 out=Path(output);out.mkdir(parents=True,exist_ok=True);tex=[];last=None
 for r in chosen:
  if last and last!=r['construct']:tex.append(r'\midrule')
  human=r['family']=='Human consensus'
  cells=[r['construct'] if last!=r['construct'] else '',r'\textbf{Human consensus}' if human else r['family'],r['rule'],{'old':'Final','new':'Interm.','--':'--'}[r['representation']]]
  for m in METRICS:
   v=f'{float(r[m]):.3f}'
   if human or r[m+'_leader']:v=r'\textbf{'+v+'}'
   if m!='mae':v+=f" [{float(r[m+'_low']):.3f}, {float(r[m+'_high']):.3f}]"
   cells.append(v)
  tex.append(' & '.join(cells)+r'\\');last=r['construct']
 (out/'leader-table-rows.tex').write_text('\n'.join(tex)+'\n')
 with (out/'leaders.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(chosen[0]));w.writeheader();w.writerows(chosen)
 return chosen
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,default=Path('results/layer-release-v1/two-reference-all.csv'));p.add_argument('--output',type=Path,required=True);a=p.parse_args();render(a.input,a.output)
