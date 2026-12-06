import warnings

try:
    import numpy as np
    from scipy.stats import ConstantInputWarning, spearmanr
except ImportError:
    raise SystemExit("Missing dependencies. Run: python -m pip install numpy scipy")


def _spearman_pair(human, old, new):
    """Return the two Spearman correlations, using at most one scipy call."""
    if len(human) < 2 or np.all(human == human[0]):
        return None, None

    predictions = (old, new)
    active = [i for i, x in enumerate(predictions) if not np.all(x == x[0])]
    result = [None, None]
    if not active:
        return tuple(result)

    columns = [human] + [predictions[i] for i in active]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConstantInputWarning)
        correlation = spearmanr(np.column_stack(columns)).statistic

    if len(active) == 1:
        value = float(correlation)
        result[active[0]] = value if np.isfinite(value) else None
    else:
        for column, index in enumerate(active, start=1):
            value = float(correlation[0, column])
            result[index] = value if np.isfinite(value) else None
    return tuple(result)


def _qwk(a, b):
    if not len(a):
        return None
    mean_difference = float(np.mean(a) - np.mean(b))
    denominator = (
        float(np.var(a)) + float(np.var(b)) + mean_difference**2
    )
    if denominator == 0:
        return None
    return float(1 - np.mean((a - b) ** 2) / denominator)


def _score_metrics(human, old, new, rounded_human, rounded_old, rounded_new):
    old_spearman, new_spearman = _spearman_pair(human, old, new)

    def one(prediction, rounded_prediction, spearman):
        return {
            "spearman": spearman,
            "qwk": _qwk(rounded_human, rounded_prediction),
            "mae": float(np.mean(np.abs(human - prediction)))
            if len(human) else None,
        }

    return (
        one(old, rounded_old, old_spearman),
        one(new, rounded_new, new_spearman),
    )


def compare_scores(human, old, new, speakers, bootstrap=2000, seed=2026,
                   comparisons=210):
    """Compare paired scores using recording-weighted speaker-cluster bootstrap."""
    arrays = [np.asarray(x, dtype=float) for x in (human, old, new)]
    speaker_array = np.asarray(speakers, dtype=object)
    if any(x.ndim != 1 for x in arrays) or speaker_array.ndim != 1:
        raise ValueError("All inputs must be one-dimensional.")
    n = len(arrays[0])
    if any(len(x) != n for x in arrays[1:]) or len(speaker_array) != n:
        raise ValueError("All inputs must have the same length.")
    if isinstance(bootstrap, (bool, np.bool_)) or not isinstance(
        bootstrap, (int, np.integer)
    ) or bootstrap < 1:
        raise ValueError("bootstrap must be a positive integer.")
    if isinstance(comparisons, (bool, np.bool_)) or not isinstance(
        comparisons, (int, np.integer)
    ) or comparisons < 1:
        raise ValueError("comparisons must be a positive integer.")

    speaker_ok = np.array(
        [isinstance(s, (str, np.str_)) and bool(s.strip())
         for s in speaker_array],
        dtype=bool,
    )
    mask = speaker_ok
    for array in arrays:
        mask = mask & np.isfinite(array)

    human, old, new = (x[mask] for x in arrays)
    speakers_kept = speaker_array[mask]
    if np.any((human < 0) | (human > 100)):
        raise ValueError("Complete-case human scores must be within 0-100.")

    def clipping_counts(prediction):
        below = int(np.count_nonzero(prediction < 0))
        above = int(np.count_nonzero(prediction > 100))
        return {"below_0": below, "above_100": above,
                "total": below + above}

    clipping = {"old": clipping_counts(old), "new": clipping_counts(new)}
    rounded_human = np.floor(human + 0.5)
    rounded_old = np.floor(np.clip(old, 0, 100) + 0.5)
    rounded_new = np.floor(np.clip(new, 0, 100) + 0.5)

    old_metrics, new_metrics = _score_metrics(
        human, old, new, rounded_human, rounded_old, rounded_new
    )
    names = ("spearman", "qwk", "mae")
    deltas = {
        name: (new_metrics[name] - old_metrics[name]
               if new_metrics[name] is not None
               and old_metrics[name] is not None else None)
        for name in names
    }

    unique_speakers, inverse = np.unique(speakers_kept, return_inverse=True)
    groups = [np.flatnonzero(inverse == i) for i in range(len(unique_speakers))]
    rng = np.random.default_rng(seed)
    samples = {name: [] for name in names}

    for _ in range(bootstrap):
        indices = np.concatenate(
            [groups[i] for i in rng.integers(len(groups), size=len(groups))]
        ) if groups else np.empty(0, dtype=int)
        old_draw, new_draw = _score_metrics(
            human[indices], old[indices], new[indices],
            rounded_human[indices], rounded_old[indices], rounded_new[indices],
        )
        for name in names:
            if old_draw[name] is not None and new_draw[name] is not None:
                samples[name].append(new_draw[name] - old_draw[name])

    adjusted_tail = 0.025 / comparisons
    bootstrap_results = {}
    low_valid = {}
    underresolved = {}
    for name in names:
        values = samples[name]
        valid = len(values)
        bootstrap_results[name] = {
            "valid": valid,
            "ci_95": [float(x) for x in np.quantile(values, [0.025, 0.975])]
            if valid else None,
            "ci_bonferroni": [
                float(x) for x in np.quantile(
                    values, [adjusted_tail, 1 - adjusted_tail]
                )
            ] if valid else None,
        }
        if valid < 0.95 * bootstrap:
            low_valid[name] = valid
        if valid * adjusted_tail < 10:
            underresolved[name] = valid * adjusted_tail

    return {
        "bootstrap_draws": int(bootstrap),
        "seed": int(seed),
        "multiplicity_comparisons": int(comparisons),
        "n": int(len(human)),
        "n_speakers": int(len(unique_speakers)),
        "excluded": int(n - len(human)),
        "clipping_counts": clipping,
        "metrics": {"old": old_metrics, "new": new_metrics},
        "deltas": deltas,
        "bootstrap": bootstrap_results,
        "warnings": {
            "low_valid_bootstrap": low_valid,
            "bonferroni_tail_underresolved": underresolved,
            "bonferroni_tail_message": (
                "Bonferroni tail has fewer than 10 expected valid samples; "
                "do not infer significance from its interval."
                if underresolved else None
            ),
        },
    }

# Standalone resumable client. Private ratings are read only by local statistics.
import argparse,base64,csv,hashlib,io,json,math,os,re,socket,sys,time,uuid
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from urllib.request import Request,build_opener,HTTPRedirectHandler,ProxyHandler
from urllib.error import HTTPError,URLError
PROFILE='layer-family-comparison-v1';CONTRACT='oollim-representation-comparison-v1'
EXPECTED_BUNDLE='af03f07434f4c83659ab8fa27d87a42146f2ca9132ef0e36a30c47ad13516d77'
STELLA='Please call Stella. Ask her to bring these things with her from the store: Six spoons of fresh snow peas, five thick slabs of blue cheese, and maybe a snack for her brother Bob. We also need a small plastic snake and a big toy frog for the kids. She can scoop these things into three red bags, and we will go meet her Wednesday at the train station.'
METHODS=('1G-S','1G-AMAE','5G-AMAE','3RB-C','3RB-A')
FAMILIES=('speechocean','korean','aesop','koreanocean','aesopocean','koreanaesop','aesopkoreanocean')
CONFIGS=[f'{rep}__{m}__{f}' for rep in ('old','new') for m in METHODS for f in FAMILIES]
LEADERS={'Accuracy':'1G-S__koreanocean','Fluency':'3RB-C__aesopocean'}
AUDIO_EXT={'.wav','.mp3','.m4a','.mp4','.mov','.aac','.flac','.ogg','.opus','.webm','.aiff','.aif','.wma','.mkv','.amr'}

def atomic(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.tmp');tmp.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(path)
def csvwrite(path,rows,fields=None):
 path=Path(path);tmp=path.with_name(path.name+'.tmp')
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with tmp.open('w',newline='',encoding='utf-8-sig') as f:
  writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
 tmp.replace(path)
def number(value):
 try:return float(value)
 except (ValueError,TypeError):return float('nan')
def drive_id(url):
 s=str(url).strip();p=urlparse(s);q=parse_qs(p.query)
 candidates=q.get('id',[])+re.findall(r'/d/(1[A-Za-z0-9_-]+)',p.path)
 if not candidates:
  if re.fullmatch(r'1[A-Za-z0-9_-]{15,}',s):candidates=[s]
  else:candidates=re.findall(r'(?<![A-Za-z0-9_-])(1[A-Za-z0-9_-]{19,})',s)
 candidates=set(candidates)
 if len(candidates)!=1:raise ValueError('Cannot identify a unique Google Drive ID in URL: '+s)
 value=candidates.pop()
 if not re.fullmatch(r'1[A-Za-z0-9_-]{15,}',value):raise ValueError('Invalid Google Drive ID in URL')
 return value

def load_rows(path):
 with Path(path).open(encoding='utf-8-sig',newline='') as f:
  reader=csv.DictReader(f);rows=[r for r in reader if any(str(v or '').strip().lower() not in ('','nan','none','null','<na>') for v in r.values())];fields=reader.fieldnames or []
 required=['URL']+[f'h{i}-{c}Score' for i in (1,2,3) for c in LEADERS]
 missing=set(required)-set(fields)
 if missing:raise ValueError('Missing CSV columns: '+', '.join(sorted(missing)))
 ids=[drive_id(r['URL']) for r in rows]
 if len(ids)!=len(set(ids)):raise ValueError('Duplicate Drive IDs in CSV; resolve them before evaluation.')
 if not rows:raise ValueError('No nonempty data rows found.')
 return rows,ids,fields

def match_audio(folder,ids):
 paths=[p for p in Path(folder).rglob('*') if p.is_file() and not p.name.startswith('._') and p.suffix.lower() in AUDIO_EXT]
 matched={}
 for rid in ids:
  pattern=re.compile(r'(?<![A-Za-z0-9-])'+re.escape(rid)+r'(?![A-Za-z0-9_-])')
  candidates=[p for p in paths if pattern.search(p.name)]
  if len(candidates)>1:raise ValueError('More than one audio file matches Drive ID '+rid+'; move duplicate/transcoded copies out of the audio folder.')
  if candidates:
   if candidates[0] in matched.values():raise ValueError('One audio file matches multiple CSV rows; resolve ambiguous filenames.')
   matched[rid]=candidates[0]
 return matched

def fingerprint(path,reference):
 h=hashlib.sha256(reference.encode()+b'\0')
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()

def validate_result(v,state,profile):
 if v.get('evaluation_id')!=state['evaluation_id'] or v.get('input_sha256')!=state['input_sha256']:raise ValueError('Job/input identity mismatch; nothing overwritten.')
 result=v.get('result',{})
 if v.get('state')!='completed' or result.get('profile')!=PROFILE or result.get('schema_version')!=CONTRACT or result.get('bundle_sha256')!=EXPECTED_BUNDLE or result.get('segmentation')!='none':raise ValueError('Unexpected API result version/status.')
 rows=result.get('scores',[])
 if len(rows)!=70 or {r.get('configuration') for r in rows}!=set(CONFIGS):raise ValueError('Incomplete/duplicate 70-configuration result.')
 expected={c['configuration']:c for c in profile['configurations']}
 for r in rows:
  cfg=expected[r['configuration']]
  for key in ('representation','family','method'):
   if r[key]!=cfg[key]:raise ValueError('Configuration provenance mismatch')
  for d in ('accuracy','fluency'):
   raw=r[d+'_raw_score'];bounded=r[d+'_score']
   if isinstance(raw,bool) or isinstance(bounded,bool) or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in (raw,bounded)):raise ValueError('Invalid score')
   if bounded!=max(0,min(100,raw)) or r[d+'_clipped']!=(raw!=bounded):raise ValueError('Incorrect score scaling/clipping')
   if r[d+'_checkpoint_sha256']!=cfg['heads'][d]['checkpoint_sha256']:raise ValueError('Scoring head changed')
 return result

class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise ValueError('Redirect rejected; token was not forwarded.')
class Client:
 def __init__(self,base,token):
  import ipaddress
  parsed=urlparse(base)
  try:ip=ipaddress.ip_address(parsed.hostname)
  except ValueError:raise ValueError('Use the Tailnet IP address, not a public hostname.')
  if parsed.scheme not in ('http','https') or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment or not(ip.is_loopback or ip in ipaddress.ip_network('100.64.0.0/10')):raise ValueError('Use a loopback/Tailnet base URL with no path or credentials.')
  self.base=base;self.token=token;self.opener=build_opener(ProxyHandler({}),NoRedirect)
 def call(self,path,body=None,key=None):
  headers={'Authorization':'Bearer '+self.token,'User-Agent':'oollim-stella-layer-comparison/1','Content-Type':'application/json'}
  if key:headers['Idempotency-Key']=key
  with self.opener.open(Request(self.base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers),timeout=190) as r:return json.load(r)

def obtain(client,path,reference,statefile,profile,retry_failed=False,retry_expired=False):
 digest=fingerprint(path,reference);state=json.loads(statefile.read_text()) if statefile.exists() else None
 if state and (state.get('drive_id')!=statefile.stem or state['input_sha256']!=digest or state['bundle_sha256']!=EXPECTED_BUNDLE or state['base_url']!=client.base):raise ValueError('Saved state belongs to different audio, reference, model bundle or server. Use a separate --output directory.')
 if state and state.get('state')=='completed':
  validate_result(state['response'],state,profile);print('  Reusing 70 verified saved configurations.',flush=True);return state
 if state and state.get('state') in ('failed','cancelled','expired'):
  allowed=retry_expired if state['state']=='expired' else retry_failed
  if not allowed:return state
  # Preserve prior attempt; only explicit terminal failure/404 permits a fresh key.
  history=state.get('history',[])+[{k:v for k,v in state.items() if k not in ('history','response')}]
  state={'history':history}
 if not state or 'idempotency_key' not in state:
  state={**(state or {}),'drive_id':statefile.stem,'input_sha256':digest,'bundle_sha256':EXPECTED_BUNDLE,'base_url':client.base,'idempotency_key':str(uuid.uuid4()),'created_unix':time.time(),'state':'prepared'};atomic(statefile,state)
 body=None;started=time.monotonic();last_print=0;last_state=None
 while True:
  try:
   if 'evaluation_id' not in state:
    if time.time()-state['created_unix']>23*3600:raise ValueError('Submission is uncertain and older than the server retention window. Reconcile it before starting a fresh attempt.')
    if body is None:
     if not 0<path.stat().st_size<=400*1024**2:raise ValueError('Audio is empty or exceeds the API 400 MiB limit.')
     body={'profile':PROFILE,'sample_language':'en-US','reference_text':reference,'audio':{'name':path.name,'content_base64':base64.b64encode(path.read_bytes()).decode()}}
    v=client.call('/v3/representation-evaluations',body,state['idempotency_key'])
    if v.get('input_sha256')!=digest:raise ValueError('Submission fingerprint mismatch')
    if not re.fullmatch('[a-f0-9]{32}',str(v.get('evaluation_id',''))):raise ValueError('Malformed job ID')
    state['evaluation_id']=v['evaluation_id'];state['state']=v['state'];atomic(statefile,state);body=None
    print('  Accepted; saved job ID. Polling this job, not submitting again.',flush=True)
   v=client.call('/v3/representation-evaluations/'+state['evaluation_id'])
   if v.get('evaluation_id')!=state['evaluation_id'] or v.get('input_sha256')!=digest:raise ValueError('Polled job does not match this recording.')
   status=v['state']
   if status in ('completed','failed','cancelled'):
    if status=='completed':validate_result(v,state,profile)
    state.update(state=status,response=v,finished_unix=time.time());atomic(statefile,state)
    print('  '+('Completed: 35 old + 35 new configurations.' if status=='completed' else 'Failed: '+str(v.get('error',{}))),flush=True);return state
   now=time.monotonic()
   if status!=last_state or now-last_print>=30:
    print(f'  {status.upper()} | elapsed {int(now-started)//60}m {int(now-started)%60:02d}s | job {state["evaluation_id"][:8]}',flush=True);last_print=now;last_state=status
   time.sleep(10)
  except HTTPError as e:
   if e.code==404 and 'evaluation_id' in state:
    state.update(state='expired',error='Server no longer has the saved job; no automatic resubmission.');atomic(statefile,state);print('  Saved job expired. Use --retry-expired deliberately to reprocess.',flush=True);return state
   if e.code not in (429,502,503,504):raise ValueError(f'API HTTP {e.code}: {e.read(2000).decode(errors="replace")}')
   print(f'  Server busy/unavailable (HTTP {e.code}); waiting 30s, preserving request identity.',flush=True);time.sleep(30)
  except (URLError,TimeoutError,socket.timeout,ConnectionError):
   print('  Connection interrupted; waiting 20s. Saved job/key will be reused.',flush=True);time.sleep(20)

def assemble(rows,ids,fields,out,profile):
 enriched=[];coverage=[];values={};completed=0
 for row,rid in zip(rows,ids):
  sfile=out/'requests'/(rid+'.json');state=json.loads(sfile.read_text()) if sfile.exists() else {};status=state.get('state','missing');
  if state and state.get('drive_id')!=rid:raise ValueError('Saved result belongs to another CSV row; nothing overwritten.')
  coverage.append({'drive_id':rid,'state':status,'evaluation_id':state.get('evaluation_id','')});newrow=dict(row)
  if status=='completed':
   result=validate_result(state['response'],state,profile);completed+=1;values[rid]={r['configuration']:r for r in result['scores']}
   for r in result['scores']:
    for c in LEADERS:newrow[r['configuration']+'-'+c+'Score']=r[c.lower()+'_raw_score']
  enriched.append(newrow)
 extra=[key+'-'+c+'Score' for key in CONFIGS for c in LEADERS]
 csvwrite(out/'stella305_layers.csv',enriched,list(fields)+[c for c in extra if c not in fields]);csvwrite(out/'coverage.csv',coverage)
 return values,completed

def statistics(rows,ids,values,out,args):
 summaries=[];primary=[];details=[];against_leaders=[]
 for construct in LEADERS:
  human=[];speakers=[]
  for r,rid in zip(rows,ids):
   h=[number(r[f'h{i}-{construct}Score']) for i in (1,2,3)];human.append(float(np.mean(h)) if all(math.isfinite(v) for v in h) else np.nan)
   if any(math.isfinite(v) and not 0<=v<=100 for v in h):raise ValueError('Human ratings must be 0–100, not 0–10.')
   speaker=str(r.get(args.speaker_column,'')).strip() if args.speaker_column else rid
   if not speaker:raise ValueError('Missing speaker ID. Supply complete speaker values or use the default URL IDs.')
   speakers.append(speaker)
  def scores(config):return [values.get(rid,{}).get(config,{}).get(construct.lower()+'_raw_score',np.nan) for rid in ids]
  for m in METHODS:
   for f in FAMILIES:
    tag=m+'__'+f;is_primary=tag==LEADERS[construct]
    print(f'  Statistics: {construct} / {m} / {f}',flush=True)
    # Primary: two fixed construct comparisons, three metrics each; six-comparison correction.
    result=compare_scores(human,scores('old__'+tag),scores('new__'+tag),speakers,bootstrap=max(5000,args.bootstrap) if is_primary else args.bootstrap,seed=args.seed,comparisons=6 if is_primary else 210)
    details.append({'construct':construct,'method':m,'family':f,'comparison':'matched_old_new',**result})
    record={'Construct':construct,'Method':m,'Family':f,'N':result['n'],'Speakers':result['n_speakers'],'Excluded':result['excluded'],'OldClipped':result['clipping_counts']['old']['total'],'NewClipped':result['clipping_counts']['new']['total']}
    for metric in ('spearman','qwk','mae'):
     record['Old_'+metric]=result['metrics']['old'][metric];record['New_'+metric]=result['metrics']['new'][metric];record['Delta_'+metric]=result['deltas'][metric];record['Delta_'+metric+'_95CI']=str(result['bootstrap'][metric]['ci_95'])
     if is_primary:record['Delta_'+metric+'_adjustedCI']=str(result['bootstrap'][metric]['ci_bonferroni'])
    record['MAE_relative_reduction_percent']=(100*(result['metrics']['old']['mae']-result['metrics']['new']['mae'])/result['metrics']['old']['mae']) if result['metrics']['old']['mae'] not in (None,0) else None
    summaries.append(record)
    if is_primary:primary.append(record)
    comparison=result if is_primary else compare_scores(human,scores('old__'+LEADERS[construct]),scores('new__'+tag),speakers,bootstrap=args.bootstrap,seed=args.seed,comparisons=210)
    details.append({'construct':construct,'method':m,'family':f,'comparison':'against_previous_leader','reference_configuration':'old__'+LEADERS[construct],**comparison})
    leader_record={'Construct':construct,'NewMethod':m,'NewFamily':f,'PreviousLeader':LEADERS[construct],'N':comparison['n'],'Speakers':comparison['n_speakers']}
    for metric in ('spearman','qwk','mae'):
     leader_record['PreviousLeader_'+metric]=comparison['metrics']['old'][metric];leader_record['New_'+metric]=comparison['metrics']['new'][metric];leader_record['Delta_'+metric]=comparison['deltas'][metric];leader_record['Delta_'+metric+'_95CI']=str(comparison['bootstrap'][metric]['ci_95'])
    against_leaders.append(leader_record)
 csvwrite(out/'against_previous_leaders.csv',against_leaders);csvwrite(out/'matched_comparisons.csv',summaries);csvwrite(out/'previous_leaders_comparison.csv',primary);atomic(out/'paired_statistics.json',details)
 lines=['# Old versus new speech representations','',f'Human reference: arithmetic mean of all three raters. N varies only with complete-case availability; empty rows are excluded. Bootstrap seed {args.seed}.','', '| Construct | Family / method | N | Old rho | New rho | Old QWK | New QWK | Old MAE | New MAE |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 def fmt(x):return '—' if x is None else f'{x:.4f}'
 for r in primary:lines.append('| '+ ' | '.join([r['Construct'],r['Family']+' / '+r['Method'],str(r['N'])]+[fmt(r[k]) for k in ['Old_spearman','New_spearman','Old_qwk','New_qwk','Old_mae','New_mae']])+' |')
 lines+=['','The primary table preserves the previous accuracy and fluency family/method choices. Its paired difference intervals are in previous_leaders_comparison.csv; adjusted intervals cover six metrics (2 constructs × 3 metrics).','', 'All 35 matched family/method comparisons are in matched_comparisons.csv. against_previous_leaders.csv compares every new configuration against the previous leader for that construct. Positive deltas favor new representations for Spearman/QWK; negative deltas favor new representations for MAE. MAE is on the 0–100 scale.','', 'QWK uses integer categories 0–100, rounding half up after clipping only machine predictions. Spearman and MAE retain raw predictions. No fitted calibration is used.','', 'The full sweep is exploratory: individual 95% intervals are not simultaneous guarantees. The JSON includes multiplicity-adjusted intervals but flags under-resolved bootstrap tails; do not interpret those as evidence of significance. Treat meaningful magnitude and uncertainty separately.','', 'Default clustering treats each distinct Drive ID as a speaker, as in the previous Stella evaluation. Use --speaker-column if any speaker supplies multiple recordings. All human ratings remain local.']
 (out/'comparison_summary.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def acquire_lock(out):
 handle=(out/'.client.lock').open('a+b')
 try:
  if os.name=='nt':
   import msvcrt
   handle.seek(0);handle.write(b'0');handle.flush();handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
  else:
   import fcntl
   fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except OSError:
  handle.close();raise ValueError('Another client is using this output folder. Keep one running copy.')
 return handle

def main():
 os.umask(0o077)
 p=argparse.ArgumentParser(description='Evaluate all 35 old/new ridge combinations once per Stella recording; resume safely.')
 p.add_argument('--csv',type=Path,default=Path('stella305.csv'));p.add_argument('--audio',type=Path,default=Path('stella'));p.add_argument('--output',type=Path,default=Path('stella_layer_evaluation'));p.add_argument('--token-file',type=Path);p.add_argument('--base-url',default='http://100.79.147.115:8778');p.add_argument('--reference',type=Path);p.add_argument('--stats-only',action='store_true');p.add_argument('--retry-failed',action='store_true');p.add_argument('--retry-expired',action='store_true');p.add_argument('--bootstrap',type=int,default=2000);p.add_argument('--seed',type=int,default=2026);p.add_argument('--speaker-column');p.add_argument('--skip-stats',action='store_true');a=p.parse_args()
 if a.bootstrap<100:raise ValueError('Use at least 100 bootstrap samples; 2000 or more is recommended.')
 a.output.mkdir(parents=True,exist_ok=True);run_lock=acquire_lock(a.output);reference=a.reference.read_text(encoding='utf-8-sig').strip() if a.reference else STELLA
 rows,ids,fields=load_rows(a.csv)
 if a.speaker_column and a.speaker_column not in fields:raise ValueError('Speaker column not found')
 run={'dataset_sha256':hashlib.sha256(a.csv.read_bytes()).hexdigest(),'profile':PROFILE,'bundle_sha256':EXPECTED_BUNDLE,'reference_sha256':hashlib.sha256(reference.encode()).hexdigest(),'base_url':a.base_url.rstrip('/')}
 runfile=a.output/'run.json'
 if runfile.exists() and json.loads(runfile.read_text())!=run:raise ValueError('Output folder belongs to another input CSV, reference, endpoint or bundle. Use another --output folder.')
 atomic(runfile,run);pf=a.output/'profile.json'
 if a.stats_only:
  if not pf.exists():raise ValueError('No saved API profile; run evaluation first.')
  profile=json.loads(pf.read_text())
  if profile.get('bundle_sha256')!=EXPECTED_BUNDLE:raise ValueError('Saved profile belongs to another bundle')
 else:
  tokenfile=a.token_file
  if tokenfile is None:
   candidates=[p for p in [Path('client-token'),Path('client-token.txt')] if p.is_file()]
   if len(candidates)!=1:raise ValueError('Keep one client-token file here or specify --token-file.')
   tokenfile=candidates[0]
  token=tokenfile.read_text().strip()
  if len(token)<24 or any(c.isspace() for c in token):raise ValueError('Token file must contain the raw token only.')
  client=Client(run['base_url'],token);profile=client.call('/v3/profile')
  if profile.get('bundle_sha256')!=EXPECTED_BUNDLE or profile.get('profile')!=PROFILE:raise ValueError('API bundle differs from this client. Obtain the matching client before continuing.')
  atomic(pf,profile);matched=match_audio(a.audio,ids);print(f'{len(rows)} rows; {len(matched)} uniquely matched recordings; {len(rows)-len(matched)} missing. 35 old + 35 new configurations per recording.',flush=True)
  durations=[]
  for i,(row,rid) in enumerate(zip(rows,ids),1):
   if rid not in matched:print(f'[{i}/{len(rows)}] MISSING audio match',flush=True);continue
   statefile=a.output/'requests'/(rid+'.json');before=time.monotonic();print(f'[{i}/{len(rows)}] {matched[rid].name}',flush=True)
   state=obtain(client,matched[rid],reference,statefile,profile,a.retry_failed,a.retry_expired)
   elapsed=time.monotonic()-before
   if state.get('state')=='completed' and elapsed>5:durations.append(elapsed)
   _,n=assemble(rows,ids,fields,a.output,profile)
   eta=f' | approximate remaining {np.mean(durations)*(len(rows)-i)/3600:.1f} h' if durations else ''
   print(f'  Overall: {n}/{len(rows)} complete{eta}',flush=True)
 values,n=assemble(rows,ids,fields,a.output,profile);print(f'Saved {a.output}: {n}/{len(rows)} complete. Existing evaluation folders were not changed.',flush=True)
 if not a.skip_stats:statistics(rows,ids,values,a.output,a)
 print('Finished. '+('Statistics skipped; run --stats-only later.' if a.skip_stats else 'See comparison_summary.md, previous_leaders_comparison.csv and matched_comparisons.csv.'),flush=True)

if __name__=='__main__':
 try:main()
 except KeyboardInterrupt:print('\nStopped safely. Rerun the same command to resume.');sys.exit(130)
 except Exception as exc:print('\nSTOPPED:',str(exc),'\nSaved requests are preserved. Rerun the same command after resolving the issue.');sys.exit(1)
