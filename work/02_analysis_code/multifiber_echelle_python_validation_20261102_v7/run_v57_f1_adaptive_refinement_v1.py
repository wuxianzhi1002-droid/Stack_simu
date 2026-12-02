from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, os, sys, time
from pathlib import Path
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
PLAN=RES/'v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json'
NODES=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
TRACE=CODE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py'
OUT=RES/'v57_f1_adaptive_refinement_v1'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest().upper()
def run():
 ap=argparse.ArgumentParser(description='Execute planned f1 full-core handoff and low-margin refinement; finite geometry only.')
 ap.add_argument('--run',action='store_true'); a=ap.parse_args()
 if not a.run: raise SystemExit('explicit --run required')
 if OUT.exists() and any(OUT.iterdir()): raise SystemExit(f'output exists and is nonempty: {OUT}')
 OUT.mkdir(parents=True,exist_ok=True)
 plan=json.loads(PLAN.read_text(encoding='utf-8'))
 if plan.get('status')!='f1_adaptive_geometry_refinement_plan_ready_not_run':raise SystemExit('plan status mismatch')
 spec=importlib.util.spec_from_file_location('f1_pilot_v4',TRACE); m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 src=json.loads(NODES.read_text(encoding='utf-8'))['nodes'];nodes=sorted([r for r in src if int(r['fiber'])==1],key=lambda x:int(x['node']))
 if len(nodes)!=37 or [int(x['node']) for x in nodes]!=list(range(1,38)):raise SystemExit('fiber1 source nodes are not 1..37')
 dirs,weights=m.w.angle_rule(2,8,0.00625)
 if len(dirs)!=16:raise SystemExit('expected 16 primary-NA directions')
 det=m.w.SURF['Fixed_8192_detector']
 meta={'identity':'v57 f1 adaptive refinement of selected handoffs/top corrected margin/band endpoints; finite geometry, not final acceptance','plan_sha256':sha(PLAN),'pilot_summary_sha256':plan['sources']['pilot_summary_sha256'],'schedule_sha256':plan['sources']['schedule_sha256'],'trace_runner_sha256':sha(TRACE),'wavefront_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'source_node_table_sha256':sha(NODES),'v57_zmx_sha256':sha(ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'),'sampling':{'core_nodes':37,'angular_rule':'angle_rule(2,8,0.00625)','direction_count':16,'wavelength_step_nm':0.0625,'orders':'selected order and m±1'},'limitations':'fiber1 only; schedule-selected handoffs and margins; finite angular/wavelength sampling; BODIES empty; no diffraction efficiency, PSF or FWHM'}
 mp=OUT/'manifest.json';mp.write_text(json.dumps({'metadata':meta,'tasks':plan['tasks']},indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 rows=OUT/'order_samples.jsonl';cp=OUT/'checkpoint.json'; started=time.time();completed=0;total=len(plan['tasks'])
 cp.write_text(json.dumps({'metadata':meta,'stage':'initialized','completed':0,'total':total},indent=2)+'\n',encoding='utf-8')
 try:
  for t in plan['tasks']:
   f=int(t['fiber']);lam=float(t['wavelength_nm']);order=int(t['order']);accepted=raw=exceptions=nonprop=0;weight_sum=0.;node_rows=[]
   for s in nodes:
    origin=m.np.array([float(s['field_x_mm']),float(s['field_y_mm']),0.],dtype=float);mask=0;states={}
    for j,d in enumerate(dirs):
     z=m.trace(origin,d,lam,order,det);state=z['state'];states[state]=states.get(state,0)+1
     if state=='in_array':mask|=1<<j
     elif state=='exception':exceptions+=1
     elif state=='nonpropagating_order':nonprop+=1
    nacc=mask.bit_count();raw+=nacc;accepted+=float(s['area_weight'])*nacc;weight_sum+=float(s['area_weight'])*len(dirs)
    node_rows.append({'node':int(s['node']),'area_weight':float(s['area_weight']),'accepted_directions':nacc,'accepted_mask_hex':format(mask,'04X'),'state_counts':states})
   rec={'fiber':f,'wavelength_nm':lam,'order':order,'reasons':t['reasons'],'brackets_nm':t.get('brackets_nm',[]),'area_weighted_fraction':accepted/weight_sum,'raw_accepted_over_592':raw,'total_rays':592,'nonpropagating_rays':nonprop,'unclassified_exception_rays':exceptions,'nodes':node_rows}
   with rows.open('a',encoding='utf-8') as fp:fp.write(json.dumps(rec,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');fp.flush()
   completed+=1
   if completed%10==0 or completed==total:
    temp=cp.with_suffix('.json.tmp');temp.write_text(json.dumps({'metadata':meta,'stage':'running','completed':completed,'total':total,'current':[f,lam,order],'rows_sha256':sha(rows),'elapsed_s':time.time()-started},indent=2)+'\n',encoding='utf-8');os.replace(temp,cp)
    print(json.dumps({'completed':completed,'total':total,'current':[f,lam,order],'elapsed_s':round(time.time()-started,1)},ensure_ascii=False),flush=True)
 except BaseException:
  raise
 summary={'status':'f1_adaptive_finite_geometry_refinement_complete','completed':completed,'total':total,'rows_sha256':sha(rows),'manifest_sha256':sha(mp),'metadata':meta,'interpretation':'Finite sampled geometry only; not all-band/five-fiber acceptance and not FWHM evidence.'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 temp=cp.with_suffix('.json.tmp');temp.write_text(json.dumps({'metadata':meta,'stage':'complete','completed':completed,'total':total,'rows_sha256':sha(rows),'manifest_sha256':sha(mp),'summary_sha256':sha(sp),'elapsed_s':time.time()-started},indent=2)+'\n',encoding='utf-8');os.replace(temp,cp)
 print(json.dumps({'stage':'complete','summary_sha256':sha(sp)},indent=2))
if __name__=='__main__':run()
