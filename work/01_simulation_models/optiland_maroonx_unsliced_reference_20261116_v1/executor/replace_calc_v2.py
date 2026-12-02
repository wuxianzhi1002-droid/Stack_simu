from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py')
s=p.read_text(encoding='utf-8')
a=s.index('def calc(v,order_cache,parasitic_cache):')
b=s.index('\nstart=time.time()',a)
new='''def calc(v,order_cache,parasitic_cache,cross_cache):
 pitch,blaze,g,Fin,pc,Fcamno,pix,Nx,Ny,arms,cd=v
 K,orders=order_cache[(g,blaze)];pars=parasitic_cache[(g,blaze)]
 # Input relay depends only on required accepted cone and spectrograph F/#. Compression is downstream only.
 NAout=na_f(Fin);M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)
 fcol=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*.04);beam=fcol/Fin;foot=beam/math.cos(a)
 # Compression shrinks the pupil and increases output cone; camera focal length is f/# times compressed pupil.
 pcNA=min(.999,pc*NAout);Dcompressed=beam/pc;Fcam=Fcamno*Dcompressed
 camera_M=NAACC/na_f(Fcamno);core_camera=CORE*camera_M;pitch_camera=pitch*camera_M;px=pix/1000
 gappx=(pitch_camera-core_camera)/px;h2=5*core_camera+8*px;h10=5*core_camera+40*px
 ck=(cd,round(Fcam,10)); cmap,cpar=cross_cache[ck]
 if cd=='CaF2_prism':yvals=[q['camera_y_mm'] for q in cmap if q['camera_y_mm'] is not None];cdorders=[]
 else:yvals=[q['camera_y_mm'] for rec in cmap for q in rec['orders'].values()];cdorders=sorted({int(q) for rec in cmap for q in rec['orders']})
 yspan=max(yvals)-min(yvals) if yvals else math.inf
 d=1/g;betas=[]
 for o in orders:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*L*1e-6/d-math.sin(a)
   if abs(z)<=1:betas.append(math.asin(z))
 xspan=Fcam*(max(betas)-min(betas)) if betas else math.inf
 cw=Nx*px;ch=Ny*px;area=arms*cw*ch
 grid=np.linspace(200,600,4001);load=np.zeros(grid.size,dtype=int)
 for o in orders:load+=(grid>=o['lambda_min_nm'])&(grid<=o['lambda_max_nm'])
 cum=np.cumsum(load);cuts=[float(grid[min(4000,np.searchsorted(cum,cum[-1]*j/arms))]) for j in range(1,arms)] if cum[-1] else []
 overlap=[[max(200,c-2),min(600,c+2)] for c in cuts]
 fx=xspan<=cw;fy=max(yspan,h2)<=ch
 fwhm=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*fcol)
 return {'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'spectrograph_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcamno,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser':cd,'accepted_NA':NAACC,'acceptance_fraction_full_source':ETA,'relay_output_NA':NAout,'relay_sine_invariant_M':M,'pseudo_slit_core_mm':core,'pseudo_slit_pitch_mm':pitchi,'full_five_fiber_train_mm':4*pitchi+core,'compressed_pupil_diameter_mm':Dcompressed,'compressed_output_NA':pcNA,'camera_core_support_mm':core_camera,'camera_fiber_pitch_mm':pitch_camera,'same_wavelength_fiber_edge_gap_px':gappx,'five_fiber_height_2px_gaps_mm':h2,'five_fiber_height_10px_gaps_mm':h10,'f_col_for_004nm_mm':fcol,'beam_diameter_mm':beam,'projected_echelle_footprint_mm':foot,'uniform_circle_geometric_FWHM_600nm_nm':fwhm,'K_m_nm':K,'science_order_count':len(orders),'science_order_min':orders[0]['m'] if orders else None,'science_order_max':orders[-1]['m'] if orders else None,'propagating_order_count':len(pars),'science_orders_key':f'{g}_{blaze}','propagating_orders_key':f'{g}_{blaze}_{blaze}','cross_disperser_parameters':cpar,'cross_disperser_orders':cdorders,'cross_disperser_span_mm':yspan,'camera_focal_length_mm':Fcam,'primary_dispersion_span_mm':xspan,'CCD_width_mm':cw,'CCD_height_mm':ch,'total_CCD_area_mm2':area,'reference_fit_x':fx,'reference_fit_y':fy,'reference_budget_gate':bool(orders) and fwhm<=.04 and fx and fy,'physical_edge_clearance_validated':False,'parasitic_orders_sorted':False,'classification':'packable_upper_bound','candidate_PASS':False,'arm_cuts_nm':cuts,'arm_overlap_nm':overlap}
'''
s=s[:a]+new+s[b:]
p.write_text(s,encoding='utf-8')
