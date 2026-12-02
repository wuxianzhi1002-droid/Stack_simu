#!/usr/bin/env python3
"""Double azimuthal NA samples from 8 to 16 at refined fiber1 order handoffs."""
import hashlib,importlib.util,json,math,sys,time
from collections import Counter
from pathlib import Path
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUNNER=CODE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py';NODEFILE=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_angle32_check_v1';OUT.mkdir(parents=True,exist_ok=True)
CASES=[(97,[226.5,226.9375,226.94844649,227.0]),(96,[229.0,229.25,229.28638746,229.3125])]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
 spec=importlib.util.spec_from_file_location('pilot_v4_angle32',RUNNER);pilot=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pilot;spec.loader.exec_module(pilot)
 w=pilot.w;det=w.SURF['Fixed_8192_detector'];dirs,_=w.angle_rule(2,16,pilot.PRIMARY_NA)
 if len(dirs)!=32:raise RuntimeError(f'expected 32 directions, got {len(dirs)}')
 nodes=sorted((x for x in json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes'] if int(x['fiber'])==1),key=lambda x:int(x['node']))
 if len(nodes)!=37:raise RuntimeError('source node set changed')
 manifest={'identity':'v57 fiber1 NA direction refinement at m97/m96 handoff transitions','directions':32,'source_nodes':37,'cases':[{'order':m,'wavelengths_nm':ls} for m,ls in CASES],'inputs':{'runner':sha(RUNNER),'trace':sha(CODE/'wavefront_huygens_pilot.py'),'nodes':sha(NODEFILE)}}
 mp=OUT/'task_manifest.json';mraw=json.dumps(manifest,indent=2)+'\n'
 if mp.exists() and mp.read_text(encoding='utf-8')!=mraw:raise RuntimeError('manifest differs from existing output')
 if not mp.exists():mp.write_text(mraw,encoding='utf-8')
 rows=OUT/'order_samples.jsonl';cp=OUT/'checkpoint.json';done=set()
 if rows.exists():
  for line in rows.open(encoding='utf-8'):
   r=json.loads(line);done.add((int(r['order']),float(r['wavelength_nm'])))
 start=time.time();total=sum(len(ls) for _,ls in CASES)
 for m,lams in CASES:
  for lam in lams:
   if (m,float(lam)) in done:continue
   node_rows=[];counts=Counter();minmm=(math.inf,None)
   for src in nodes:
    origin=[float(src['field_x_mm']),float(src['field_y_mm']),0.];rays=[pilot.trace(origin,d,float(lam),m,det) for d in dirs];mask=0
    for j,r in enumerate(rays):
     counts[r['state']]+=1
     if r['state']=='in_array':mask|=1<<j
     mm=r.get('array_edge_margin_mm')
     if mm is not None and math.isfinite(float(mm)) and float(mm)<minmm[0]:minmm=(float(mm),(int(src['node']),j,r['state']))
    node_rows.append({'node':int(src['node']),'area_weight':float(src['area_weight']),'accepted_mask_hex':format(mask,'08X'),'accepted_directions':mask.bit_count(),'ray_results':rays})
   ws=sum(x['area_weight'] for x in node_rows);cov=sum(x['area_weight']*x['accepted_directions'] for x in node_rows)/(ws*len(dirs))
   rec={'fiber':1,'wavelength_nm':float(lam),'order':m,'coverage_fraction':cov,'minimum_array_margin_mm':None if not math.isfinite(minmm[0]) else minmm[0],'minimum_margin_location':minmm[1],'ray_state_counts':dict(counts),'nodes':node_rows}
   with rows.open('a',encoding='utf-8') as f:f.write(json.dumps(rec,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');f.flush()
   done.add((m,float(lam)));tmp=cp.with_suffix('.tmp');tmp.write_text(json.dumps({'metadata':manifest,'completed_tasks':len(done),'total_tasks':total,'current':[m,lam],'rows_sha256':sha(rows),'elapsed_s':time.time()-start},indent=2)+'\n',encoding='utf-8');tmp.replace(cp)
   print(json.dumps({'completed':len(done),'total':total,'current':[m,lam],'coverage_fraction':cov,'min_margin_mm':minmm[0]},ensure_ascii=False),flush=True)
 result={'identity':manifest['identity'],'metadata':manifest,'completed_tasks':len(done),'total_tasks':total,'rows_sha256':sha(rows),'results':[{k:x[k] for k in ['order','wavelength_nm','coverage_fraction','minimum_array_margin_mm','minimum_margin_location','ray_state_counts']} for x in (json.loads(line) for line in rows.open(encoding='utf-8'))],'status':'finite 32-angle refinement only; not continuous NA-domain proof'}
 (OUT/'summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'completed':len(done),'total':total,'summary_sha256':sha(OUT/'summary.json')},ensure_ascii=False))
if __name__=='__main__':main()
