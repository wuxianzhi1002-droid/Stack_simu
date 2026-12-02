from __future__ import annotations
import csv,hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path.cwd();spec=importlib.util.spec_from_file_location('route_c_engine_v10',HERE/'route_c_engine_v10.py');E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E)

def main():
 rows=[]; manifests=[];m44=None
 with threadpool_limits(limits=1):
  for dist in (100.,150.,200.,300.,450.):
   ctx=E.context(dist);scene=E.build_scene(ctx);sp=E.save_scene(ctx,scene,f'routec_layout_sweep_d{int(dist)}mm');m44=next(x for x in ctx['intervals'] if x['m']==44);waves=[(131,200.),(65,400.),(44,float(np.nextafter(m44['hi'],m44['lo'])))]
   for idx,(m,wave) in enumerate(waves,1):
    t0=time.time();rec=E.trace_condition(ctx,scene,m,wave);raw=E.write_condition_raw(scene,rec,m,wave,f'routec_layout_sweep_d{int(dist)}mm');summary={'task_id':E.TASK_ID,'candidate_id':f'f75_D25_entry_to_grating_{dist:g}mm','order':m,'wavelength_nm':wave,'rays':len(scene['fiber_id']),'raw_file':raw.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'elapsed_s':time.time()-t0,'entry_acceptance_by_fiber':{str(f):float(scene['weight_after_OAP'][scene['fiber_id']==f].sum()) for f in range(1,6)},'pregrating_weight_by_fiber':{str(f):float(scene['weight_after_front_mask'][scene['fiber_id']==f].sum()) for f in range(1,6)},'CCD_full_source_fraction_by_fiber':{str(f):float(rec['weight_by_surface'][scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'final_CCD_live_count':int(np.sum(rec['weight_by_surface'][:,-1]>0)),'loss_reasons':{str(k):int(np.sum(rec['loss_reason']==k)) for k in np.unique(rec['loss_reason'])},'return_OAP':int(rec['entrance_OAP_return_intersection'].sum()),'return_prism':int(rec['return_prism_intersection'].sum())}
    (HERE/'checkpoints'/f'layout_distance_sweep_d{int(dist)}_condition{idx}_v1.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');manifests.append(summary);rows.append({'distance_mm':dist,'order':m,'wavelength_nm':wave,'total_CCD_full_source_fraction':sum(summary['CCD_full_source_fraction_by_fiber'].values()),'min_fiber_CCD_fraction':min(summary['CCD_full_source_fraction_by_fiber'].values()),'mean_fiber_CCD_fraction':np.mean(list(summary['CCD_full_source_fraction_by_fiber'].values())),'return_OAP':summary['return_OAP'],'return_prism':summary['return_prism'],'loss_reasons':json.dumps(summary['loss_reasons'],ensure_ascii=False)})
    print(json.dumps(summary,ensure_ascii=False),flush=True)
 with (HERE/'results'/'layout_entry_distance_uv_search_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 p=HERE/'checkpoints'/'layout_entry_distance_uv_search_v1.json';p.write_text(json.dumps({'task_id':E.TASK_ID,'distances_mm':[100,150,200,300,450],'conditions_per_distance':waves,'results':manifests},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'summary':str(p.relative_to(ROOT)),'candidate_count':5,'trace_count':len(manifests),'ray_histories':len(manifests)*7680},indent=2))
if __name__=='__main__':main()
