from pathlib import Path
import json,math,importlib.util,time,hashlib
import numpy as np
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';LOG=EX/'logs'
spec=importlib.util.spec_from_file_location('kernel',EX/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
base=json.loads((OUT/'stageA_shortlist_band_geometry_v2.json').read_text(encoding='utf-8'))
# Use best scalar-screen candidate for each arm count and cross model, then scale the collimator, beam and camera together.
bases=[]
for s in base['arm_model_summaries']:
 best=s['best'];c=best['candidate'];bases.append((s['arms'],s['cross_model'],c))
# Avoid duplicate parameter baselines while retain each arm count to honor its independent bands.
results=[];start=time.time();scales=[1,1.5,2,3,4,6,8];crossdens=[200,400,600,1000,1600,2000]
for arms,model,c in bases:
 kind='prism' if model=='CaF2_prism' else 'grism'
 for scale in scales:
  for opt in range(6):
   for dens in crossdens:
    if kind=='prism':
     # Fixed geometry templates: screen three apex/incidence pairs; one geometry remains fixed across its arm.
     apex,inc=[(45,22.5),(60,30),(75,37.5),(90,45),(105,52.5),(120,60)][opt]
     mat=k.mat
    else:
     apex,inc=[(20,10),(30,15),(40,20),(50,25),(60,30),(70,35)][opt]
     mat=k.mat
    # Cross-disperser angle kernel v2 currently freezes 600 l/mm on grism, so apply controlled density as phase override in a local copied helper API.
    P=k.parameters(blaze=c['blaze_deg'],density=c['echelle_lines_mm'],entrance_F=c['entrance_F'],compression=c['pupil_compression'],camera_F=c['camera_F'],pitch=c['pitch_mm'],pixel=c['pixel_um'])
    P['fcol']*=scale;P['D']*=scale;P['fcam']*=scale;P['cross_apex']=apex;P['cross_incidence']=inc;P['cross_density']=dens
    try:
     # run revised generic evaluator below; this imports core vector operations but overrides frozen cross geometry params safely.
     r=k.cross_section_screen_custom(P,kind,apex,inc,dens,band=(200.,600.),nodes=9,boundary=16,xstep_pixels=1.)
    except Exception as e:
     raise RuntimeError(f'custom cross evaluator unavailable: {e}')
    results.append({'arms':arms,'cross_model':model,'baseline_candidate':c,'uniform_scale':scale,'fixed_apex_deg':apex,'fixed_incidence_deg':inc,'cross_grating_lines_per_mm':dens,'evaluated':r})
# Rank each arm/model by no invalids, sufficient same-order core separation, then adjacent and other-order edge gap.
def val(v):return v if isinstance(v,(int,float)) else -1e6
def score(x):
 g=x['evaluated']['minimum_common_x_edge_gap_pixels'];return (x['evaluated']['invalid'],x['evaluated']['nonmonotonic_boundary_curves'],-val(g.get('same_order')),-min(val(g.get('adjacent_order')),val(g.get('other_cross_order'))))
summary=[]
for arms,model,c in bases:
 group=sorted([x for x in results if x['arms']==arms and x['cross_model']==model],key=score)
 summary.append({'arms':arms,'cross_model':model,'grid_candidates':len(group),'best':group[0] if group else None,'top10':[{'scale':x['uniform_scale'],'apex':x['fixed_apex_deg'],'incidence':x['fixed_incidence_deg'],'cross_density':x['cross_grating_lines_per_mm'],'invalid':x['evaluated']['invalid'],'span_mm':x['evaluated']['span_mm'],'gaps':x['evaluated']['minimum_common_x_edge_gap_pixels']} for x in group[:10]]})
out={'scope':'Stage A coarse geometry optimization under one fixed cross-disperser pose per arm; not native instrument validation','grid':{'uniform_system_scale':[1,1.5,2,3,4,6,8],'prism_templates':6,'grism_templates':6,'cross_grating_lines_per_mm':crossdens,'wavelength_nodes_per_order':9,'core_boundary_samples':16,'common_x_step_pixels':1.0},'results_count':len(results),'elapsed_seconds':time.time()-start,'arm_summaries':summary,'all_results':results,'limitations':['No native reflective train, physical grating efficiency, coating, etendue, aberration or detector PSF','Scale acts on f_col, beam and camera focal length together, preserving nominal geometric resolution assumptions','Prism/grism parameter templates are fixed across each arm, never changed per order','Coarse 9x16 angular samples require refinement before final edge-clearance claims']}
(OUT/'stageA_fixed_cross_coarse_optimization_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidates':len(results),'elapsed_s':out['elapsed_seconds'],'summary':[{'arms':s['arms'],'cross':s['cross_model'],'best_gaps':s['best']['evaluated']['minimum_common_x_edge_gap_pixels'] if s['best'] else None} for s in summary]},ensure_ascii=False))