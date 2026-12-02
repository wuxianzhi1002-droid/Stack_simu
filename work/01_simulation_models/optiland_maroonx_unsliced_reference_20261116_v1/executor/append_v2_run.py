from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py')
s='''
start=time.time()
# Cache exact science-order intervals and propagating parasitic order intervals: 15 unique grating/blaze pairs.
order_cache={(g,b):scientific_orders(g,b) for g in S['echelle_lines_per_mm'] for b in S['blaze_deg']}
parasitic_cache={(g,b):parasitic_orders(g,b) for g in S['echelle_lines_per_mm'] for b in S['blaze_deg']}
axes=[S['physical_fiber_pitch_mm'],S['blaze_deg'],S['echelle_lines_per_mm'],S['entrance_fnumber'],S['pupil_compression'],S['camera_fnumber'],Q['detector_pixel_um'],Q['detector_axis_pixels'],Q['detector_axis_pixels'],[1,2,3],S['cross_disperser']]
rows=[calc(v,order_cache,parasitic_cache) for v in itertools.product(*axes)]
# Priority: reference budgets, fewer arms, 10-px same-color fiber gap, area, max dimension.
for r in rows:r['_rank']=(not r['reference_budget_gate'],r['arms'],r['same_wavelength_fiber_edge_gap_px']<10,r['total_CCD_area_mm2'],max(r['projected_echelle_footprint_mm'],r['CCD_width_mm'],r['CCD_height_mm']))
rows.sort(key=lambda r:r['_rank'])
for r in rows:r.pop('_rank')
# Main scan is scalar-only; order arrays are stored once in the cache sidecar.
scalar_rows=[]
for r in rows:scalar_rows.append({k:v for k,v in r.items() if k not in ('propagating_orders','arm_cuts_nm','arm_overlap_nm')})
keys=list(scalar_rows[0])
with open(OUT/'stageA_full_scan_v2.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(scalar_rows)
order_side={'science_orders':{f'{g}_{b}':v[1] for (g,b),v in order_cache.items()},'propagating_orders':{f'{g}_{b}':v for (g,b),v in parasitic_cache.items()}}
(OUT/'stageA_order_cache_v1.json').write_text(json.dumps(order_side,ensure_ascii=False,indent=2),encoding='utf-8')
# At most 3 candidate records per arm; candidate JSONs carry exact order intervals and physical cross-disperser mapping.
selected=[]
for arm in (1,2,3):
 cand=[r for r in rows if r['arms']==arm][:3]
 for r in cand:
  if r['cross_disperser']=='CaF2_prism':mp,params=prism_map(r['camera_focal_length_mm'])
  else:mp,params=grism_map(r['camera_focal_length_mm'])
  r['cross_disperser_full_band_mapping']=mp;r['cross_disperser_parameters']=params
  r['science_order_intervals']=order_cache[(r['echelle_lines_per_mm'],r['blaze_deg'])][1]
  selected.append(r)
 (OUT/f'stageA_candidates_{arm}arm_v2.json').write_text(json.dumps({'arms':arm,'classification':'packable_upper_bound only; not PASS','candidates':cand},ensure_ascii=False,indent=2),encoding='utf-8')
# Full-core five-fiber pseud-slit and NA/F# relation figures.
fig,ax=plt.subplots(figsize=(8,5))
for j in range(5):ax.add_patch(plt.Circle((0,j*.8),.1,fc=f'C{j}',alpha=.8));ax.text(.15,j*.8,f'F{j+1}',va='center')
ax.set(aspect='equal',xlabel='Slit X (mm)',ylabel='Slit Y (mm)',title='Five unsliced circular 200 um cores; physical pitch example .8 mm');fig.tight_layout();fig.savefig(FIG/'pseudo_slit_full_core_v2.png',dpi=180);plt.close(fig)
ff=np.linspace(2,12,200);fig,ax=plt.subplots(figsize=(8,5));ax.plot(ff,[na_f(z) for z in ff]);ax.axhline(NAACC,ls='--',label=f'40% source acceptance NA={NAACC:.5f}');ax.axhline(NA,ls=':',label='full source NA=.22');ax.set(xlabel='F-number',ylabel='NA=1/sqrt(1+4F^2)',title='F/# and sine-invariant mapping');ax.grid();ax.legend();fig.tight_layout();fig.savefig(FIG/'pupil_fnumber_acceptance_v2.png',dpi=180);plt.close(fig)
# Top row illustrative coordinate plot; not a validated CCD spectrum.
r=rows[0];fig,ax=plt.subplots(figsize=(9,5));aa=math.radians(r['blaze_deg']);d=1/r['echelle_lines_per_mm']
for o in order_cache[(r['echelle_lines_per_mm'],r['blaze_deg'])][1]:
 xs=[];ys=[]
 for L in np.linspace(o['lambda_min_nm'],o['lambda_max_nm'],30):
  sb=o['m']*L*1e-6/d-math.sin(aa)
  if abs(sb)<=1:xs.append(r['camera_focal_length_mm']*math.tan(math.asin(sb)));ys.append((L-400)*r['cross_disperser_dy_dlambda_400nm_mm_per_nm'])
 if len(xs)>1:ax.plot(xs,ys,lw=.5)
ax.set(xlabel='Echelle ideal-camera x (mm)',ylabel='Local-linear cross-dispersion y (mm)',title='Stage-A reference illustration; not validated spectrum');ax.grid();fig.tight_layout();fig.savefig(FIG/'stageA_reference_order_map_v2.png',dpi=180);plt.close(fig)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta={'task_id':C['task_id'],'stage':'A_ONLY','rows':len(rows),'unique_order_cache_pairs':len(order_cache),'seed':SEED,'elapsed_s':time.time()-start,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,'matplotlib':matplotlib.__version__,'PDF_sha256':'afdcd119e6497407a980bcd9ee3dcd224c769fca43c4c99f90adc7ace9058eff','CaF2_source_local_sha256':sha(EX/'caf2_source_reference.json'),'CaF2_original_sha256':'82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6','contract_sha256':sha(TASK/'dispatch/frozen_contract_v1.json'),'source_manifest_sha256':sha(TASK/'dispatch/source_manifest_v1.json'),'native_trace':False,'stage_B_C_started':False}
(OUT/'stageA_run_metadata_v2.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');(LOG/'stageA_run_v2.log').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
r=rows[0]
report=f'''# Stage A — first-order matching and structure budget\n\n## Scope\nDeterministic frozen Cartesian first-order screen with ideal reference camera only. Not full native Optiland, wave PSF, absolute efficiency, manufacturing, or real-resolution qualification. Every output remains packable_upper_bound, not PASS; continuous order sorting and physical edge clearance need Stage B.\n\n## Source / pseudo-slit\nFive unsliced 200um circular fibers; unit full-source denominator per fiber with uniform radiance over the core and full NA=.22 cone. End-face flux integrates cos(theta)dOmega, hence the 40% circular-cone acceptance corresponds to NAacc={NAACC:.9f}, half-angle={math.degrees(math.asin(NAACC)):.5f}deg. F-number convention is NA(F)=1/sqrt(1+4F^2); ideal sine invariant M=NAacc/(NAout). F/10 maps core support to .557256mm; f/2 reference image gives .114738mm, 8.499px at 13.5um. A slower accepted cone enlarges the image; no free shrink/angle change.\n\n## Source linewidth necessary budget\nAt 600nm, circular uniform-core geometric FWHM is sqrt(3)/2 of projected full support, distinct from full support and diffraction PSF. Row-specific calculations use the relayed core image, not physical core alone. Top row: f_col={r['f_col_for_004nm_mm']:.2f}mm, beam={r['beam_diameter_mm']:.2f}mm, projected grating footprint={r['projected_echelle_footprint_mm']:.2f}mm.\n\n## Echelle orders\nScientific blaze orders are computed from K=2d sin(blaze) and FSR boundaries m±0.5, with clipped 200–600nm intervals. Propagating parasitic integer orders are separately enumerated from |sin(beta)|<=1; they are not treated as useful blaze orders and are not assumed sorted. The unique cache contains 15 grating/blaze pairs.\n\n## Scan and channelization\nFull Cartesian rows={len(rows)}. Main CSV stores scalar fields and keys; order intervals are deduplicated in stageA_order_cache_v1.json. 1/2/3-arm cuts are balanced-load estimates over sampled wavelength and include 4nm overlap; they are not physical splitter proof or independent ideal warp. Candidate JSONs contain full 401-point CaF2 or grism cross-disperser coordinate mappings.\n\n## Cross disperser\nCaF2 uses fixed 30deg incidence and 60deg apex, Corning Code9575 Sellmeier data (2014, 185–2326nm) and Snell refraction at both faces, at 401 wavelengths. Grism mapping uses a fixed 600 lines/mm transmission grating and enumerates q=±1..±3 propagating outputs; no VPH efficiency is modeled. These are physical first-order reference mappings with fixed geometry, not complete surfaces/clear apertures/optical path or validated output. Parasitic grism orders remain unsorted; no real efficiency is assumed 100%.\n\n## Conclusion\nNo candidate PASS. CCD full edge clearance, real cross-disperser order separation, camera distortion, true PSF/resolution and efficiency are not qualified. Stage A is ready for coordinator audit; Stage B/C not started.\n'''
(OUT/'A_READY_REPORT_v2.md').write_text(report,encoding='utf-8')
print(json.dumps({'rows':len(rows),'top':{k:r[k] for k in ['fiber_pitch_mm','blaze_deg','echelle_lines_per_mm','arms','f_col_for_004nm_mm','classification']},'elapsed_s':meta['elapsed_s']},ensure_ascii=False))
'''
with p.open('a',encoding='utf-8') as f:f.write(s)
print('appended cached full-grid section')
