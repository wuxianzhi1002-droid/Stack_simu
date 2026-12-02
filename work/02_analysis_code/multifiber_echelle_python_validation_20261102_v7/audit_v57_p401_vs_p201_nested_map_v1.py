#!/usr/bin/env python3
"""Compare nested p401 and p201 detector-pixel maps for the v57 anchor."""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
import numpy as np

ROOT=Path.cwd()
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6'
P401=BASE/'f5_365.5nm_m61_nr32_np64_p401_s3'
P201=BASE/'f5_365.5nm_m61_nr32_np64_p201_s3'

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def stat(p):
 s=p.stat();return s.st_size,s.st_mtime_ns
def main():
 cp=P401/'checkpoint.json'; s0=stat(cp); b=cp.read_bytes(); d=json.loads(b.decode('utf-8')); s1=stat(cp)
 if s0!=s1:raise SystemExit('p401 checkpoint changed during read')
 cp_nodes={int(r['node']):r for r in d['node_results']}
 done=sorted(int(n) for n in d['completed_nodes'])
 if done!=sorted(cp_nodes):raise SystemExit('p401 checkpoint index mismatch')
 p201_result=P201/'result.json'; p201_doc=json.loads(p201_result.read_text(encoding='utf-8'))
 if p201_doc.get('n_completed')!=37 or p201_doc.get('total_nodes')!=37:raise SystemExit('p201 anchor is not 37/37')
 p201_cp=P201/'checkpoint.json'; p201_cp_doc=json.loads(p201_cp.read_text(encoding='utf-8'))
 p201_nodes={int(r['node']):r for r in p201_cp_doc['node_results']}
 if len(p201_nodes)!=37:raise SystemExit('p201 checkpoint does not contain all nodes')
 wsum=0.; p401_total=0.; p201_total=0.; nested_total=0.; edge_total=0.; rows=[]; exact=True; max_abs=0.; max_rel=0.
 for nid in done:
  f401=P401/f'node_{nid:02d}.npz'; f201=P201/f'node_{nid:02d}.npz'
  with np.load(f401,allow_pickle=False) as a, np.load(f201,allow_pickle=False) as z:
   m401=a['pixel_map']; m201=z['pixel_map']; ix401=a['pixel_x_index']; ix201=z['pixel_x_index']; iy401=a['pixel_y_index']; iy201=z['pixel_y_index']
   if m401.shape!=(401,401) or m201.shape!=(201,201):raise SystemExit('unexpected pixel shape')
   xidx=np.searchsorted(ix401,ix201); yidx=np.searchsorted(iy401,iy201)
   if np.any(xidx>=len(ix401)) or np.any(yidx>=len(iy401)) or not np.array_equal(ix401[xidx],ix201) or not np.array_equal(iy401[yidx],iy201):raise SystemExit('p201 indices are not nested in p401')
   crop=m401[np.ix_(yidx,xidx)]
   delta=np.abs(crop-m201); ab=float(delta.max()); rel=float(np.max(delta/np.maximum(np.abs(m201),1e-300)))
   iseq=bool(np.array_equal(crop,m201)); exact &= iseq; max_abs=max(max_abs,ab);max_rel=max(max_rel,rel)
   weight=float(a['area_weight'])
   if not math.isclose(weight,float(z['area_weight']),rel_tol=0,abs_tol=1e-15):raise SystemExit('source weight mismatch')
   s401=float(m401.sum());s201=float(m201.sum());se=float((m401[0].sum()+m401[-1].sum()+m401[1:-1,0].sum()+m401[1:-1,-1].sum()))
   wsum+=weight;p401_total+=weight*s401;p201_total+=weight*s201;nested_total+=weight*float(crop.sum());edge_total+=weight*se
   rows.append({'node':nid,'area_weight':weight,'overlap_bitwise_equal':iseq,'max_abs_pixel_delta':ab,'max_relative_pixel_delta':rel,
      'p401_sum':s401,'p201_sum':s201,'p401_to_p201_power_ratio':s401/s201 if s201 else None,
      'p401_border_fraction':se/s401 if s401 else None,'p401_npz_sha256':sha(f401),'p201_npz_sha256':sha(f201)})
 s2=stat(cp)
 if s2!=s1:raise SystemExit('p401 checkpoint changed after reading inputs; snapshot invalid')
 out={'identity':'v57 p401/p201 nested pixel-area response comparison; partial p401 core allowed only as diagnostic',
  'p401_checkpoint_sha256':hashlib.sha256(b).hexdigest().upper(),'p401_checkpoint_nbytes':len(b),'p401_completed_nodes':done,'p401_total_nodes':int(d['metadata']['core_nodes_total']),
  'p201_checkpoint_sha256':sha(p201_cp),'p201_result_sha256':sha(p201_result),'p201_nodes':len(p201_nodes),
  'p401_runner_inputs':d['metadata'].get('input_sha256'),'p201_runner_inputs':p201_doc['metadata'].get('input_sha256'),
  'shared_pixel_index_grids_identical':True,'shared_101_or_201_pixel_overlap_bitwise_equal':exact,
  'max_abs_overlap_intensity_delta':max_abs,'max_relative_overlap_intensity_delta':max_rel,
  'completed_source_weight_sum':wsum,'missing_source_weight_fraction':max(0.,1.-wsum),
  'area_weighted_p401_to_p201_integrated_power_ratio':p401_total/p201_total,
  'area_weighted_p201_nested_crop_to_p201_total_ratio':nested_total/p201_total,
  'area_weighted_p401_border_fraction':edge_total/p401_total,
  'nodes':rows,
  'limitations':['p401 currently partial core if fewer than 37 nodes; missing source weights are not imputed.',
   'Nested crop equality validates local map consistency only; neither crop is the full detector.',
   'No calibration-frozen extraction operator, wavelength/NA convergence, or full-band resolution bound.',
   'No physical solid bodies, diffraction efficiency, coatings, or polarization weighting.'],
  'status':'DIAGNOSTIC_ONLY_NOT_ACCEPTANCE'}
 outdir=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_vs_p201_nested_map_audit_v1'
 outdir.mkdir(parents=True,exist_ok=True); op=outdir/'nested_map_audit.json';op.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(op.relative_to(ROOT)).replace('\\','/'),'sha256':sha(op),'p401_nodes':len(done),'overlap_exact':exact,'power_ratio':out['area_weighted_p401_to_p201_integrated_power_ratio'],'p401_border_fraction':out['area_weighted_p401_border_fraction'],'missing_weight':out['missing_source_weight_fraction']},indent=2))
if __name__=='__main__':main()
