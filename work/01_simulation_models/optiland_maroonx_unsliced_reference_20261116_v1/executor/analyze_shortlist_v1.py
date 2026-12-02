from pathlib import Path
import json,math,importlib.util,hashlib,time
import numpy as np
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';LOG=EX/'logs';OUT.mkdir(exist_ok=True);LOG.mkdir(exist_ok=True)
meta=json.loads((T/'review/independent_scalar_full_grid_v1.json').read_text(encoding='utf-8'))\nimport gzip,csv\nwith gzip.open(T/'review/independent_scalar_full_grid_v1.csv.gz','rt',encoding='utf-8',newline='') as f: scalar_rows=list(csv.DictReader(f))\npassed={n:[{k:(float(v) if k not in ('cross_kind',) and k not in ('Nx','Ny','arms') else (int(v) if k in ('Nx','Ny','arms') else v)) for k,v in r.items()} for r in scalar_rows if int(r['arms'])==n and r['necessary_strip_screen']=='True'] for n in (1,2,3)}\n# Derive finalist pool from actual 388800-row table, not the unfiltered planning pool.\nfor n in (1,2,3):\n passed[n].sort(key=lambda r:(r['same_wave_gap_pixels']<10,r['detector_total_area_mm2'],max(r['grating_projected_mm'],r['Nx']*r['pixel_um']/1000,r['Ny']*r['pixel_um']/1000),r['camera_F'],r['entrance_F']))\n meta['shortlist_pools_not_validated_candidates'][str(n)]=passed[n][:32]
contract=json.loads((T/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('kernel',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
start=time.time();allres=[];summary=[]
# Metadata pools preserve distinct grism/prism alternatives; evaluate each unique optical+camera configuration once per arm count.
for arms in (1,2,3):
 pool=meta['shortlist_pools_not_validated_candidates'][str(arms)];seen=set();evaluated=[]
 for row in pool:
  key=tuple(row[x] for x in ['pitch_mm','blaze_deg','echelle_lines_mm','entrance_F','pupil_compression','camera_F','pixel_um','Nx','Ny','cross_kind','arms'])
  if key in seen:continue
  seen.add(key)
  P=k.parameters(blaze=row['blaze_deg'],density=row['echelle_lines_mm'],entrance_F=row['entrance_F'],compression=row['pupil_compression'],camera_F=row['camera_F'],pitch=row['pitch_mm'],pixel=row['pixel_um'])
  r=k.cross_section_screen(P,'prism' if row['cross_kind']=='CaF2_prism' else 'grism',band=(200.,600.),nodes=17,boundary=32,xstep_pixels=.5)
  rec={'source_scalar_row':row,'parameters':P,'arm_band_policy':'equal-count in 1/lambda cut per independent camera arm; 4nm intentional overlap at each split; each arm traces only its assigned wavelength band','arm_count':arms,'result':r,'status':'finite-node non-native fixed-pose reference geometry; not a native Optiland run'}
  evaluated.append(rec);allres.append(rec)
  if len(evaluated)>=8:break
 # Rank within this limited pool by fewer invalid points, positive/large same-order fiber separation, then cross-order separation and smaller sensor span.
 def metric(x):
  g=x['result']['minimum_common_x_edge_gap_pixels'];same=g.get('same_order',-math.inf);adj=g.get('adjacent_order',-math.inf);other=g.get('other_cross_order',-math.inf)
  return (x['result']['invalid'], -same if isinstance(same,(int,float)) else 1e9, -min(adj,other) if isinstance(adj,(int,float)) and isinstance(other,(int,float)) else 1e9)
 evaluated.sort(key=metric)
 for rank,r in enumerate(evaluated,1):
  r['within_pool_rank']=rank
 summary.append({'arms':arms,'pool_rows_available':len(pool),'distinct_candidates_evaluated':len(evaluated),'best_finite_node_candidate':evaluated[0] if evaluated else None,'evaluations':[{'rank':r['within_pool_rank'],'cross_kind':r['source_scalar_row']['cross_kind'],'blaze':r['source_scalar_row']['blaze_deg'],'g':r['source_scalar_row']['echelle_lines_mm'],'F':r['source_scalar_row']['entrance_F'],'pc':r['source_scalar_row']['pupil_compression'],'camera_F':r['source_scalar_row']['camera_F'],'invalid':r['result']['invalid'],'nonmonotonic':r['result']['nonmonotonic_boundary_curves'],'span_mm':r['result']['span_mm'],'common_x_gap_px':r['result']['minimum_common_x_edge_gap_pixels'],'witness':r['result']['witness']} for r in evaluated]})
result={'task_id':contract['task_id'],'scope':'Stage A shortlist candidate-band analysis using parent-supplied independent scalar grid shortlist and copied fixed-pose kernel v2; finite angular boundary traces; no native Optiland, PSF or instrument pass','scalar_grid_source':{'path':'review/independent_scalar_full_grid_v1.json','sha256':hashlib.sha256((T/'review/independent_scalar_full_grid_v1.json').read_bytes()).hexdigest(),'rows':meta['rows'],'necessary_only_rows':meta['necessary_strip_screen_rows']},'kernel_origin':'review/angular_reference_kernel_v2.py','kernel_sha256':hashlib.sha256((EX/'angular_reference_kernel_v2_copy.py').read_bytes()).hexdigest(),'nodes_per_order':17,'source_boundary_samples':32,'common_x_step_pixels':.5,'elapsed_seconds':time.time()-start,'arm_summaries':summary,'candidate_evaluations':allres,'caveats':['Candidate pool is capped at32 rows per arm from scalar screen, not global physical optimum','Cross-section limits are finite-node boundary traces and linear interpolation','negative vertical edge gaps denote overlap at shared x; positive same-order gaps denote physical edge separation in this reference geometry','No finite pupil/collimator/OAP reflection prescription, diffraction, QE, coatings or real aberrations']}
(OUT/'stageA_shortlist_fixed_reference_attempt_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evaluated':len(allres),'elapsed_s':result['elapsed_seconds'],'arms':[{k:v for k,v in s.items() if k!='best_finite_node_candidate'} for s in summary]},ensure_ascii=False))