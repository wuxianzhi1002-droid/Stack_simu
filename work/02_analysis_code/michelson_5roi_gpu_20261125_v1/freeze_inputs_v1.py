"""Immutable stage-2 CPU/input/previous-checkpoint inventory; no rerun of old gates."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';C=ROOT/'work/02_analysis_code/michelson_5roi_20261124_v1'
sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'));from source_bridge import FROZEN,verify_sources
if O.exists():raise FileExistsError(O)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def entry(p):return {'path':str(p.relative_to(ROOT)).replace(chr(92),'/'),'size_bytes':p.stat().st_size,'sha256':sha(p)}
verify_sources();names=['pilot_svd_gram_mode_v2.py','pilot_svd_gram_mode_v3.py','p0_operator_v1.py','fast_relay_operator_v1.py','vector_fts_transfer_multi_v2.py','batch_svd_controller_v1.py','aggregate_gram_node_v3.py','fullband_fts_working_v1.py'];files=[C/n for n in names]+[B/'code/config.json',B/'code/model.py',B/'code/initial_plan.json',B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py',D/'instrument.json',D/'instrument.npz']+[B/'frozen_snapshot/work/02_analysis_code'/q for q in FROZEN]
for n in ['return_geometry_03/geometry.json','p0_support_scan_02/report.json','unified_geometry_02/geometry.json','folded_layout_02/layout.json','folded_plate_mapping_02/mapping.json','goal1_fullband_summary_01/report.json','batch_gh5_working_01/manifest.json','batch_gh5_working_01/ledger.jsonl']:files.append(R/n)
meta=sorted(D.glob('field_*.json'));fields=[]
if len(meta)!=93:raise ValueError('93 frozen fields required')
for m in meta:
 z=json.loads(m.read_text(encoding='utf8'));f=D/z['file'];e=entry(f)
 if e['sha256']!=z['sha256'] or len(z['source_tables']['5'])!=25:raise ValueError('frozen input mismatch '+str(m))
 fields.append({'wavelength_nm':z['wavelength_nm'],'field':e,'metadata':entry(m),'gh5_positions':25})
ledger=[json.loads(x) for x in (R/'batch_gh5_working_01/ledger.jsonl').read_text(encoding='utf8').splitlines()];quality=[x for x in ledger if x.get('event')=='quality'];reports=[]
for p in sorted(R.glob('batch_gram_*/report.json')):
 d=json.loads(p.read_text(encoding='utf8'));records=[]
 for pol in (0,1):
  rec=json.loads((p.parent/f'pol{pol}.json').read_text(encoding='utf8'));f=p.parent/f'pol{pol}.npz';e=entry(f)
  if e['sha256']!=rec['checkpoint_sha256']:raise ValueError('checkpoint hash mismatch '+str(f))
  records.append({'record':rec,'checkpoint':e})
 reports.append({'report':entry(p),'wavelength_nm':d['wavelength_nm'],'mode':d['mode'],'polarizations':records})
extra=[]
for n in ['pilot_400_mode22_01','pilot_200_mode00_v2_01','pilot_200_mode00_refined_01']:
 p=R/n/'report.json';d=json.loads(p.read_text());extra.append({'report':entry(p),'summary':d['summary']})
manifest={'scope':'Stage 2 immutable CPU/input audit only; prior historical qualification not rerun. No GPU scientific result.','cpu_and_configuration':[entry(p) for p in files],'fields':fields,'saved_batch_modes':reports,'prior_controls':extra,'recorded_quality_events':quality,'flagged_events':[q for q in quality if q['flag']],'ledger_last_event':ledger[-1]}
O.mkdir(parents=True);(O/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8');print(json.dumps({'fields':len(fields),'saved_batch_modes':len(reports),'recorded_quality_events':len(quality),'flagged_events':sum(q['flag'] for q in quality),'manifest_sha256':sha(O/'manifest.json')},indent=2))
