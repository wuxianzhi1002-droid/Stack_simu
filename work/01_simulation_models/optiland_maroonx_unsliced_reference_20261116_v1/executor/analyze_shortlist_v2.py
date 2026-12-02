from pathlib import Path
import json,math,importlib.util,hashlib,time,gzip,csv
import numpy as np
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';LOG=EX/'logs';OUT.mkdir(exist_ok=True);LOG.mkdir(exist_ok=True)
meta=json.loads((T/'review/independent_scalar_full_grid_v1.json').read_text(encoding='utf-8'))
contract=json.loads((T/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'))
with gzip.open(T/'review/independent_scalar_full_grid_v1.csv.gz','rt',encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
# Parse full independent grid and retain only rows that pass necessary screen; select the top 8 of each fixed cross-disperser and arm count.
selected=[]
for n in (1,2,3):
 for cross in ('CaF2_prism','transmission_grating_grism_geometry'):
  subset=[r for r in rows if int(r['arms'])==n and r['cross_kind']==cross and r['necessary_strip_screen']=='True']
  subset.sort(key=lambda r:(float(r['same_wave_gap_pixels'])<10,float(r['detector_total_area_mm2']),max(float(r['grating_projected_mm']),int(r['Nx'])*float(r['pixel_um'])/1000,int(r['Ny'])*float(r['pixel_um'])/1000),float(r['camera_F']),float(r['entrance_F'])))
  selected.extend(subset[:8])
spec=importlib.util.spec_from_file_location('kernel',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
start=time.time();results=[]
for row in selected:
 r={k:(int(v) if k in ('Nx','Ny','arms') else (float(v) if k not in ('cross_kind','necessary_strip_screen','physical_cross_dispersion_pass','instrument_pass') else v)) for k,v in row.items()}
 P=kern=k.parameters(blaze=r['blaze_deg'],density=r['echelle_lines_mm'],entrance_F=r['entrance_F'],compression=r['pupil_compression'],camera_F=r['camera_F'],pitch=r['pitch_mm'],pixel=r['pixel_um'])
 geom=k.cross_section_screen(P,'prism' if r['cross_kind']=='CaF2_prism' else 'grism',band=(200.,600.),nodes=17,boundary=32,xstep_pixels=.5)
 results.append({'candidate':r,'reference_parameters':P,'arm_cut_policy':'equal-count in inverse wavelength; fixed 4 nm overlap; do not move cross-disperser per order','common_x_geometry':geom,'status':'finite-node non-native fixed-pose reference; does not establish instrument pass'})
# Rank results per arm and cross model by no invalid samples, same-order inter-fiber clearance then adjacent/other-order clearances.
def score(x):
 g=x['common_x_geometry']['minimum_common_x_edge_gap_pixels'];v=lambda name:g[name] if isinstance(g.get(name),(int,float)) else -1e6
 return (x['common_x_geometry']['invalid'],x['common_x_geometry']['nonmonotonic_boundary_curves'],-v('same_order'),-min(v('adjacent_order'),v('other_cross_order')))
for x in results:x['within_model_rank']=None
for n in (1,2,3):
 for cross in ('CaF2_prism','transmission_grating_grism_geometry'):
  subset=sorted([x for x in results if x['candidate']['arms']==n and x['candidate']['cross_kind']==cross],key=score)
  for j,x in enumerate(subset,1):x['within_model_rank']=j
summary=[]
for n in (1,2,3):
 for cross in ('CaF2_prism','transmission_grating_grism_geometry'):
  subset=[x for x in results if x['candidate']['arms']==n and x['candidate']['cross_kind']==cross]
  summary.append({'arms':n,'cross_model':cross,'necessary_screen_candidates_evaluated':len(subset),'best':sorted(subset,key=score)[0] if subset else None,'table':[{'rank':x['within_model_rank'],'candidate':{k:x['candidate'][k] for k in ['pitch_mm','blaze_deg','echelle_lines_mm','entrance_F','pupil_compression','camera_F','pixel_um','Nx','Ny']},'invalid':x['common_x_geometry']['invalid'],'nonmonotonic':x['common_x_geometry']['nonmonotonic_boundary_curves'],'span_mm':x['common_x_geometry']['span_mm'],'common_x_gap_pixels':x['common_x_geometry']['minimum_common_x_edge_gap_pixels']} for x in sorted(subset,key=score)]})
out={'task_id':contract['task_id'],'scope':'Stage A fixed-pose shortlist refinement using parent independent scalar full-grid shortlist; complete orders within each arm, five fibers, 32 core-boundary points and 17 wavelength nodes/order, .5 pixel common-x steps; non-native geometry only','input_grid':{'path':'review/independent_scalar_full_grid_v1.csv.gz','sha256':hashlib.sha256((T/'review/independent_scalar_full_grid_v1.csv.gz').read_bytes()).hexdigest(),'rows':len(rows),'necessary_screen_rows':meta['necessary_strip_screen_rows']},'angular_kernel_path':'review/angular_reference_kernel_v2.py (byte-identical local copy)','angular_kernel_sha256':hashlib.sha256((EX/'angular_reference_kernel_v2_copy.py').read_bytes()).hexdigest(),'selected_count':len(selected),'runtime_seconds':time.time()-start,'arm_model_summaries':summary,'full_candidates':results,'limitations':['Only top8 per cross model and arm from independently ranked scalar table','Equal-count reciprocal-wavelength cuts are starting bands; per-arm cross-disperser may be fixed, but spectral split hardware not modeled','Finite boundary sampling and interpolation have not had convergence refinement','No native Optiland reflective train, real cross-disperser coatings/efficiency, physical stops, or PSF']}
(OUT/'stageA_shortlist_band_geometry_v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected':len(selected),'runtime_s':out['runtime_seconds'],'summary':[{'arms':s['arms'],'cross':s['cross_model'],'n':s['necessary_screen_candidates_evaluated'],'best_gap':s['best']['common_x_geometry']['minimum_common_x_edge_gap_pixels'] if s['best'] else None} for s in summary]},ensure_ascii=False))