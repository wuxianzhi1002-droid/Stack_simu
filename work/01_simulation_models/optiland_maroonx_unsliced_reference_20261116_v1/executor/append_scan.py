from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan.py')
s='''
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
(OUT/'stageA_run_metadata_v1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');(LOG/'stageA_run_v1.log').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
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
'''
with p.open('a',encoding='utf-8') as f:f.write(s)
print('appended scan/output section')
