from pathlib import Path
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

start=time.time()
axes=[S['physical_fiber_pitch_mm'],S['blaze_deg'],S['echelle_lines_mm'],S['entrance_fnumber'],S['pupil_compression'],S['camera_fnumber'],Q['detector_pixel_um'],Q['detector_axis_pixels'],Q['detector_axis_pixels'],[1,2,3],S['cross_disperser']]
rows=[calc(v) for v in itertools.product(*axes)]
for r in rows:r['_rank']=(not r['reference_budget_gate'],r['arms'],r['fiber_edge_gap_px']<10,r['CCD_total_area_mm2'],max(r['projected_grating_footprint_mm'],r['CCD_width_mm'],r['CCD_height_mm']))
rows.sort(key=lambda r:r['_rank'])
for r in rows:r.pop('_rank')
keys=list(rows[0])
def csvv(v):return json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v
with open(OUT/'stageA_full_scan_v1.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows([{k:csvv(v) for k,v in r.items()} for r in rows])
(OUT/'stageA_full_scan_v1.json').write_text(json.dumps({'task_id':C['task_id'],'rows':len(rows),'seed':SEED,'source':SRC,'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
for arm in (1,2,3):
 cc=[r for r in rows if r['arms']==arm][:3]
 (OUT/f'stageA_candidates_{arm}arm_v1.json').write_text(json.dumps({'arms':arm,'classification':'packable_upper_bound only; not PASS','candidates':cc},ensure_ascii=False,indent=2),encoding='utf-8')
# Unsliced core diagram
fig,ax=plt.subplots(figsize=(8,5))
for j in range(5):ax.add_patch(plt.Circle((0,j*.8),.1,fc=f'C{j}',alpha=.8));ax.text(.15,j*.8,f'F{j+1}',va='center')
ax.set(aspect='equal',xlabel='Pseudo-slit X (mm)',ylabel='Pseudo-slit Y (mm)',title='Five unsliced 200 µm circular cores; physical pitch example 0.8 mm');fig.tight_layout();fig.savefig(FIG/'pseudo_slit_full_core_v1.png',dpi=180);plt.close(fig)
# F-number to NA and ideal relay size relation
ff=np.linspace(2,12,200);fig,ax=plt.subplots(figsize=(8,5));ax.plot(ff,[na_f(x) for x in ff]);ax.axhline(NAACC,ls='--',label=f'40% accepted cone NA={NAACC:.5f}');ax.axhline(NA,ls=':',label='full source NA=0.22');ax.set(xlabel='F-number',ylabel='NA=1/sqrt(1+4F²)',title='Pupil sine-invariant relation');ax.grid();ax.legend();fig.tight_layout();fig.savefig(FIG/'pupil_fnumber_acceptance_v1.png',dpi=180);plt.close(fig)
# Geometry illustration from actual grating equation and one local prism/grism derivative
r=rows[0];fig,ax=plt.subplots(figsize=(9,5));aa=math.radians(r['blaze_deg']);dd=1/r['echelle_lines_per_mm']
for o in r['orders']:
 xs=[];ys=[]
 for L in np.linspace(o['lambda_min_nm'],o['lambda_max_nm'],30):
  sb=o['m']*L*1e-6/dd-math.sin(aa)
  if abs(sb)<=1:xs.append(r['camera_F_number']*math.tan(math.asin(sb)));ys.append((L-400)*r['cross_dispersion_dy_dlambda_400nm_mm_per_nm'])
 if len(xs)>1:ax.plot(xs,ys,lw=.5)
ax.set(xlabel='Ideal-camera echelle reference x (mm)',ylabel='Local-linear cross-dispersion y (mm)',title='Stage-A map illustration; not validated CCD spectrum');ax.grid();fig.tight_layout();fig.savefig(FIG/'stageA_reference_order_map_v1.png',dpi=180);plt.close(fig)
# Metadata hashes and report
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta={'task_id':C['task_id'],'stage':'A_ONLY','cartesian_rows':len(rows),'seed':SEED,'elapsed_s':time.time()-start,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,'matplotlib':matplotlib.__version__,'PDF_sha256':'afdcd119e6497407a980bcd9ee3dcd224c769fca43c4c99f90adc7ace9058eff','contract_sha256':sha(TASK/'dispatch/frozen_contract_v1.json'),'source_manifest_sha256':sha(TASK/'dispatch/source_manifest_v1.json'),'native_trace':False,'stage_B_C_started':False}
(OUT/'stageA_run_metadata_v1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');(LOG/'stageA_run_v1.log').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
r=rows[0]
report=f"""# Stage A — first-order matching and structure budget

## Scope
Deterministic first-order screen with ideal reference imaging only. Not full native Optiland, not wave PSF, absolute efficiency, manufacturability, or real resolution qualification. Every row is packable_upper_bound, not PASS; physical cross-disperser propagation, parasitic order sorting and continuous full-edge clearances remain unverified.

## Source and pseudo-slit
Five unsliced 200um circular fibers; full-source denominator is unit per fiber and uniform radiance covers full core and NA=.22 cone. End-face flux integrates cos(theta)dOmega, so acceptance fraction=(NAacc/NA)^2. At 40%, NAacc={NAACC:.9f}, half-angle={math.degrees(math.asin(NAACC)):.5f}deg, accepted F/#={f_from_na(NAACC):.3f}. NA(F)=1/sqrt(1+4F^2), ideal sine invariant M=NAacc/NAout. F/10 core image support is .557256mm; F/2 is .114738mm=8.499px at 13.5um. A slower cone magnifies the slit; no free demagnification is assumed.

## Unsliced linewidth budget
At 600nm and 46deg, uniform circular-source geometric FWHM uses sqrt(3)/2 of projected full support; it is distinct from full support and diffraction PSF. Required f_col={r['f_col_0p04nm_mm']:.1f}mm, beam={r['beam_diameter_mm']:.1f}mm, projected echelle footprint={r['projected_grating_footprint_mm']:.1f}mm. These are ideal necessary budgets only.

## Full scan
Frozen Cartesian rows={len(rows)}; all prescribed axes included. Orders and FSR are calculated from each candidate's grating equation. Arm cuts use balanced order-load heuristic with 4nm overlap, not a physical splitter. Full scan and up to three candidate records per arm count are included.

## Cross disperser
Top row uses {r['cross_disperser']}; concrete geometry parameters are in candidate JSON. Local derivative at 400nm is {r['cross_dispersion_dy_dlambda_400nm_mm_per_nm']:.7g}mm/nm. CaF2 uses 60deg prism Sellmeier slope near minimum deviation; grism uses a 600 lines/mm transmission grating equation only. No efficiency is set to 100%. Propagating orders satisfy |m*lambda/d-sin(alpha)|<=1 and remain unsorted. The coordinate map is a local reference, not a validated full-band CCD image.

## Conclusion
No candidate PASS. Physical cross-disperser order separation, edge clearance, real Delta_lambda<=.04nm and efficiency remain unqualified. Stage B requires coordinator review.
"""
(OUT/'A_READY_REPORT_v1.md').write_text(report,encoding='utf-8')
print(json.dumps({'rows':len(rows),'top':{k:r[k] for k in ['fiber_pitch_mm','blaze_deg','echelle_lines_per_mm','spectrograph_F_number','arms','f_col_0p04nm_mm','classification']},'elapsed_s':meta['elapsed_s']},ensure_ascii=False))
