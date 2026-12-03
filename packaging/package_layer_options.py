"""Package evaluated weights without refitting or changing their arithmetic."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FAMILIES=('speechocean','korean','aesop','koreanocean','aesopocean','koreanaesop','aesopkoreanocean')
METHODS={'1G-S':'spearman','1G-AMAE':'damae','5G-AMAE':'historical_grid_damae','3RB-C':'banded_3ratio_spearman','3RB-A':'banded_3ratio_accuracy_mae'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def original(method,family):
 key=METHODS[method]
 return ROOT/'models'/('banded-3ratio-v1' if key.startswith('banded') else 'selection-comparison-v1')/key/family

def bundle(dest,sources,family,selection,version):
 dest.mkdir(parents=True,exist_ok=True)
 cfg=dict(schema_version='oollim-family-v2',feature_protocol='pinned-layers-v1',family=family,selection=selection,model_version=version,heads={},files={},reference_required=True,max_duration_seconds=120,construct_sources={})
 provenance=json.loads((ROOT/'configs/extractor.json').read_text())['experiment_provenance']
 for construct,(source,description) in sources.items():
  for ext in ('.npz','.json'):shutil.copyfile(source.with_suffix(ext),dest/(construct+ext))
  metadata=json.loads((dest/(construct+'.json')).read_text())
  metadata['source_experiment_provenance']=metadata.get('experiment_provenance')
  metadata['experiment_provenance']=provenance
  metadata['feature_protocol']='pinned-layers-v1'
  metadata['block_widths']={b:17 if b=='ipa' else 2048 for b in metadata['blocks']}
  metadata['release_source']=description
  metadata['source_metadata_sha256']=sha(source.with_suffix('.json'))
  assert metadata['checkpoint_sha256']==sha(dest/(construct+'.npz'))
  (dest/(construct+'.json')).write_text(json.dumps(metadata,indent=2)+'\n')
  cfg['heads'][construct]=construct+'.npz';cfg['construct_sources'][construct]=description
  for ext in ('.npz','.json'):cfg['files'][construct+ext]=sha(dest/(construct+ext))
 (dest/'family.json').write_text(json.dumps(cfg,indent=2)+'\n')
 return cfg

def main():
 for layer in ('old','new'):
  for method in METHODS:
   for family in FAMILIES:
    old=original(method,family)
    sources={c:(old/(c+'.npz'),dict(family=family,method=method,layers='final')) for c in ('accuracy','fluency','prosody')}
    if layer=='new':
     for c in ('accuracy','fluency'):
      sources[c]=(ROOT/'models/layer-family-comparison-v1/new'/method/family/(c+'.npz'),dict(family=family,method=method,layers='intermediate'))
    bundle(ROOT/'models/layer-options-v1'/layer/method/family,sources,family,method,f'layer-options-v1-{layer}-{method}-{family}')
 sources={
  'accuracy':(original('1G-S','koreanocean')/'accuracy.npz',dict(family='koreanocean',method='1G-S',layers='final')),
  'fluency':(ROOT/'models/layer-family-comparison-v1/new/3RB-C/aesopocean/fluency.npz',dict(family='aesopocean',method='3RB-C',layers='intermediate')),
  'prosody':(original('5G-AMAE','koreanocean')/'prosody.npz',dict(family='koreanocean',method='5G-AMAE',layers='final')),
 }
 bundle(ROOT/'models/current-leaders-v1',sources,'current-leaders','construct-specific','current-leaders-v1')
 print('Packaged 70 selectable bundles and the current-leaders profile; coefficients unchanged.')
if __name__=='__main__':main()
