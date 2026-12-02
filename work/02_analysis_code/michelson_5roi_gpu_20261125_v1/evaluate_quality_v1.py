"""Conservative audit of collected nodes and reconstructed output, no hidden PASS."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';p=argparse.ArgumentParser();p.add_argument('--nodes',type=Path,required=True);p.add_argument('--recovery',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
fields=sorted(D.glob('field_*.json'));assert len(fields)==93;rows=[];failed=[]
for f in fields:
 w=float(f.stem.split('_')[1]);tag=('%09.3f'%w).replace('.','p');q=a.nodes/('wave_'+tag)
 try:
  rep=json.loads((q/'report.json').read_text());chk=sha(q/'node.npz');assert rep['node_sha256']==chk;assert rep['modes_polarizations']==50;assert abs(rep['weight_sum']-1)<1e-12;assert len(rep['inputs'])==50;assert len({(v['mode'],v['pol']) for v in rep['inputs']})==50;assert max(v['scan_error'] for v in rep['inputs'])<1e-3
  with np.load(q/'node.npz') as z:
   assert len(z['slow_opd_m'])==33 and all(np.all(np.isfinite(z[k])) for k in z.files)
  rows.append({'wavelength_nm':w,'node_sha256':chk,'max_scan_error':max(v['scan_error'] for v in rep['inputs']),'max_p0_edge_fraction':max(v['max_p0_edge_E2_fraction'] for v in rep['inputs']),'scan_node_counts':sorted(set(v['scan_nodes'] for v in rep['inputs']))})
 except Exception as ex:failed.append({'wavelength_nm':w,'error':repr(ex)})
r=json.loads((a.recovery/'report.json').read_text());conf=json.loads((B/'code/config.json').read_text());hold_error=max((max(x['arm_a_sample_reference_ratio_absolute_error']) for x in r['holdouts']),default=float('inf'));missing=set(map(str,[x['wavelength_nm'] for x in rows]))-set(r['nodes_sha256']); mismatches=[x['wavelength_nm'] for x in rows if r['nodes_sha256'].get(str(x['wavelength_nm']))!=x['node_sha256']];gate=conf['gates']['ratio_max_abs'];O.mkdir(parents=True);out={'scope':'Completeness and numerical evidence only. Historical field/GH convergence and real instrument remain unqualified. q<=0.006 is a numerical truncation; ghost omitted.','node_count':len(rows),'expected_node_count':93,'failed_nodes':failed,'recovery_sha256':{'report':sha(a.recovery/'report.json'),'data':sha(a.recovery/'data.npz')},'recovery_node_manifest_missing':sorted(missing),'recovery_node_hash_mismatches':mismatches,'wavelength_holdout_ratio_gate':gate,'wavelength_holdout_ratio_max_abs':hold_error,'wavelength_holdout_pass':hold_error<gate,'frequency_integration_evidence':r['integration_metrics'],'all_upstream_science_pass':False,'nodes':rows};(O/'quality.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='nodes'},indent=2))
