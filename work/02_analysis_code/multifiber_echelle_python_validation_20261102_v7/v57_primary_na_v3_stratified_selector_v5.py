from __future__ import annotations
import hashlib, json, argparse, math
from pathlib import Path
ROOT=Path.cwd()
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
OUT=BASE/'v57_primary_na_v3_stratified_selector_v5'
SOURCES={
 'v1':BASE/'v57_primary_na_handoff_angular_refine_v1'/'groups.jsonl',
 'v2':BASE/'v57_primary_na_handoff_midpoints_angular_refine_v2'/'groups.jsonl',
}
PITCH_MM=.009; DET_HALF_MM=36.864

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest().upper()
def read_snapshot(path:Path,fixed=None):
 size=int(fixed['complete_prefix_bytes']) if fixed else path.stat().st_size
 with path.open('rb') as f: raw=f.read(size)
 if len(raw)!=size: raise RuntimeError(f'could not read frozen byte prefix: {path}')
 end=raw.rfind(b'\n')
 prefix=raw[:end+1] if end>=0 else b''
 if fixed and (len(prefix)!=size or sha(prefix)!=fixed['prefix_sha256']): raise RuntimeError(f'frozen prefix SHA mismatch: {path}')
 rows=[]
 for line in prefix.splitlines():
  if line.strip(): rows.append(json.loads(line))
 return rows,{'path':str(path.relative_to(ROOT)).replace('\\','/'),'captured_size_bytes':size,'complete_prefix_bytes':len(prefix),'trailing_partial_bytes':size-len(prefix),'complete_rows':len(rows),'prefix_sha256':sha(prefix)}

def metrics(r):
 assigned={int(k) for k,v in r['candidate_order_assignments'].items() if v}; margins=[]; accepted=[]; total=0; no_intersection=0
 for n in r['nodes']:
  for family,nfield in (('interior_results','interior_direction_count'),('boundary_results','boundary_direction_count')):
   count=int(r[nfield])
   for i in range(count):
    vals=[o[family][i] for o in n['orders'] if int(o['order']) in assigned]
    total+=1
    accepted.append(any(x['state']=='in_array' for x in vals))
    mm=[(DET_HALF_MM-max(abs(float(x['detector_xy_mm'][0])),abs(float(x['detector_xy_mm'][1]))))/PITCH_MM for x in vals if x.get('detector_xy_mm')]
    if mm:margins.append(max(mm))
    else:no_intersection+=1
 return min(margins,default=None),sum(accepted)/total if total else None,sorted(assigned),no_intersection

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--from-manifest',type=Path);args=ap.parse_args()
 frozen={}
 if args.from_manifest:frozen=json.loads(args.from_manifest.read_text(encoding='utf-8')).get('source_prefixes',{})
 OUT.mkdir(parents=True,exist_ok=True);rows=[];srcmeta={}
 for name,path in SOURCES.items():
  if not path.exists():continue
  data,meta=read_snapshot(path,frozen.get(name));srcmeta[name]=meta
  for r in data:
   margin,frac,orders,no_intersection=metrics(r)
   rows.append({'key':r['key'],'fiber':int(r['fiber']),'wavelength_nm':float(r['wavelength_nm']),'source_mode':r['source_mode'],'roles':r.get('roles',[]),'assigned_orders':orders,'corrected_min_candidate_union_margin_px':margin,'finite_sample_union_fraction':frac,'no_detector_intersection_directions':no_intersection,'total_candidate_union_directions':sum(int(r[k]) for k in ('interior_direction_count','boundary_direction_count'))*len(r['nodes']),'source_scan':name})
 selected={}
 def add(r,reason):
  if not r:return
  k=tuple(r['key']);v=selected.setdefault(k,{**r,'selection_reasons':[]})
  if reason not in v['selection_reasons']:v['selection_reasons'].append(reason)
 for fiber in range(1,6):
  edges=sorted((r for r in rows if r['fiber']==fiber and r['source_mode']=='full37' and any('band_edge' in x for x in r['roles'])),key=lambda r:r['wavelength_nm'])
  if edges:
   add(edges[0],'low_band_edge');add(edges[-1],'high_band_edge')
  hs=[r for r in rows if r['fiber']==fiber and any('handoff' in x for x in r['roles']) and 200.25<r['wavelength_nm']<599.75]
  for lo,hi,label in ((200.25,300,'handoff_200_300'),(300,400,'handoff_300_400'),(400,500,'handoff_400_500'),(500,599.75,'handoff_500_600')):
   cand=[r for r in hs if lo<r['wavelength_nm']<=hi]
   if cand:add(min(cand,key=lambda r:(r['finite_sample_union_fraction'] if r['finite_sample_union_fraction'] is not None else 0.0,r['corrected_min_candidate_union_margin_px'] if r['corrected_min_candidate_union_margin_px'] is not None else float('inf'))),label)
  mins=[r for r in rows if r['fiber']==fiber and r['source_mode']=='full37' and any('minimum' in x for x in r['roles'])]
  if mins:add(min(mins,key=lambda r:(r['finite_sample_union_fraction'] if r['finite_sample_union_fraction'] is not None else 0.0,r['corrected_min_candidate_union_margin_px'] if r['corrected_min_candidate_union_margin_px'] is not None else float('inf'))),'lowest_margin_full37')
 # Report edge coverage independently; a sampled high wavelength is not a verified endpoint unless exactly 600nm.
 byfiber={}
 for fiber in range(1,6):
  vals=sorted({r['wavelength_nm'] for r in rows if r['fiber']==fiber and r['source_mode']=='full37' and any('band_edge' in x for x in r['roles'])})
  byfiber[str(fiber)]={'edge_lambda_min_nm':min(vals) if vals else None,'edge_lambda_max_nm':max(vals) if vals else None,'has_200nm':200.0 in vals,'has_600nm':600.0 in vals}
 missing=[{'fiber':int(f),'missing':([x for x,ok in (('200nm',v['has_200nm']),('600nm',v['has_600nm'])) if not ok])} for f,v in byfiber.items() if not(v['has_200nm'] and v['has_600nm'])]
 result={'identity':'v57 primary-NA critical group selector v5; includes top50_minimum roles; fixed byte-prefix; every scheduled direction is in coverage denominator; no-intersection margin is null and counted separately','task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','source_prefixes':srcmeta,'selection_rule':'per fiber: full37 low/high band edge, lowest-margin handoff in each available 100nm band bin (excluding endpoints), and lowest-margin full37 minimum_margin; duplicate keys merge reasons','fibers_edge_coverage':byfiber,'missing_edge_coverage':missing,'complete_five_fiber_two_edge_coverage':not missing,'selected_count':len(selected),'selected_groups':sorted(selected.values(),key=lambda r:(r['fiber'],r['wavelength_nm'],r['source_mode'])),'limitations':'finite sampled candidate-order geometry only; no continuous-NA bound, order efficiency, diffraction or physical-body obstruction. Every node-direction enters coverage denominator; absent detector coordinates count as rejected and are counted separately. Margin is null if no candidate order has detector intersection. sentinel5 handoffs require explicit full37 promotion for full-core validation.'}
 out=OUT/'candidate_selection_manifest.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'manifest':str(out.relative_to(ROOT)),'selected_count':len(selected),'complete_edges':not missing,'missing':missing,'source_prefixes':srcmeta},ensure_ascii=False))
if __name__=='__main__':main()
