from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_core_v3.py')
p.write_text('''from pathlib import Path
import json,math,itertools,importlib.util
import numpy as np
ROOT=Path(__file__).resolve().parents[4];TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1";EX=TASK/"executor"
C=json.loads((TASK/"dispatch/frozen_contract_v1.json").read_text(encoding="utf-8"));S=C["scan"];Q=C["requirements"];SRC=C["source"]
MAT=json.loads((EX/"caf2_source_reference.json").read_text(encoding="utf-8"));NA=SRC["NA"];CORE=SRC["core_diameter_um"]/1000;ETA=Q["min_entrance_geometric_acceptance_each_fiber"];NAACC=NA*math.sqrt(ETA);FIBERS=SRC["fibers"]
spec=importlib.util.spec_from_file_location("geom",EX/"geometry_models_v1.py");geom=importlib.util.module_from_spec(spec);spec.loader.exec_module(geom)
na_f=geom.na_f; f_from_na=geom.f_from_na

def orders(g,blaze):
 K=2e6*math.sin(math.radians(blaze))/g;science=[]
 for m in range(max(1,math.ceil(K/600-.5)),math.floor(K/200+.5)+1):
  lo=max(200.,K/(m+.5));hi=min(600.,K/(m-.5))
  if hi>lo:science.append({'m':m,'lambda_min_nm':lo,'lambda_max_nm':hi,'FSR_center_nm':K/(m*m)})
 # Full q union from |q*lambda*g*1e-6 - sin(alpha)| <=1; endpoint extrema suffice.
 sa=math.sin(math.radians(blaze));qmin=math.floor(g*200e-6*(sa-1))-1;qmax=math.ceil(g*200e-6*(sa+1))+1;prop=[]
 for q in range(qmin,qmax+1):
  lo=200.;hi=600.
  if q>0:lo=max(lo,(sa-1)/(q*g*1e-6));hi=min(hi,(sa+1)/(q*g*1e-6))
  elif q<0:lo=max(lo,(sa+1)/(q*g*1e-6));hi=min(hi,(sa-1)/(q*g*1e-6))
  if hi>lo:prop.append({'q':q,'lambda_min_nm':lo,'lambda_max_nm':hi})
 return K,science,prop

def cross_map(kind,Fcam,samples=401):
 if kind=='CaF2_prism':
  data,par=geom.prism_map(MAT,Fcam,30,60,samples);ref=next(x for x in data if abs(x['lambda_nm']-400)<1e-9);d0=math.radians(ref['deviation_deg'])
  for x in data:x['camera_y_mm']=None if x['deviation_deg'] is None else Fcam*math.tan(math.radians(x['deviation_deg'])-d0)
  par['coordinate_origin']='camera chief axis aligned to fixed 400nm chief ray';return data,par
 if kind=='surface_grating_CaF2_grism':
  data,par=geom.grism_caF2_surface_map(MAT,Fcam,600,30,15,-1,samples);ref=next(x for x in data if abs(x['lambda_nm']-400)<1e-9);d0=math.radians(ref['orders']['-1']['exit_angle_deg'])
  for x in data:
   for q,v in x['orders'].items():v['camera_y_mm']=Fcam*math.tan(math.radians(v['exit_angle_deg'])-d0)
  par['coordinate_origin']='primary q=-1 camera chief axis aligned to fixed 400nm chief ray';return data,par
 raise ValueError(kind)

def calc(v,order_cache,cross_cache):
 pitch,blaze,g,Fin,pc,Fcamno,pix,Nx,Ny,arms,cd=v;K,science,prop=order_cache[(g,blaze)]
 # Full-source accepted cone sets input relay; pupil compression is strictly downstream.
 NAout=na_f(Fin);M=NAACC/NAout;core=CORE*M;pitch_i=pitch*M;a=math.radians(blaze)
 # Uniform circular source geometric FWHM, paraxial Littrow differential dispersion.
 fcol=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*.04);beam=fcol/Fin;foot=beam/math.cos(a)
 Dp=beam/pc;NAout_pc=min(.999,NAout*pc);Fcam=Fcamno*Dp
 # Camera image-plane fiber size uses the camera's sine-invariant NA relation.
 Mcam=NAACC/na_f(Fcamno);corecam=CORE*Mcam;pitchcam=pitch*Mcam;px=pix/1000;gap=(pitchcam-corecam)/px
 h2=5*corecam+8*px;h10=5*corecam+40*px
 cmap,cpar=cross_cache[(cd,round(Fcam,9))]
 if cd=='CaF2_prism':ys=[x['camera_y_mm'] for x in cmap if x['camera_y_mm'] is not None];cdorders=[0]
 else:ys=[x['camera_y_mm'] for x in cmap for x in x['orders'].values()];cdorders=sorted({int(q) for x in cmap for q in x['orders']})
 yspan=max(ys)-min(ys) if ys else math.inf
 d=1/g;betas=[]
 for o in science:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*L*1e-6/d-math.sin(a)
   if abs(z)<=1:betas.append(math.asin(z))
 xspan=Fcam*(max(betas)-min(betas)) if betas else math.inf;cw=Nx*px;ch=Ny*px;area=arms*cw*ch
 # Arm cuts are order-load heuristics, sampled once here and explicitly not physical partition.
 grid=np.linspace(200,600,401);load=np.zeros(len(grid),int)
 for o in science:load+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 cum=np.cumsum(load);cuts=[float(grid[min(len(grid)-1,np.searchsorted(cum,cum[-1]*j/arms))]) for j in range(1,arms)] if cum[-1] else [];overlap=[[max(200,x-2),min(600,x+2)] for x in cuts]
 fwhm=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*fcol);fx=xspan<=cw;fy=max(yspan,h2)<=ch
 return {'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'entrance_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcamno,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser':cd,'accepted_NA':NAACC,'full_source_acceptance_fraction':ETA,'input_relay_output_NA':NAout,'input_relay_magnification':M,'pseudo_slit_core_full_support_mm':core,'pseudo_slit_pitch_mm':pitch_i,'five_fiber_full_support_mm':4*pitch_i+core,'compressed_pupil_diameter_mm':Dp,'compressed_output_NA':NAout_pc,'f_col_for_004nm_mm':fcol,'collimated_beam_diameter_mm':beam,'projected_echelle_footprint_mm':foot,'uniform_circle_FWHM_600nm_nm':fwhm,'K_m_nm':K,'science_order_count':len(science),'science_order_min':science[0]['m'] if science else None,'science_order_max':science[-1]['m'] if science else None,'propagating_q_count':len(prop),'science_order_cache_key':f'{g}_{blaze}','propagating_order_cache_key':f'{g}_{blaze}','camera_focal_length_mm':Fcam,'camera_core_full_support_mm':corecam,'camera_fiber_pitch_mm':pitchcam,'same_wavelength_fiber_edge_gap_px':gap,'five_fiber_height_2px_gaps_mm':h2,'five_fiber_height_10px_gaps_mm':h10,'primary_dispersion_full_span_mm':xspan,'cross_disperser_parameters':cpar,'cross_disperser_span_mm':yspan,'cross_disperser_order_count':len(cdorders),'cross_disperser_orders_json_key':f'{cd}_{round(Fcam,9)}','CCD_width_mm':cw,'CCD_height_mm':ch,'CCD_total_area_mm2':area,'reference_fit_x':fx,'reference_fit_y':fy,'reference_budget_screen':bool(science) and fwhm<=.04 and fx and fy,'physical_cross_disperser_validated':False,'physical_edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_cuts_nm':cuts,'arm_overlap_nm':overlap}
''',encoding='utf-8')
print('core v3 saved')
