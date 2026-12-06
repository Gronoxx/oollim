"""Assemble verified old bundles and freshly trained public heads."""
import sys,json,shutil,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from reproduce.train import FAMILIES,save,digest
METHODS={'1G-S':'spearman','1G-AMAE':'damae','5G-AMAE':'historical_grid_damae','3RB-C':'banded_3ratio_spearman','3RB-A':'banded_3ratio_accuracy_mae'}
def build(training,oldroot,out):
 if out.exists():raise ValueError('Choose a new bundle directory; do not overwrite published bundles')
 out.mkdir(parents=True);configs=[];files={}
 for rep in ('old','new'):
  for method,selection in METHODS.items():
   for family in FAMILIES:
    folder=oldroot/('banded-3ratio-v1' if method.startswith('3RB') else 'selection-comparison-v1')/selection/family
    bundle=json.loads((folder/'family.json').read_text()) if rep=='old' else None
    cfg={'configuration':rep+'__'+method+'__'+family,'representation':rep,'family':family,'method':method,'heads':{}}
    for d in ('accuracy','fluency'):
     src=folder/bundle['heads'][d] if rep=='old' else training/'new'/method/family/(d+'.npz');meta=json.loads(src.with_suffix('.json').read_text());assert digest(src)==(bundle['files'][src.name] if rep=='old' else meta['checkpoint_sha256'])
     if rep=='old':assert digest(src.with_suffix('.json'))==bundle['files'][src.with_suffix('.json').name]
     dest=out/rep/method/family/(d+'.npz');dest.parent.mkdir(parents=True,exist_ok=True)
     for suffix in ('.npz','.json'):
      p=dest.with_suffix(suffix);shutil.copy2(src.with_suffix(suffix),p);files[str(p.relative_to(out))]=digest(p)
     blocks=[b+':baseline' if b!='ipa' else b for b in meta['blocks']] if rep=='old' else meta['blocks']
     cfg['heads'][d]={'file':str(dest.relative_to(out)),'blocks':blocks,'checkpoint_sha256':digest(dest),'model_version':bundle['model_version'] if rep=='old' else meta['model_version']}
    configs.append(cfg)
 save(out/'manifest.json',{'profile':'layer-family-comparison-v1','configurations':configs,'files':files,'training_protocol_sha256':digest(training/'protocol.json'),'private_used':False})
 print('PACKAGED',len(configs),'configurations; 140 old/new construct predictions')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--training',type=Path,required=True);p.add_argument('--old-models',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.training,a.old_models,a.output)
