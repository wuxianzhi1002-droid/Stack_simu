from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan.py')
code='''from pathlib import Path
import csv,json,math,itertools,hashlib,sys,platform,time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';EX=TASK/'executor';OUT=EX/'results';FIG=EX/'figures';LOG=EX/'logs'
for p in (OUT,FIG,LOG):p.mkdir(parents=True,exist_ok=True)
C=json.loads((TASK/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'));S=C['scan'];REQ=C['requirements'];SRC=C['source']
NA=SRC['NA'];CORE=SRC['core_diameter_um']/1000;PITCHES=S['physical_fiber_pitch_mm'];ETA=REQ['min_entrance_geometric_acceptance_each_fiber'];NAACC=NA*math.sqrt(ETA);BAND=(200.,600.);FIBERS=SRC['fibers'];SEED=20261116

def na_f(f):return 1/math.sqrt(1+4*f*f)
def f_from_na(n):return math.sqrt(1-n*n)/(2*n)
def orders_for(g,alpha_deg):
 d=1/g;a=math.radians(alpha_deg);lo_m=max(1,int(math.floor(d*(math.sin(a)-1)*1e6/600))-1);hi_m=int(math.ceil(d*(math.sin(a)+1)*1e6/200))+1;out=[]
 for m in range(lo_m,hi_m+1):
  lo=max(200.,d*(math.sin(a)-1)*1e6/m);hi=min(600.,d*(math.sin(a)+1)*1e6/m)
  if hi>lo:out.append({'m':m,'lambda_min_nm':lo,'lambda_max_nm':hi,'FSR_center_nm':((lo+hi)/2)/m})
 return out

def cd_reference(kind,Fcam):
 # A geometric derivative reference at 400nm; no real clear-aperture/order-sorting claim.
 lam=.4
 if kind=='CaF2_prism':
  B=[.5675888,.1737905,.0200179];Q=[.005101829,.0182149,.026573];n=math.sqrt(1+sum(b*lam**2/(lam**2-q) for b,q in zip(B,Q)));dn_dum=sum(-b*lam*q/(lam**2-q)**2 for b,q in zip(B,Q))/n
  dth=math.radians(60)*abs(dn_dum)*1e-3
  return Fcam*dth,{'material':'CaF2','apex_angle_deg':60,'n_400nm':n,'camera_f_mm':Fcam,'method':'first-order minimum-deviation derivative; physical Snell path unverified'}
 gd=1/600;arg=.4e-3/gd;dth=1e-6/(gd*math.sqrt(1-arg*arg))
 return Fcam*dth,{'carrier_lines_mm':600,'transmission_order':1,'camera_f_mm':Fcam,'method':'transmission grating equation geometry only; no VPH efficiency/order sorting'}

def calc(v):
 pitch,blaze,g,Fin,pc,Fcam,pix,Nx,Ny,arms,cd=v
 # Uniform-radiance end-face flux integrated with cos(theta)dOmega gives circular-cone fraction NAacc^2/NA^2.
 nsrc=NAACC
 nout=na_f(Fin)/pc
 acceptance=min(1.,(nsrc/NA)**2) if nout<=nsrc else min(1.,(nsrc/nout)**2) # report separate source angular acceptance
 # Prescribed 40% accepted cone, relay preserves sine invariant M=NAin/NAout.
 nout_ref=na_f(Fin);M=NAACC/nout_ref;core_img=CORE*M;pitch_img=pitch*M
 # Ideal unsliced circular-source linewidth near Littrow; projected core width D*cos(blaze), dlam/dx=d*cos(alpha)/(m*f).
 a=math.radians(blaze);fc=math.sqrt(3)/2*CORE*600*math.cos(a)/(2*math.sin(a)*.04);beam=fc/Fin;proj=beam/math.cos(a)
 fwhm=math.sqrt(3)/2*CORE*600*math.cos(a)/(2*math.sin(a)*fc)
 ords=orders_for(g,blaze);px=pix/1000
 fulltrain=(FIBERS-1)*pitch_img+core_img;edgegap_px=(pitch_img-core_img)/px
 need_y=FIBERS*core_img+(FIBERS-1)*2*px;goal_y=FIBERS*core_img+(FIBERS-1)*10*px
 dy,cdp=cd_reference(cd,Fcam);span_y=dy*400
 # Quantized load-balancing arm cuts; overlap 4nm each side, heuristic only.
 grid=np.linspace(200,600,4001);density=np.zeros(grid.size,dtype=int)
 for o in ords:density+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 cum=np.cumsum(density);cuts=[]
 for j in range(1,arms):cuts.append(float(grid[min(len(grid)-1,np.searchsorted(cum,cum[-1]*j/arms))]))
 overlaps=[[max(200,c-2),min(600,c+2)] for c in cuts]
 # Primary dispersion on each order is computed from grating equation; overall angular support defines reference X span.
 betas=[];d=1/g
 for o in ords:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*L*1e-6/d-math.sin(a)
   if abs(z)<=1:betas.append(math.asin(z))
 xspan=Fcam*(max(betas)-min(betas)) if betas else math.inf
 ccdw=Nx*px;ccdh=Ny*px;area=arms*ccdw*ccdh
 # Stage-A reference result explicitly cannot pass physical edge clearance or all parasitic-order sorting.
 hard=(fwhm<=.04+1e-12 and acceptance>=ETA-1e-12 and xspan<=ccdw and max(span_y,need_y)<=ccdh and len(ords)>0)
 return {'pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'spectrograph_F_number':Fin,'pupil_compression':pc,'reference_camera_F_number':Fcam,'pixel_um':pix,'CCD_Nx':Nx,'CCD_Ny':Ny,'simultaneous_arms':arms,'cross_disperser':cd,'source_NA':NA,'accepted_NA':NAACC,'accepted_half_angle_deg':math.degrees(math.asin(NAACC)),'accepted_cone_F_number':f_from_na(NAACC),'angular_acceptance_fraction_full_source':ETA,'relay_output_NA':na_f(Fin),'relay_sine_invariant_magnification':M,'pseudo_slit_core_full_support_mm':core_img,'pseudo_slit_pitch_mm':pitch_img,'pseudo_slit_full_fiber_train_support_mm':fulltrain,'fiber_edge_clearance_at_slit_px':edgegap_px,'five_fiber_height_with_2px_edge_gaps_mm':need_y,'five_fiber_height_with_10px_edge_gaps_mm':goal_y,'collimator_f_required_0p04nm_mm':fc,'collimated_beam_diameter_mm':beam,'projected_echelle_footprint_mm':proj,'uniform_circular_core_geometric_FWHM_at_600nm_nm':fwhm,'order_count':len(ords),'order_min':ords[0]['m'] if ords else None,'order_max':ords[-1]['m'] if ords else None,'order_intervals_and_FSR':ords,'reference_primary_dispersion_span_mm':xspan,'cross_disperser_parameters':cdp,'cross_disperser_dy_dlambda_at_400nm_mm_per_nm':dy,'reference_cross_dispersion_span_mm':span_y,'CCD_width_mm':ccdw,'CCD_height_mm':ccdh,'total_CCD_area_mm2':area,'reference_x_fit':xspan<=ccdw,'reference_y_fit':max(span_y,need_y)<=ccdh,'reference_hard_budget_screen':hard,'physical_cross_disperser_validated':False,'edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_cutpoints_nm':cuts,'arm_overlap_intervals_nm':overlaps}

start=time.time();axes=[S['physical_fiber_pitch_mm'],S['blaze_deg'],S['echelle_lines_mm'],S['entrance_fnumber'],S['pupil_compression'],S['camera_fnumber'],REQ['detector_pixel_um'],REQ['detector_axis_pixels'],REQ['detector_axis_pixels'],[1,2,3],S['cross_disperser']]
rows=[]
for v in itertools.product(*axes):rows.append(calc(v))
# Source acceptance is fixed by contract; the scan must not grant free NA acceptance via relay F/#.
for r in rows:
 r['_rank']=(not r['reference_hard_budget_screen'],r['simultaneous_arms'],r['fiber_edge_clearance_at_slit_px']<10,r['total_CCD_area_mm2'],max(r['projected_echelle_footprint_mm'],r['CCD_width_mm'],r['CCD_height_mm']))
rows.sort(key=lambda r:r['_rank'])
for r in rows:r.pop('_rank')
keys=list(rows[0]);
def serial(v):return json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v
with open(OUT/'stageA_full_scan_v1.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows([{k:serial(x) for k,x in r.items()} for r in rows])
(OUT/'stageA_full_scan_v1.json').write_text(json.dumps({'task_id':C['task_id'],'row_count':len(rows),'seed':SEED,'source':SRC,'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
for arm in [1,2,3]:
 (OUT/f'stageA_candidates_{arm}arm_v1.json').write_text(json.dumps({'arm_count':arm,'classification':'packable_upper_bound only; not validated PASS','candidates':[r for r in rows if r['simultaneous_arms']==arm][:3]},ensure_ascii=False,indent=2),encoding='utf-8')
# Diagrams.
fig,ax=plt.subplots(figsize=(8,5))
for j in range(5):ax.add_patch(plt.Circle((0,j*.8),.1,fc=f'C{j}',alpha=.8));ax.text(.15,j*.8,f'Fiber {j+1}',va='center')
ax.set(aspect='equal',xlabel='Pseudo-slit X (mm)',ylabel='Pseudo-slit Y (mm)',title='Five unsliced 200 µm circular cores (example physical pitch 0.8 mm)');fig.tight_layout();fig.savefig(FIG/'pseudo_slit_full_core_v1.png',dpi=180);plt.close(fig)
ff=np.linspace(2,12,200);fig,ax=plt.subplots(figsize=(8,5));ax.plot(ff,[na_f(x) for x in ff]);ax.axhline(NAACC,ls='--',label=f'accepted NA={NAACC:.5f}');ax.axhline(NA,ls=':',label='source NA=0.22');ax.set(xlabel='F-number',ylabel='NA=1/sqrt(1+4F^2)',title='F-number / sine-invariant pupil relation');ax.grid();ax.legend();fig.tight_layout();fig.savefig(FIG/'pupil_fnumber_acceptance_v1.png',dpi=180);plt.close(fig)
r=rows[0];fig,ax=plt.subplots(figsize=(9,5));a=math.radians(r['blaze_deg']);d=1/r['echelle_lines_per_mm']
for o in r['order_intervals_and_FSR']:
 ll=np.linspace(o['lambda_min_nm'],o['lambda_max_nm'],32);xx=[];yy=[]
 for L in ll:
  z=o['m']*L*1e-6/d-math.sin(a)
  if abs(z)<=1:xx.append(r['reference_camera_F_number']*math.tan(math.asin(z)));yy.append((L-400)*r['cross_disperser_dy_dlambda_at_400nm_mm_per_nm'])
 if len(xx)>1:ax.plot(xx,yy,lw=.5)
ax.set(xlabel='Echelle ideal-reference X (mm)',ylabel='Cross-disperser local-linear Y (mm)',title='Stage-A coordinate illustration; physical mapping not validated');ax.grid();fig.tight_layout();fig.savefig(FIG/'stageA_reference_order_map_v1.png',dpi=180);plt.close(fig)
# Metadata, report, and run logs.
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta={'task_id':C['task_id'],'stage':'A_ONLY','cartesian_rows':len(rows),'seed':SEED,'elapsed_s':time.time()-start,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,'matplotlib':matplotlib.__version__,'source_pdf_sha256':'afdcd119e6497407a980bcd9ee3dcd224c769fca43c4c99f90adc7ace9058eff','contract_sha256':sha(TASK/'dispatch/frozen_contract_v1.json'),'source_manifest_sha256':sha(TASK/'dispatch/source_manifest_v1.json'),'native_trace_run':False,'stage_B_C_started':False}
(OUT/'stageA_run_metadata_v1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
(LOG/'stageA_run_v1.log').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
r=rows[0]
report=f'''# Stage A — first-order matching / structure budget\n\n## Scope and result class\nThis is a deterministic first-order screen with ideal reference imaging, not full native Optiland, not wave PSF, absolute optical efficiency, manufacturability, or real-resolution qualification. Every row is `packable_upper_bound`, not PASS: physical cross-disperser propagation/order sorting and continuous full-edge clearances remain unverified.\n\n## Source, acceptance and pseudo-slit mapping\nFive independent unsliced 200µm circular cores are retained. Each fiber full-source denominator is unit radiance weight; source radiance is uniform over the full core and full NA=0.22 cone. End-face flux integrates cos(theta)dOmega, so circular-cone acceptance fraction is (NA_acc/NA)^2; at 40%, NA_acc={NAACC:.9f}, half-angle={math.degrees(math.asin(NAACC)):.5f}deg. The air F-number convention is NA(F)=1/sqrt(1+4F^2). The ideal sine invariant gives M=NA_acc/NA_out. At F/10 the relayed core support is 0.557256mm; at F/2 the reference core support is 0.114738mm, 8.499 pixels at 13.5µm. A slower cone increases image size; no free simultaneous demagnification is applied. These isotropic relations are restricted screens, not a physical global bound.\n\n## Unsliced linewidth budget\nAt blaze 46deg the 600nm necessary source-limited geometric budget for 0.04nm is computed per candidate using circular-core FWHM=sqrt(3)/2 times projected full support. Full support is also separately recorded; it is not 3.5 pixels and neither is a diffraction PSF. For the selected first row f_col={r['collimator_f_required_0p04nm_mm']:.1f}mm, beam diameter={r['collimated_beam_diameter_mm']:.1f}mm, projected grating footprint={r['projected_echelle_footprint_mm']:.1f}mm.\n\n## Full scan\nFrozen Cartesian rows: {len(rows)}. Includes pitch/blaze/density/F-number/pupil compression/camera F/#/pixel/Nx/Ny/arm count/CaF2 or transmission grism geometry. Each row includes order intervals and FSR computed from its own grating equation, line-width and footprint budgets, fiber height/edge gaps, detector dimensions, cross-disperser parameters and explicit `physical_cross_disperser_validated=false`. Band cuts are load-balanced order-count heuristics with 4nm overlaps; they are not physical partition validation.\n\n## Cross disperser and parasitic orders\nCaF2 reference uses a 60deg prism and Sellmeier slope near minimum deviation; grism reference uses a 600 lines/mm transmission grating, geometry only. Coordinates use a derivative at 400nm; this is local linearization, not full-band prism Snell tracing or a validated spectrum. A grating order propagates when |m*lambda/d - sin(alpha)|<=1; all such orders are retained in the order table. No order-sorting filter/cross-disperser efficiency is assumed, and no efficiency is set to 100%.\n\n## Gate and next stage\nNo row is a candidate PASS because edge clearances and physical cross-disperser/order sorting are not validated. Stage A also does not qualify real Delta_lambda<=0.04nm. Coordinator review is required before Stage B.\n\nSee REPRODUCE.md and manifest for execution details.\n'''
(OUT/'A_READY_REPORT_v1.md').write_text(report,encoding='utf-8')
print(json.dumps({'rows':len(rows),'top':{k:r[k] for k in ['pitch_mm','blaze_deg','echelle_lines_per_mm','spectrograph_F_number','simultaneous_arms','collimator_f_required_0p04nm_mm','uniform_circular_core_geometric_FWHM_at_600nm_nm','classification']},'elapsed_s':meta['elapsed_s']},ensure_ascii=False))
'''
p.write_text(code,encoding='utf-8')
print('saved stage_a_scan.py')
