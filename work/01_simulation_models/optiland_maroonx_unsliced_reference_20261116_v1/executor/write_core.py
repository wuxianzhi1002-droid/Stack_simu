from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan.py')
s='''from pathlib import Path
import csv,json,math,itertools,hashlib,sys,platform,time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1";EX=TASK/"executor";OUT=EX/"results";FIG=EX/"figures";LOG=EX/"logs"
for d in (OUT,FIG,LOG):d.mkdir(parents=True,exist_ok=True)
C=json.loads((TASK/"dispatch/frozen_contract_v1.json").read_text(encoding="utf-8"));S=C["scan"];Q=C["requirements"];SRC=C["source"]
NA=SRC["NA"];CORE=SRC["core_diameter_um"]/1000;ETA=Q["min_entrance_geometric_acceptance_each_fiber"];NAACC=NA*math.sqrt(ETA);FIBERS=SRC["fibers"];SEED=20261116

def na_f(f):return 1/math.sqrt(1+4*f*f)
def f_from_na(n):return math.sqrt(1-n*n)/(2*n)
def orders(g,a_deg):
 d=1/g;a=math.radians(a_deg);out=[]
 for m in range(max(1,int(d*(math.sin(a)-1)*1e6/600)-1),int(d*(math.sin(a)+1)*1e6/200)+2):
  lo=max(200.,d*(math.sin(a)-1)*1e6/m);hi=min(600.,d*(math.sin(a)+1)*1e6/m)
  if hi>lo:out.append({"m":m,"lambda_min_nm":lo,"lambda_max_nm":hi,"FSR_center_nm":((lo+hi)/2)/m})
 return out
def cross(kind,F):
 l=.4
 if kind=="CaF2_prism":
  B=[.5675888,.1737905,.0200179];C0=[.005101829,.0182149,.026573];n=math.sqrt(1+sum(b*l*l/(l*l-c) for b,c in zip(B,C0)));dn=sum(-b*l*c/(l*l-c)**2 for b,c in zip(B,C0))/n
  return F*math.radians(60)*abs(dn)*1e-3,{"material":"CaF2","apex_deg":60,"n_400nm":n,"F_camera_mm":F,"scope":"local minimum-deviation derivative only"}
 gd=1/600;z=.4e-3/gd
 return F*1e-6/(gd*math.sqrt(1-z*z)),{"carrier_lines_mm":600,"order":1,"F_camera_mm":F,"scope":"transmission grating geometry only; no efficiency/order sorting"}
def calc(v):
 pitch,blaze,g,Fin,pc,Fcam,pix,Nx,Ny,arms,cd=v
 # End-face radiance flux integrates cos(theta)dOmega: circular cone fraction=(NAacc/NA)^2.
 M=NAACC/na_f(Fin); core=CORE*M; pitch_i=pitch*M;a=math.radians(blaze)
 fc=math.sqrt(3)/2*CORE*600*math.cos(a)/(2*math.sin(a)*.04);beam=fc/Fin;foot=beam/math.cos(a);width=math.sqrt(3)/2*CORE*600*math.cos(a)/(2*math.sin(a)*fc)
 oo=orders(g,blaze);px=pix/1000;h2=5*core+8*px;h10=5*core+40*px;gap=(pitch_i-core)/px
 dy,cp=cross(cd,Fcam);span_y=dy*400;grid=np.linspace(200,600,4001);loads=np.zeros(grid.size,dtype=int)
 for o in oo:loads+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 cum=np.cumsum(loads);cuts=[float(grid[min(4000,np.searchsorted(cum,cum[-1]*j/arms))]) for j in range(1,arms)] if cum[-1] else []
 ov=[[max(200,c-2),min(600,c+2)] for c in cuts];d=1/g;betas=[]
 for o in oo:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*L*1e-6/d-math.sin(a)
   if abs(z)<=1:betas.append(math.asin(z))
 xspan=Fcam*(max(betas)-min(betas)) if betas else math.inf;pxmm=pix/1000;cw=Nx*pxmm;ch=Ny*pxmm;area=arms*cw*ch
 fx=xspan<=cw;fy=max(span_y,h2)<=ch
 return {'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'spectrograph_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcam,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser':cd,'source_NA':NA,'accepted_NA':NAACC,'accepted_half_angle_deg':math.degrees(math.asin(NAACC)),'accepted_F_number':f_from_na(NAACC),'entrance_acceptance_fraction':ETA,'relay_output_NA':na_f(Fin),'relay_sine_invariant_M':M,'pseudo_slit_core_full_support_mm':core,'pseudo_slit_pitch_mm':pitch_i,'five_fiber_full_support_mm':4*pitch_i+core,'fiber_edge_gap_px':gap,'five_fiber_height_2px_gaps_mm':h2,'five_fiber_height_10px_gaps_mm':h10,'f_col_0p04nm_mm':fc,'beam_diameter_mm':beam,'projected_grating_footprint_mm':foot,'uniform_circle_geometric_FWHM_600nm_nm':width,'orders':oo,'order_count':len(oo),'order_min':oo[0]['m'] if oo else None,'order_max':oo[-1]['m'] if oo else None,'primary_dispersion_span_mm':xspan,'cross_disperser_parameters':cp,'cross_dispersion_dy_dlambda_400nm_mm_per_nm':dy,'cross_dispersion_span_200_600_mm':span_y,'CCD_width_mm':cw,'CCD_height_mm':ch,'CCD_total_area_mm2':area,'reference_fit_x':fx,'reference_fit_y':fy,'reference_budget_gate':bool(oo) and width<=.04 and fx and fy,'physical_cross_disperser_validated':False,'physical_edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_cuts_nm':cuts,'arm_overlap_nm':ov}
'''
p.write_text(s,encoding='utf-8')
print('core saved',len(s))
