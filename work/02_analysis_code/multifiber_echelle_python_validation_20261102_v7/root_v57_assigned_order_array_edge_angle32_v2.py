#!/usr/bin/env python3
"""Bracket per-ray active-array edge crossings at adaptive assigned-order handoffs."""
import hashlib,importlib.util,json,math,sys
from pathlib import Path
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUNNER=CODE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py'; NODEFILE=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/edge_root_audit_angle32.json'
CASES=[{'order':97,'lo':226.9375,'hi':227.0},{'order':96,'lo':229.25,'hi':229.3125}]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
 spec=importlib.util.spec_from_file_location('pilot_v4_edge_root',RUNNER);pilot=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pilot;spec.loader.exec_module(pilot)
 w=pilot.w;det=w.SURF['Fixed_8192_detector'];dirs,_=w.angle_rule(2,16,pilot.PRIMARY_NA)
 table=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes'];nodes=sorted((x for x in table if int(x['fiber'])==1),key=lambda x:int(x['node']))
 if len(dirs)!=32 or len(nodes)!=37:raise RuntimeError('sample dimensions changed')
 all_results=[]
 for case in CASES:
  m=case['order'];lo0=case['lo'];hi0=case['hi'];crossings=[];lowstates={};highstates={}
  for src in nodes:
   origin=[float(src['field_x_mm']),float(src['field_y_mm']),0.]
   for j,d in enumerate(dirs):
    rl=pilot.trace(origin,d,lo0,m,det);rh=pilot.trace(origin,d,hi0,m,det)
    lowstates[(int(src['node']),j)]=rl;highstates[(int(src['node']),j)]=rh
    if rl['state']=='outside_array' and rh['state']=='in_array':
     a=lo0;b=hi0;ra=rl;rb=rh;iters=0
     while b-a>1e-8 and iters<40:
      mid=(a+b)/2;rm=pilot.trace(origin,d,mid,m,det)
      if rm['state']=='in_array':b=mid;rb=rm
      elif rm['state']=='outside_array':a=mid;ra=rm
      else:raise RuntimeError(f'nonmonotone/loss state for m{m}, node{src["node"]}, dir{j}, λ{mid}: {rm["state"]}')
      iters+=1
     crossings.append({'node':int(src['node']),'direction_index':j,'outside_at_lo':rl['state'],'inside_at_hi':rh['state'],'lambda_outside_nm':a,'lambda_inside_nm':b,'bracket_width_nm':b-a,'outside_margin_mm':ra['array_edge_margin_mm'],'inside_margin_mm':rb['array_edge_margin_mm'],'iterations':iters})
  if not crossings:raise RuntimeError(f'no edge crossings found for m{m}')
  lamstar=max(x['lambda_inside_nm'] for x in crossings);delta=1e-7
  verify={}
  for label,lam in [('before',lamstar-delta),('after',lamstar+delta)]:
   counts={};minmm=(math.inf,None)
   for src in nodes:
    origin=[float(src['field_x_mm']),float(src['field_y_mm']),0.]
    for j,d in enumerate(dirs):
     r=pilot.trace(origin,d,lam,m,det);counts[r['state']]=counts.get(r['state'],0)+1
     mm=r.get('array_edge_margin_mm')
     if mm is not None and float(mm)<minmm[0]:minmm=(float(mm),(int(src['node']),j,r['state']))
   verify[label]={'wavelength_nm':lam,'state_counts':counts,'minimum_finite_margin_mm':None if not math.isfinite(minmm[0]) else minmm[0],'minimum_margin_location':minmm[1]}
  all_results.append({'order':m,'coarse_refinement_bracket_nm':[lo0,hi0],'crossing_ray_count':len(crossings),'crossing_rays':sorted(crossings,key=lambda x:x['lambda_inside_nm']),'maximum_sampled_ray_threshold_nm':max(x['lambda_inside_nm'] for x in crossings),'min_bisection_bracket_width_nm':min(x['bracket_width_nm'] for x in crossings),'max_bisection_bracket_width_nm':max(x['bracket_width_nm'] for x in crossings),'independent_near_boundary_checks':verify})
 result={'identity':'v57 fiber1 fixed-ray active-array edge roots for candidate-order segment transitions','method':'bisection on unchanged v57 geometric ray model; 37 core nodes x 32 nested NA directions (azimuth doubled); active detector square boundary only','input_sha256':{'runner':sha(RUNNER),'trace_code':sha(CODE/'wavefront_huygens_pilot.py'),'source_node_table':sha(NODEFILE)},'cases':all_results,'status':'PASS' if all(x['min_bisection_bracket_width_nm']<=1e-8 and x['max_bisection_bracket_width_nm']<=1e-8 for x in all_results) else 'FAIL','limits':['Root brackets are for the finite sampled source/NA set and ray model; they do not bound unsampled core, NA, wavelength, manufacturing, or mechanical effects.','Does not determine whether every candidate order is required or merely one order must provide coverage.','No diffraction, extraction or FWHM validation.']}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(OUT.relative_to(ROOT)),'sha256':sha(OUT),'status':result['status'],'cases':[{'order':x['order'],'crossing_rays':x['crossing_ray_count'],'threshold_nm':x['maximum_sampled_ray_threshold_nm'],'bracket_width_nm':x['max_bisection_bracket_width_nm'],'checks':x['independent_near_boundary_checks']} for x in all_results]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
