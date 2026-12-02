from pathlib import Path
import csv,json,math,itertools,hashlib,sys,platform,time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[4]
TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1";EX=TASK/"executor";OUT=EX/"results";FIG=EX/"figures";LOG=EX/"logs"
C=json.loads((TASK/"dispatch/frozen_contract_v1.json").read_text(encoding="utf-8"));S=C["scan"];Q=C["requirements"];SRC=C["source"]
MAT=json.loads((EX/"caf2_source_reference.json").read_text(encoding="utf-8"))
NA=SRC["NA"];CORE=SRC["core_diameter_um"]/1000;ETA=Q["min_entrance_geometric_acceptance_each_fiber"];NAACC=NA*math.sqrt(ETA);FIBERS=SRC["fibers"];SEED=20261116

def na_f(f):return 1/math.sqrt(1+4*f*f)
def f_from_na(n):return math.sqrt(1-n*n)/(2*n)
def n_caf2(lam_nm):
 u=lam_nm/1000; a=MAT["A"]; b=MAT["B_um2"]
 return math.sqrt(1+sum(a[i]*u*u/(u*u-b[i]) for i in range(len(a))))
def scientific_orders(g,blaze):
 # Littrow blaze constant K=2d sin(alpha), m±0.5 delimit each FSR at fixed incidence.
 K=2e6*math.sin(math.radians(blaze))/g; out=[]
 m0=max(1,math.ceil(K/600-.5));m1=math.floor(K/200+.5)
 for m in range(m0,m1+1):
  lo=max(200.,K/(m+.5));hi=min(600.,K/(m-.5))
  if hi>lo:out.append({"m":m,"lambda_min_nm":lo,"lambda_max_nm":hi,"FSR_center_nm":K/(m*m)})
 return K,out
def parasitic_orders(g,alpha_deg):
 # Union of integer q with some propagating wavelength in 200-600nm; include q=0.
 d=1/g;sa=math.sin(math.radians(alpha_deg));qmin=math.floor(g*200e-6*(sa-1))-1;qmax=math.ceil(g*200e-6*(sa+1))+1;out=[]
 for q in range(qmin,qmax+1):
  vals=[]
  for lam in (200.,600.):
   sb=q*lam*1e-6/d-sa
   if abs(sb)<=1:vals.append(lam)
  # For linear q(lambda), propagation interval can be solved from endpoint inequalities.
  lo=max(200.,d*(sa-1)*1e6/q) if q>0 else 200.
  hi=min(600.,d*(sa+1)*1e6/q) if q>0 else 600.
  if q<0:
   lo=max(200.,d*(sa+1)*1e6/q);hi=min(600.,d*(sa-1)*1e6/q)
  if q==0:lo,hi=200.,600.
  if hi>lo:out.append({'q':q,'lambda_min_nm':lo,'lambda_max_nm':hi})
 return out

def prism_map(Fcam,axis_deg=0.,apex_deg=60.):
 # Fixed prism orientation: incidence i1=30deg, refract through apex A, exit to air.
 i1=math.radians(30);A=math.radians(apex_deg);data=[]
 for L in np.linspace(200,600,401):
  n=n_caf2(float(L));r1=math.asin(math.sin(i1)/n);r2=A-r1;arg=n*math.sin(r2)
  if abs(arg)>1: data.append([float(L),None,None]);continue
  e=math.asin(arg);dev=i1+e-A; y=Fcam*math.tan(dev);data.append([float(L),float(dev),float(y)])
 return data,{"material":"Corning CaF2 Code9575","temperature_C":MAT['temperature_C'],"incidence_deg":30.,"apex_deg":apex_deg,"exit_face_fixed":True,"F_camera_mm":Fcam,"sellmeier_source":MAT['source'],'valid_nm':MAT['valid_wavelength_nm']}
def grism_map(Fcam,g=600.,alpha_deg=20.):
 # Fixed transmission grating at normal interface; beta_q=asin(q lambda/d), report q=-3..3.
 d=1/g;data=[]
 for L in np.linspace(200,600,401):
  rec={'lambda_nm':float(L),'orders':{}}
  for q in range(-20,21):
   if q==0:continue
   z=q*L*1e-6/d
   if abs(z)<=1:rec['orders'][str(q)]={'beta_deg':math.degrees(math.asin(z)),'y_mm':Fcam*math.tan(math.asin(z))}
  data.append(rec)
 return data,{'carrier_lines_mm':g,'incidence_deg':0.,'camera_F_mm':Fcam,'enumerated_orders':[-3,-2,-1,1,2,3],'classification':'bare_transmission_reference; not a two-glass-face grism and not VPH; efficiency/order sorting unmodeled'}
def camera_focal(Fcamno,beam_diameter,compression):
 # The f-number is an f/ratio, not a focal length. Pupil compression changes relayed pupil diameter.
 Dp=beam_diameter/compression
 return Fcamno*Dp

def calc(v,order_cache,parasitic_cache):
 pitch,blaze,g,Fin,pc,Fcamno,pix,Nx,Ny,arms,cd=v
 K,orders=order_cache[(g,blaze)];pars=parasitic_cache[(g,blaze)]
 # Full-source angular acceptance is fixed at 40%; relay maps to spectrograph cone via sine invariant.
 NAout=na_f(Fin); M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)
 # Source-limited geometric FWHM is computed from the matched relay image core.
 fcol=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*.04);beam=fcol/Fin;foot=beam/math.cos(a)
 Dcompressed=beam/pc; Fcam=Fcamno*Dcompressed;px=pix/1000
 core_camera=CORE*(NAACC/na_f(Fcamno));pitch_camera=pitch*(NAACC/na_f(Fcamno));gap_px=(pitch_camera-core_camera)/px
 h2=5*core_camera+4*2*px;h10=5*core_camera+4*10*px
 # Cross-disperser full-band physical reference map for each scan row; vector is only 401 samples, output stored later only for selected candidates.
 if cd=='CaF2_prism': cmap,cpar=prism_map(Fcam); yvals=[q[2] for q in cmap if q[2] is not None];ydisp=max(yvals)-min(yvals) if yvals else math.inf;orders_cd=[]
 else:
  cmap,cpar=grism_map(Fcam); yvals=[o['y_mm'] for q in cmap for o in q['orders'].values()];ydisp=max(yvals)-min(yvals) if yvals else math.inf;orders_cd=sorted({int(m) for q in cmap for m in q['orders']})
 # Echelle primary dispersion full support from scientific blaze orders only.
 d=1/g;betas=[]
 for o in orders:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*L*1e-6/d-math.sin(a)
   if abs(z)<=1:betas.append(math.asin(z))
 # focal-length map is governed by pupil diameter and camera F/#.
 xspan=Fcam*(max(betas)-min(betas)) if betas else math.inf
 cw=Nx*px;ch=Ny*px;area=arms*cw*ch
 # Exact linear order-load cuts; 4nm overlap is explicit heuristic.
 grid=np.linspace(200,600,4001);load=np.zeros(grid.size,dtype=int)
 for o in orders:load+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 cum=np.cumsum(load);cuts=[float(grid[min(4000,np.searchsorted(cum,cum[-1]*j/arms))]) for j in range(1,arms)] if cum[-1] else []
 overlap=[[max(200,c-2),min(600,c+2)] for c in cuts]
 fx=xspan<=cw;fy=max(ydisp,h2)<=ch
 fwhm=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*fcol)
 return {'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'spectrograph_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcamno,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser':cd,'accepted_NA':NAACC,'acceptance_fraction_full_source':ETA,'relay_output_NA':min(.999,NAout*pc), 'compressed_pupil_diameter_mm':Dcompressed,'relay_sine_invariant_M':M,'pseudo_slit_core_mm':core,'pseudo_slit_pitch_mm':pitchi,'full_five_fiber_train_mm':4*pitchi+core,'camera_core_support_mm':core_camera,'camera_fiber_pitch_mm':pitch_camera,'same_wavelength_fiber_edge_gap_px':gap_px,'five_fiber_height_2px_gaps_mm':h2,'five_fiber_height_10px_gaps_mm':h10,'f_col_for_004nm_mm':fcol,'beam_diameter_mm':beam,'projected_echelle_footprint_mm':foot,'uniform_circle_geometric_FWHM_600nm_nm':fwhm,'K_m_nm':K,'science_order_count':len(orders),'science_order_min':orders[0]['m'],'science_order_max':orders[-1]['m'],'propagating_grating_order_count':len(pars),'propagating_orders':pars,'science_orders_key':f'{g}_{blaze}','cross_disperser_parameters':cpar,'cross_disperser_order_count':len(orders_cd),'cross_disperser_orders':orders_cd,'cross_disperser_span_mm':ydisp,'camera_focal_length_mm':Fcam,'primary_dispersion_span_mm':xspan,'CCD_width_mm':cw,'CCD_height_mm':ch,'total_CCD_area_mm2':area,'reference_fit_x':xspan<=cw,'reference_fit_y':max(ydisp,h2)<=ch,'reference_budget_gate':bool(orders) and fwhm<=.04 and xspan<=cw and max(ydisp,h2)<=ch,'physical_edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_cuts_nm':cuts,'arm_overlap_nm':overlap}
