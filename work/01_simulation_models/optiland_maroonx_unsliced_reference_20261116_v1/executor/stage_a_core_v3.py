from pathlib import Path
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
 sa=math.sin(math.radians(blaze));coef=g*1e-6;prop=[]
 # Solve -1 <= q*lambda*coef-sa <= 1 over the continuous band.
 qlo=math.floor((sa-1)/(coef*200))-1;qhi=math.ceil((sa+1)/(coef*200))+1
 for q in range(qlo,qhi+1):
  if q==0:lo,hi=200.,600.
  elif q>0:lo=max(200.,(sa-1)/(q*coef));hi=min(600.,(sa+1)/(q*coef))
  else:lo=max(200.,(sa+1)/(q*coef));hi=min(600.,(sa-1)/(q*coef))
  if hi>lo:prop.append({'q':q,'lambda_min_nm':lo,'lambda_max_nm':hi})
 return K,science,prop

def cross_map(kind,Fcam,samples=401):
 if kind=='CaF2_prism':
  data=geom.prism_map(MAT,Fcam,30,60,samples);ref=next(x for x in data if abs(x['lambda_nm']-400)<1e-9);d0=math.radians(ref['deviation_deg'])
  for x in data:x['camera_y_mm']=None if x['deviation_deg'] is None else Fcam*math.tan(math.radians(x['deviation_deg'])-d0)
  par={'kind':'CaF2 prism','material':'Corning CaF2 Code9575','apex_deg':60,'incidence_deg':30,'coordinate_origin':'camera chief axis aligned to fixed 400nm chief ray'};return data,par
 if kind=='surface_grating_CaF2_grism':
  data,par=geom.grism_caF2_surface_map(MAT,Fcam,600,30,15,-1,samples);ref=next(x for x in data if abs(x['lambda_nm']-400)<1e-9);d0=math.radians(ref['orders']['-1']['exit_angle_deg'])
  for x in data:
   for q,v in x['orders'].items():v['camera_y_mm']=Fcam*math.tan(math.radians(v['exit_angle_deg'])-d0)
  par['coordinate_origin']='primary q=-1 camera chief axis aligned to fixed 400nm chief ray';return data,par
 raise ValueError(kind)

def calc(v,order_cache,cross_cache):
 pitch,blaze,g,Fin,pc,Fcamno,pix,Nx,Ny,arms,cd=v;K,science,prop=order_cache[(g,blaze)]
 NAout=na_f(Fin);M=NAACC/NAout;core=CORE*M;pitch_i=pitch*M;a=math.radians(blaze)
 fcol=math.sqrt(3)/2*core*600/(2*math.tan(a)*.04);beam=fcol/Fin;foot=beam/math.cos(a)
 Dp=beam/pc;NAout_pc=min(.999,NAout*pc);Fcam=Fcamno*Dp
 # Ideal camera image mapping maintains the same full-core image under pupil compression.
 Mcam=NAACC/na_f(Fcamno);corecam=CORE*Mcam;pitchcam=pitch*Mcam;px=pix/1000;gap=(pitchcam-corecam)/px
 h2=5*corecam+8*px;h10=5*corecam+40*px
 cmap,cpar=cross_cache[(cd,round(Fcam,9))]
 if cd=='CaF2_prism':ys=[x['camera_y_mm'] for x in cmap if x['camera_y_mm'] is not None];cdorders=[0];science_y=ys
 else:
  science_y=[x['orders']['-1']['camera_y_mm'] for x in cmap if '-1' in x['orders']]
  ys=science_y;cdorders=[-1]
 yspan=max(ys)-min(ys) if ys else math.inf
 d=1/g;beta_rows=[]
 for o in science:
  vals=[]
  for L in np.linspace(o['lambda_min_nm'],o['lambda_max_nm'],101):
   z=o['m']*L*1e-6/d-math.sin(a)
   vals.append(math.asin(z) if abs(z)<=1 else None)
  beta_rows.append({'m':o['m'],'lo':o['lambda_min_nm'],'hi':o['lambda_max_nm'],'betas':vals})
 invalid=[{'m':r['m'],'lambda_nm':r['lo']+j*(r['hi']-r['lo'])/100} for r in beta_rows for j,b in enumerate(r['betas']) if b is None]
 valid=[b for r in beta_rows for b in r['betas'] if b is not None]
 # Pupil compressor increases angular dispersion; camera focal length shrinks reciprocally.
 xspan=Fcam*pc*(max(valid)-min(valid)) if valid else math.inf
 cw=Nx*px;ch=Ny*px;area=arms*cw*ch
 # Balance arm load across the actual arm bands, retaining explicit 4nm overlaps.
 grid=np.linspace(200,600,4001);load=np.zeros(len(grid),int)
 for o in science:load+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 edges=[200.]
 for j in range(1,arms):
  target=load.sum()*j/arms;idx=int(np.searchsorted(np.cumsum(load),target));edges.append(float(grid[min(len(grid)-1,idx)]))
 edges.append(600.);bands=[];overlap=2.
 for j in range(arms):bands.append([max(200.,edges[j]-(overlap if j else 0)),min(600.,edges[j+1]+(overlap if j<arms-1 else 0))])
 per_arm=[]
 for lo,hi in bands:
  orders_here=[o for o in science if min(hi,o['lambda_max_nm'])>max(lo,o['lambda_min_nm'])]
  betas_a=[];miss=[]
  for o in orders_here:
   for L in (max(lo,o['lambda_min_nm']),min(hi,o['lambda_max_nm'])):
    z=o['m']*L*1e-6/d-math.sin(a)
    if abs(z)<=1:betas_a.append(math.asin(z))
    else:miss.append({'m':o['m'],'lambda_nm':L})
  per_arm.append({'band_nm':[lo,hi],'science_order_count':len(orders_here),'primary_x_span_mm':Fcam*pc*(max(betas_a)-min(betas_a)) if betas_a else math.inf,'invalid_beta_endpoints':miss})
 fwhm=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.tan(a)*fcol)
 fx=all(x['primary_x_span_mm']<=cw and not x['invalid_beta_endpoints'] for x in per_arm);fy=max(yspan,h2)<=ch
 return {'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'entrance_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcamno,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser':cd,'accepted_NA':NAACC,'full_source_acceptance_fraction':ETA,'input_relay_output_NA':NAout,'input_relay_magnification':M,'pseudo_slit_core_full_support_mm':core,'pseudo_slit_pitch_mm':pitch_i,'five_fiber_full_support_mm':4*pitch_i+core,'compressed_pupil_diameter_mm':Dp,'compressed_output_NA':NAout_pc,'f_col_for_004nm_mm':fcol,'collimated_beam_diameter_mm':beam,'projected_echelle_footprint_mm':foot,'uniform_circle_FWHM_600nm_nm':fwhm,'K_m_nm':K,'science_order_count':len(science),'science_order_min':science[0]['m'] if science else None,'science_order_max':science[-1]['m'] if science else None,'propagating_q_count':len(prop),'science_order_cache_key':f'{g}_{blaze}','propagating_order_cache_key':f'{g}_{blaze}','camera_focal_length_mm':Fcam,'camera_core_full_support_mm':corecam,'camera_fiber_pitch_mm':pitchcam,'same_wavelength_fiber_edge_gap_px':gap,'five_fiber_height_2px_gaps_mm':h2,'five_fiber_height_10px_gaps_mm':h10,'primary_dispersion_full_span_mm':xspan,'invalid_primary_geometry_samples':invalid,'cross_disperser_parameters':cpar,'cross_disperser_span_mm':yspan,'cross_disperser_order_count':len(cdorders),'cross_disperser_science_orders':cdorders,'cross_disperser_orders_json_key':f'{cd}_{round(Fcam,9)}','CCD_width_mm':cw,'CCD_height_mm':ch,'CCD_total_area_mm2':area,'reference_fit_x':fx,'reference_fit_y':fy,'reference_budget_screen':bool(science) and not invalid and fwhm<=.04 and fx and fy,'physical_cross_disperser_validated':False,'physical_edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_band_metrics':per_arm,'arm_cuts_nm':edges[1:-1],'arm_overlap_nm':[[max(200,x-2),min(600,x+2)] for x in edges[1:-1]]}