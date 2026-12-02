from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def ncompleted(d):
 if d.get('n_completed') is not None:return int(d['n_completed'])
 n=d.get('completed_nodes',-1);return len(n) if isinstance(n,list) else int(n)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--operator-manifest',type=Path,required=True);ap.add_argument('--result',type=Path,required=True);ap.add_argument('--role',required=True);ap.add_argument('--output-jsonl',type=Path,required=True);ap.add_argument('--handoff-id',type=int);z=ap.parse_args()
 op=json.loads(z.operator_manifest.read_text(encoding='utf-8'));oh=sha(z.operator_manifest);d=json.loads(z.result.read_text(encoding='utf-8'));m=d['metadata'];fiber=int(m['fiber']);order=int(m['order']);lam=float(m['wavelength_nm']);rows=op['holdout_rows'] if z.role.endswith('holdout') else op['calibration_rows'];matches=[r for r in rows if int(r['fiber'])==fiber and int(r['order'])==order and float(r['wavelength_nm'])==lam and r['role']==z.role and r.get('handoff_id')==z.handoff_id]
 if len(matches)!=1:raise ValueError(f'expected exactly one matching schedule key; found {len(matches)} for f{fiber}/m{order}/{lam}/{z.role}/h{z.handoff_id}')
 if ncompleted(d)!=37:raise ValueError(f'response is not full 37/37 core: {ncompleted(d)}')
 if 'coarse_detector_center_local_mm' not in m or 'dispersion_vector_local' not in m:raise ValueError('independently calibrated centerline/tangent missing from result metadata')
 ih=m.get('input_sha256',{});required={'v57_zmx':'zmx','source_node_table':'v60_source_node_table','wavefront_model':'wavefront_trace_code'}
 for response_key,op_key in required.items():
  if ih.get(response_key)!=op['input_hashes'][op_key]:raise ValueError(f'input hash mismatch for {response_key}: {ih.get(response_key)} vs operator {op["input_hashes"][op_key]}')
 allowed_runner={op['input_hashes'][k] for k in ('cpu_calibration_response_v1_runner','cpu_calibration_response_v2_runner','cpu_fullcore_v6_runner','gpu_fullcore_runner')}
 if ih.get('runner') not in allowed_runner:raise ValueError('response runner hash is not listed in operator manifest input hashes')
 rec={**matches[0],'response_id':f"f{fiber}_m{order}_{lam:g}_{z.role}_h{z.handoff_id if z.handoff_id is not None else 'na'}",'result_path':str(z.result.resolve()),'result_sha256':sha(z.result),'operator_manifest_sha256':oh,'response_input_hashes':ih,'core_nodes':ncompleted(d),'roi_shape':m.get('fixed_roi_pixel_shape'),'pixel_pitch_um':m.get('pixel_pitch_um'),'centerline_local_mm':m.get('coarse_detector_center_local_mm'),'centerline_residual_um':m.get('calibration_center_holdout_residual_um'),'response_status':d.get('status')}
 z.output_jsonl.parent.mkdir(parents=True,exist_ok=True);key=(fiber,order,lam,z.role,z.handoff_id)
 if z.output_jsonl.exists():
  for line in z.output_jsonl.read_text(encoding='utf-8').splitlines():
   if not line.strip():continue
   old=json.loads(line);oldkey=(int(old['fiber']),int(old['order']),float(old['wavelength_nm']),old['role'],old.get('handoff_id'))
   if oldkey==key:raise ValueError(f'duplicate response manifest key: {key}')
 with z.output_jsonl.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
 print(json.dumps({'registered':rec['response_id'],'result_sha256':rec['result_sha256'],'operator_manifest_sha256':oh,'response_manifest':str(z.output_jsonl)},ensure_ascii=False))
if __name__=='__main__':main()