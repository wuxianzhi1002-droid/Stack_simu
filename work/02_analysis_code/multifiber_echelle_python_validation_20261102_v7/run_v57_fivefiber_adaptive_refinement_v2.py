from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
NODES=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
TRACE=CODE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py'
SCHEDULE=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
ZMX=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
def sha_file(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write_atomic(p,obj):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8');os.replace(tmp,p)
def run():
 ap=argparse.ArgumentParser(description='Run the manifest-selected five-fiber full37 finite-geometry refinement.')
 ap.add_argument('--selection-manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--run',action='store_true');ap.add_argument('--checkpoint-every',type=int,default=25)
 a=ap.parse_args()
 if not a.run:raise SystemExit('explicit --run required')
 manifest_path=a.selection_manifest.resolve();out=a.output.resolve()
 if not manifest_path.is_file():raise SystemExit(f'missing selection manifest: {manifest_path}')
 if a.checkpoint_every<1:raise SystemExit('checkpoint interval must be positive')
 selection=json.loads(manifest_path.read_text(encoding='utf-8'))
 if not selection.get('status','').startswith('PREPARED_FROM_COMPLETE_SCAN'):raise SystemExit('selection manifest not prepared from a completed bound scan')
 tasks=selection.get('candidate_selection',{}).get('task_keys',[])
 keys=[(int(t['fiber']),float(t['wavelength_nm']),int(t['order'])) for t in tasks]
 if len(keys)!=len(set(keys)) or not keys:raise SystemExit('empty or duplicate task key list')
 if any(f not in range(1,6) or not 200<=lam<=600 or m not in range(37,112) for f,lam,m in keys):raise SystemExit('task key outside v57 scan domain')
 if selection['validated_grid']['rows']!=75375 or selection['inputs']['bound_prefix_rows']!=75375:raise SystemExit('selection is not bound to the complete all-order scan')
 bound_dir=ROOT/selection['inputs']['bound_prefix_dir'];bound_mp=bound_dir/'bound_prefix_manifest.json';bound_rows=bound_dir/'order_samples_checkpoint_bound.jsonl'
 if not bound_mp.is_file() or not bound_rows.is_file():raise SystemExit('bound-prefix data or manifest missing')
 if sha_file(bound_mp)!=selection['inputs']['bound_manifest_sha256']:raise SystemExit('bound manifest hash mismatch')
 bound_info=json.loads(bound_mp.read_text(encoding='utf-8'))
 if bound_info.get('bound_prefix_sha256')!=selection['inputs']['bound_prefix_sha256'] or bound_info.get('bound_prefix_rows')!=75375:raise SystemExit('bound-prefix metadata mismatch')
 if sha_file(bound_rows)!=selection['inputs']['bound_prefix_sha256']:raise SystemExit('bound-prefix data hash mismatch')
 if sha_file(manifest_path)!=selection['inputs'].get('selection_manifest_sha256',sha_file(manifest_path)) and selection['inputs'].get('selection_manifest_sha256'):
  raise SystemExit('manifest self hash does not match recorded value')
 if out.exists():
  if not out.is_dir():raise SystemExit(f'output path is not a directory: {out}')
  if any(out.iterdir()) and not (out/'manifest.json').exists():raise SystemExit(f'nonempty output without this runner manifest: {out}')
 else:out.mkdir(parents=True)
 spec=importlib.util.spec_from_file_location('adaptive_trace_v57',TRACE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 source=json.loads(NODES.read_text(encoding='utf-8'))['nodes']
 byf={f:sorted([q for q in source if int(q['fiber'])==f],key=lambda q:int(q['node'])) for f in range(1,6)}
 for f in range(1,6):
  if len(byf[f])!=37 or [int(q['node']) for q in byf[f]]!=list(range(1,38)):raise SystemExit(f'fiber {f} source node table invalid')
 dirs,dir_weights=m.w.angle_rule(2,8,0.00625)
 if len(dirs)!=16:raise SystemExit('primary NA direction count mismatch')
 det=m.w.SURF['Fixed_8192_detector'];rows=out/'order_samples.jsonl';cp=out/'checkpoint.json';mp=out/'manifest.json'
 meta={'identity':'v57 five-fiber full37 adaptive finite-geometry refinement; not continuous or optical acceptance','task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','selection_manifest_sha256':sha_file(manifest_path),'bound_prefix_sha256':selection['inputs']['bound_prefix_sha256'],'bound_manifest_sha256':sha_file(bound_mp),'schedule_sha256':sha_file(SCHEDULE),'trace_runner_sha256':sha_file(TRACE),'wavefront_sha256':sha_file(CODE/'wavefront_huygens_pilot.py'),'source_node_table_sha256':sha_file(NODES),'v57_zmx_sha256':sha_file(ZMX),'sampling':{'source_nodes':'v60 37 nodes per fiber with source area weights','angle_rule':'angle_rule(2,8,0.00625)','directions':16,'task_count':len(tasks)},'limitations':'finite selected task set and finite direction cells; BODIES empty; order efficiencies/diffraction/LSF not modeled'}
 if mp.exists():
  old=json.loads(mp.read_text(encoding='utf-8'))
  if old.get('metadata')!=meta or old.get('tasks')!=tasks:raise SystemExit('existing output manifest does not bind these exact inputs/tasks')
 else:write_atomic(mp,{'metadata':meta,'tasks':tasks})
 done=set();digest=hashlib.sha256();rows_count=0
 if rows.exists():
  with rows.open('rb') as f:
   for raw in f:
    if not raw.endswith(b'\n'):raise SystemExit('existing JSONL has partial final row; refusing unsafe resume')
    digest.update(raw);r=json.loads(raw);key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
    if key not in set(keys) or key in done:raise SystemExit(f'output has unknown/duplicate task: {key}')
    done.add(key);rows_count+=1
 if cp.exists():
  oldcp=json.loads(cp.read_text(encoding='utf-8'))
  if oldcp.get('metadata')!=meta or oldcp.get('completed')!=rows_count:raise SystemExit('checkpoint/output row mismatch')
 elif rows_count:raise SystemExit('rows exist but checkpoint missing')
 started=time.time();total=len(tasks);write_atomic(cp,{'metadata':meta,'stage':'running','completed':rows_count,'total':total,'rows_sha256':digest.hexdigest().upper(),'elapsed_s_before_resume':0})
 for t in tasks:
  f=int(t['fiber']);lam=float(t['wavelength_nm']);order=int(t['order']);key=(f,lam,order)
  if key in done:continue
  accepted_weight=0.;total_weight=0.;raw_accepted=nonprop=exceptions=0;node_rows=[]
  for s in byf[f]:
   origin=m.np.array([float(s['field_x_mm']),float(s['field_y_mm']),0.],dtype=float);mask=0;states={}
   for j,direction in enumerate(dirs):
    z=m.trace(origin,direction,lam,order,det);state=z['state'];states[state]=states.get(state,0)+1
    if state=='in_array':mask|=1<<j
    elif state=='nonpropagating_order':nonprop+=1
    elif state=='exception':exceptions+=1
   nacc=mask.bit_count();raw_accepted+=nacc;weight=float(s['area_weight']);accepted_weight+=weight*nacc;total_weight+=weight*len(dirs)
   node_rows.append({'node':int(s['node']),'area_weight':weight,'accepted_directions':nacc,'accepted_mask_hex':format(mask,'04X'),'state_counts':states})
  rec={'fiber':f,'wavelength_nm':lam,'order':order,'roles':t.get('roles',[]),'provenance':t.get('provenance',[]),'area_weighted_fraction':accepted_weight/total_weight,'raw_accepted_over_592':raw_accepted,'total_rays':592,'nonpropagating_rays':nonprop,'unclassified_exception_rays':exceptions,'nodes':node_rows}
  payload=(json.dumps(rec,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode('utf-8')
  with rows.open('ab') as fp:fp.write(payload);fp.flush()
  digest.update(payload);done.add(key);rows_count+=1
  if rows_count%a.checkpoint_every==0 or rows_count==total:
   write_atomic(cp,{'metadata':meta,'stage':'running','completed':rows_count,'total':total,'current':[f,lam,order],'rows_sha256':digest.hexdigest().upper(),'elapsed_s':time.time()-started})
   print(json.dumps({'completed':rows_count,'total':total,'current':[f,lam,order],'elapsed_s':round(time.time()-started,1)},ensure_ascii=False),flush=True)
 summary={'status':'five_fiber_adaptive_finite_geometry_refinement_complete','completed':rows_count,'total':total,'rows_sha256':digest.hexdigest().upper(),'manifest_sha256':sha_file(mp),'metadata':meta,'interpretation':'Finite selected geometry only; no continuous wavelength/NA bound, mechanical body obstruction, efficiencies, diffraction, W90 or FWHM.'}
 sp=out/'summary.json';write_atomic(sp,summary);write_atomic(cp,{'metadata':meta,'stage':'complete','completed':rows_count,'total':total,'rows_sha256':digest.hexdigest().upper(),'manifest_sha256':sha_file(mp),'summary_sha256':sha_file(sp),'elapsed_s':time.time()-started})
 print(json.dumps({'stage':'complete','completed':rows_count,'summary_sha256':sha_file(sp)},indent=2))
if __name__=='__main__':run()
