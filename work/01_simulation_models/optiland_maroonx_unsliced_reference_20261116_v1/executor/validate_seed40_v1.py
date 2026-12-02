from pathlib import Path
import json,math,importlib.util,hashlib,time
import numpy as np
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';FIG=EX/'figures';OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
seeddata=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'));pupil=json.loads((T/'review/seed_pupil_jacobian_audit_v1.json').read_text(encoding='utf-8'));span=json.loads((T/'review/seed_full_span_v1.json').read_text(encoding='utf-8'))
seed=seeddata['seeds'][40];pr=pupil['rows'][40];sp=next(r for r in span['rows'] if r['seed_index']==40)
spec=importlib.util.spec_from_file_location('k',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
results=[];start=time.time()
for j,(sa,pa,xa) in enumerate(zip(seed['arms'],pr['pupil_checks'],sp['arms']),1):
 P=xa['parameters'];model=sa['model'];kind='grism';band=tuple(sa['band_nm'])
 r=k.cross_section_screen(P,kind,band=band,nodes=17,boundary=32,xstep_pixels=.5)
 results.append({'arm':j,'band_nm':band,'fixed_cross_disperser':model,'parameters':P,'pupil_jacobian_audit':pa,'full_span_audit':{k:xa[k] for k in ['span_mm','sensor_center_offset_mm','smallest_reference_pixels_axes','fits_maximum_reference_detector']},'same_x_clearance':r})
# Explicit sampled refinement at most critical arm around minimum same-order/adjacent gap: 17x32 -> 33x64 -> 65x128, halving common-x step to .25px.
critical=0;refinements=[]
for nodes,boundary,step in [(33,64,.25),(65,128,.125)]:
 x=results[critical];ref=k.cross_section_screen(x['parameters'],'grism',band=tuple(x['band_nm']),nodes=nodes,boundary=boundary,xstep_pixels=step)
 refinements.append({'arm':x['arm'],'nodes_per_order':nodes,'boundary_samples':boundary,'x_step_pixels':step,'result':ref})
# Count all propagating orders for the bare exit surface transmission grating at 200,400,600 nm, with fixed wedge incidence.
def q_range(L,g,phase_term):
 vals=[]
 # phase matching out tangential component in [-1,1], include q0 and every integer allowed at each wavelength.
 for q in range(-100,101):
  z=phase_term+q*L*1e-6*g
  if abs(z)<=1:vals.append(q)
 return vals
# Main echelle science/parasitic order table; Littrow blaze only defines scientific m, not all possible q.
orders=[];P0=seed['parameters'];K=2e6*math.sin(math.radians(P0['blaze']))/P0['density']
for m,lo,hi in k.science({**P0,'camera_F':2.8,'fcol':P0['fcol'],'D':P0['D'],'fcam':P0['fcam']},(200,600)):
 orders.append({'m':m,'lambda_nm':[lo,hi],'center_nm':K/m})
paras=[];sa=math.sin(math.radians(P0['blaze']));g=P0['density'];coef=g*1e-6
for q in range(-1000,1001):
 if q==0:lo,hi=200.,600.
 elif q>0:lo=max(200.,(sa-1)/(q*coef));hi=min(600.,(sa+1)/(q*coef))
 else:lo=max(200.,(sa+1)/(q*coef));hi=min(600.,(sa-1)/(q*coef))
 if hi>lo:paras.append({'q':q,'lambda_nm':[lo,hi]})
# Report grism q union for each fixed arm phase-matched model; q=0 and all propagating orders remain unsorted.
for x in results:
 mm=x['fixed_cross_disperser'];g=mm['g'];A=math.radians(mm['apex']);inc=math.radians(mm['incidence']);mat=k.mat
 qrecords=[]
 for L in (200.,400.,600.):
  n=k.index(L);r1=math.asin(math.sin(inc)/n);r2=A-r1;inside=n*math.sin(r2)
  qs=q_range(L,g,inside)
  qrecords.append({'lambda_nm':L,'all_propagating_q':qs,'count':len(qs),'main_q':mm['q'],'main_q_present':mm['q'] in qs})
 x['fixed_cross_disperser']['all_propagating_q_at_200_400_600']=qrecords
out={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','scope':'Seed40 full assigned-band finite source-boundary map, fixed cross-grating poses by arm, Jacobian pupil screen, plus local numerical refinement; non-native reference geometry only','seed_index':40,'primary_parameters':P0,'band_boundaries_nm':seed['band_bounds_nm'],'effective_camera_F_by_arm':[a['parameters']['camera_F'] for a in sp['arms']],'arm_results':results,'refinements':refinements,'main_echelle_science_orders':orders,'main_echelle_all_propagating_orders':paras,'elapsed_seconds':time.time()-start,'input_hashes':{'axis_seed_search_v1.json':hashlib.sha256((T/'review/axis_seed_search_v1.json').read_bytes()).hexdigest(),'seed_pupil_jacobian_audit_v1.json':hashlib.sha256((T/'review/seed_pupil_jacobian_audit_v1.json').read_bytes()).hexdigest(),'seed_full_span_v1.json':hashlib.sha256((T/'review/seed_full_span_v1.json').read_bytes()).hexdigest(),'angular_reference_kernel_v2.py':hashlib.sha256((T/'review/angular_reference_kernel_v2.py').read_bytes()).hexdigest()},'limitations':['Core-boundary map is 17 wavelength nodes per order and 32 source boundary samples; refinement checks only critical arm, not every order','common-x interpolation uses finite curve samples; no global CCD-edge clearance and no native detector coordinate','cross-grating parasitic q are geometry-only and unsorted; order efficiencies unknown','effective camera F/# from independent local angular Jacobian; no physical pupil edge tracing','No real optical train/Optiland prescription, coatings, diffraction PSF or measured resolution']}
(OUT/'stageA_seed40_clearance_refinement_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'arms':[{'arm':x['arm'],'band':x['band_nm'],'invalid':x['same_x_clearance']['invalid'],'span':x['same_x_clearance']['span_mm'],'gaps':x['same_x_clearance']['minimum_common_x_edge_gap_pixels']} for x in results],'refinement':[{'arm':x['arm'],'nodes':x['nodes_per_order'],'boundary':x['boundary_samples'],'gaps':x['result']['minimum_common_x_edge_gap_pixels']} for x in refinements]},ensure_ascii=False))