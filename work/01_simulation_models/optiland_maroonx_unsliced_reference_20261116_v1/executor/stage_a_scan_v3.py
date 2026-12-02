from pathlib import Path
import json,math,itertools,csv,hashlib,sys,platform,time,importlib.util
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[4];TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';EX=TASK/'executor';OUT=EX/'results';FIG=EX/'figures';LOG=EX/'logs'
for d in (OUT,FIG,LOG):d.mkdir(parents=True,exist_ok=True)
C=json.loads((TASK/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'));S=C['scan'];Q=C['requirements'];SRC=C['source'];NA=SRC['NA'];CORE=SRC['core_diameter_um']/1000;NAACC=NA*math.sqrt(Q['min_entrance_geometric_acceptance_each_fiber'])
ms=importlib.util.spec_from_file_location('core',EX/'stage_a_core_v3.py');m=importlib.util.module_from_spec(ms);ms.loader.exec_module(m)
ks=importlib.util.spec_from_file_location('kernel',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(ks);ks.loader.exec_module(k)
# all frozen combinations: CCD axes are independently varied but kept equal as the specified Nx/Ny square family.
axes=[S['physical_fiber_pitch_mm'],S['blaze_deg'],S['echelle_lines_mm'],S['entrance_fnumber'],S['pupil_compression'],S['camera_fnumber'],Q['detector_pixel_um'],Q['detector_axis_pixels'],Q['detector_axis_pixels'],Q['allowed_simultaneous_arms'],S['cross_disperser']]
rows=[];order_cache={(g,b):m.orders(g,b) for g in S['echelle_lines_mm'] for b in S['blaze_deg']}
start=time.time();total=math.prod(len(x) for x in axes);assert total==388800,total
for v in itertools.product(*axes):
 r=None
 pitch,blaze,g,Fin,pc,Fcamno,pix,Nx,Ny,arms,cd=v
 K,science,prop=order_cache[(g,blaze)];NAout=m.na_f(Fin);M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)
 fcol=math.sqrt(3)/2*core*600/(2*math.tan(a)*.04);beam=fcol/Fin;Dp=beam/pc;Fcam=Fcamno*Dp;pcout=NAout*pc
 Mcam=NAACC/m.na_f(Fcamno);corecam=CORE*Mcam;pitchcam=pitch*Mcam;px=pix/1000;fiveh=4*pitchcam+corecam
 K,science,prop=order_cache[(g,blaze)];d=1/g;edge_invalid=[];fullbetas=[]
 # The exact Littrow blaze construction uses chief incidence angle = blaze; finite-core rays are validated later by angular helper.
 for o in science:
  for lam in (o['lambda_min_nm'],o['lambda_max_nm']):
   z=o['m']*lam*1e-6/d-math.sin(a)
   if abs(z)<=1:fullbetas.append(math.asin(z))
   else:edge_invalid.append([o['m'],lam,z])
 xspan=Fcam*pc*(max(fullbetas)-min(fullbetas)) if fullbetas else math.inf
 # Fixed cross-disperser maps are traced by frozen-angle helper at proposal stage; full-span envelope is only an area bound.
 fwhm=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.tan(a)*fcol)
 cw=Nx*px;ch=Ny*px;area=arms*cw*ch
 # arm partition load balancing at 0.1nm map, with explicit 4nm overlap; retain actual per-arm intervals and x spans.
 lamgrid=np.linspace(200,600,4001);load=np.zeros(lamgrid.size,dtype=np.int32)
 for o in science:load+=(lamgrid>=o['lambda_min_nm'])&(lamgrid<=o['lambda_max_nm'])
 cuts=[]
 for j in range(1,arms):cuts.append(float(lamgrid[min(len(lamgrid)-1,np.searchsorted(np.cumsum(load),load.sum()*j/arms))]))
 bounds=[200.,*cuts,600.];arm_records=[]
 for j in range(arms):
  lo=max(200.,bounds[j]-(2 if j else 0));hi=min(600.,bounds[j+1]+(2 if j<arms-1 else 0));ab=[];invalid=[];norders=0
  for o in science:
   qlo=max(lo,o['lambda_min_nm']);qhi=min(hi,o['lambda_max_nm'])
   if qhi<=qlo:continue
   norders+=1
   for lam in (qlo,qhi):
    z=o['m']*lam*1e-6/d-math.sin(a)
    if abs(z)<=1:ab.append(math.asin(z))
    else:invalid.append({'m':o['m'],'lambda_nm':lam})
  xs=Fcam*pc*(max(ab)-min(ab)) if ab else math.inf
  arm_records.append({'band_nm':[lo,hi],'science_order_count':norders,'primary_x_span_mm':xs,'invalid_beta_endpoints':invalid,'x_fits_CCD':xs<=cw and not invalid})
 # Candidate classification deliberately remains upper-bound; the ray kernel supplies fixed-pose cross-axis and overlap tests on finalists.
 rows.append({'fiber_pitch_mm':pitch,'blaze_deg':blaze,'echelle_lines_per_mm':g,'entrance_F_number':Fin,'pupil_compression':pc,'camera_F_number':Fcamno,'pixel_um':pix,'Nx':Nx,'Ny':Ny,'arms':arms,'cross_disperser_contract':cd,'accepted_NA':NAACC,'full_source_acceptance_fraction':Q['min_entrance_geometric_acceptance_each_fiber'],'relay_output_NA':NAout,'relay_sine_invariant_M':M,'pseudo_slit_core_full_diameter_mm':core,'pseudo_slit_pitch_mm':pitchi,'five_fiber_full_support_mm':fiveh,'input_f_col_for_004nm_mm':fcol,'input_beam_diameter_mm':beam,'projected_echelle_footprint_mm':beam/math.cos(a),'camera_focal_length_mm':Fcam,'compressed_pupil_diameter_mm':Dp,'compressed_output_NA':pcout,'camera_core_full_support_mm':corecam,'camera_fiber_pitch_mm':pitchcam,'same_wavelength_fiber_edge_gap_px':(pitchcam-corecam)/px,'five_fiber_height_with_2px_interfiber_gaps_mm':fiveh+8*px,'five_fiber_height_with_10px_interfiber_gaps_mm':fiveh+40*px,'uniform_circle_600nm_geometric_FWHM_nm':fwhm,'science_order_count':len(science),'science_order_min':science[0]['m'] if science else None,'science_order_max':science[-1]['m'] if science else None,'propagating_integer_order_count':len(prop),'propagating_orders_json_key':f'{g}_{blaze}','K_m_times_nm':K,'primary_x_full_band_span_mm':xspan,'invalid_primary_samples':edge_invalid,'arm_metrics':arm_records,'arm_cuts_nm':cuts,'arm_overlap_nm':[[max(200,c-2),min(600,c+2)] for c in cuts],'CCD_width_mm':cw,'CCD_height_mm':ch,'total_CCD_area_all_arms_mm2':area,'reference_x_budget_fits_all_arms':all(x['x_fits_CCD'] for x in arm_records),'source_only_y_budget_fits':(fiveh+8*px<=ch),'reference_budget_screen':bool(science) and not edge_invalid and fwhm<=.04 and all(x['x_fits_CCD'] for x in arm_records) and fiveh+8*px<=ch,'candidate_PASS':False,'classification':'packable_upper_bound','cross_axis_status':'not_evaluated_in_full_grid','physical_efficiency_known':False})
# Save complete parasitic and science order table without polluting every grid row.
order_side={'definition':'Littrow blaze science intervals m±0.5; propagating parasitic integer q from exact continuous interval |q*lambda*g*1e-6-sin(blaze)|<=1, including q=0','pairs':{f'{g}_{b}':{'K_m_times_nm':x[0],'science_orders':x[1],'all_propagating_integer_orders':x[2]} for (g,b),x in order_cache.items()}}
(OUT/'stageA_orders_v3.json').write_text(json.dumps(order_side,ensure_ascii=False,indent=2),encoding='utf-8')
# Strict scan ranking: hard reference constraints, fewer arms, 10px same-channel gap, area then element dimension.
def rank(r):return (not r['reference_budget_screen'],r['arms'],r['same_wavelength_fiber_edge_gap_px']<10,r['total_CCD_area_all_arms_mm2'],max(r['input_beam_diameter_mm'],r['CCD_width_mm'],r['CCD_height_mm']))
rows.sort(key=rank)
with open(OUT/'stageA_full_scan_v3.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
 for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
scan_head={'task_id':C['task_id'],'combinations':len(rows),'unique_echelle_pairs':len(order_cache),'grid_axes':{k:len(v) for k,v in zip(['pitch','blaze','density','entrance_F','pupil_compression','camera_F','pixel','Nx','Ny','arms','cross_disperser'],axes)},'rows':[{k:v for k,v in r.items() if k not in ('arm_metrics','invalid_primary_samples')} for r in rows]}
(OUT/'stageA_full_scan_v3.json').write_text(json.dumps(scan_head,ensure_ascii=False,indent=2),encoding='utf-8')
# Evaluate top 3 candidate designs per arm count for both optical cross dispersers with the independent non-native 3D fixed-angle helper.
# Contract option maps to the exact fixed CaF2 prism and fixed CaF2 surface-grism in the helper.
representatives=[]
for arms in (1,2,3):
 group=[r for r in rows if r['arms']==arms]
 used=set()
 for r in group:
  # Need one finalist for each distinct cross type; keep up to three per arm after dedup.
  if r['cross_disperser_contract'] in used:continue
  used.add(r['cross_disperser_contract']);representatives.append(r)
  if len(used)==2:break
 # Fill remaining representatives from next ranked configurations, deduplicating optics and identical parameter vectors.
 if len(used)<2 and group:representatives.extend([x for x in group if x not in representatives][:2-len(used)])
angle_results=[];key=lambda cd:'prism' if cd=='CaF2_prism' else 'grism'
for r in representatives:
 P=k.parameters(blaze=r['blaze_deg'],density=r['echelle_lines_per_mm'],entrance_F=r['entrance_F_number'],compression=r['pupil_compression'],camera_F=r['camera_F_number'],pitch=r['fiber_pitch_mm'],pixel=r['pixel_um'])
 # Pupil/chief vector angle crosscheck and echelle coverage remain tied to the same frozen order list.
 result=k.cross_section_screen(P,key(r['cross_disperser_contract']),band=(200.,600.),nodes=17,boundary=32,xstep_pixels=0.5)
 result.update({'scan_row':{x:r[x] for x in ['arms','fiber_pitch_mm','blaze_deg','echelle_lines_per_mm','entrance_F_number','pupil_compression','camera_F_number','pixel_um','Nx','Ny','cross_disperser_contract']},'reference_parameters':P,'coverage_rule':'fixed physical orientation; one shared chief-axis camera frame per arm; no order translations; invalid angle samples counted, never renormalized','classification':'finite-node non-native angular-reference check; not native Optiland or an instrument pass'})
 angle_results.append(result)
(OUT/'stageA_3d_angle_finalists_v3.json').write_text(json.dumps({'scope':'Top-ranked reference budget representatives for each arm count and cross-disperser type; all remain non-native finite-node checks','nodes_per_order':17,'core_boundary_samples':32,'cross_section_step_pixels':0.5,'finalists':angle_results},ensure_ascii=False,indent=2),encoding='utf-8')
# Plot five circular source cores; analytical source/pupil map and top finalist geometry projections.
fig,ax=plt.subplots(figsize=(8,5));pitch=0.8
for j in range(5):ax.add_patch(plt.Circle((0,(j-2)*pitch),.1,fc=f'C{j}',alpha=.8));ax.text(.15,(j-2)*pitch,f'Fiber {j+1}',va='center')
ax.set(aspect='equal',xlabel='Slit X (mm)',ylabel='Slit Y (mm)',title='Five unsliced circular cores, 200 um diameter; example physical pitch 0.8 mm');fig.tight_layout();fig.savefig(FIG/'pseudo_slit_full_core_v3.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));ff=np.linspace(5,12,200);ax.plot(ff,[m.na_f(x) for x in ff],label='relay output NA(F)');ax.axhline(NAACC,ls='--',label='accepted input NA (40%)');ax.set(xlabel='Entrance relay F/#',ylabel='NA',title='Sine-invariant relay: larger F/# increases core image size');ax.grid();ax.legend();fig.tight_layout();fig.savefig(FIG/'input_relay_budget_v3.png',dpi=160);plt.close(fig)
# Metadata, reproducibility hashes, and checkpoint.
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();meta={'task_id':C['task_id'],'grid_rows':len(rows),'unique_order_pairs':len(order_cache),'angle_finalists':len(angle_results),'angle_evaluations':[{ 'orders':x['order_count'],'invalid':x['invalid'],'total':x['total'],'span_mm':x.get('span_mm'),'gap_pixels':x.get('minimum_common_x_edge_gap_pixels')} for x in angle_results],'elapsed_seconds':time.time()-start,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__,'matplotlib':matplotlib.__version__,'frozen_contract_sha256':sha(TASK/'dispatch/frozen_contract_v1.json'),'source_manifest_sha256':sha(TASK/'dispatch/source_manifest_v1.json'),'caF2_material_sha256':sha(EX/'caf2_source_reference.json'),'reference_kernel_sha256':sha(EX/'angular_reference_kernel_v2_copy.py'),'native_optiland_trace':False,'stage_B_C_started':False,'random_seed':None,'deterministic':True}
(OUT/'stageA_run_metadata_v3.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');(LOG/'stageA_run_v3.log').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
checkpoint={'stage':'A_COMPLETE_WAITING_COORDINATOR_REVIEW','completed':'388800 frozen first-order rows plus finite-node finalist angle checks','remaining':'coordinator independent audit; no B/C by executor','output':str(OUT)};(OUT/'stageA_checkpoint_v3.json').write_text(json.dumps(checkpoint,ensure_ascii=False,indent=2),encoding='utf-8')
# Candidate outputs are explicitly budget nominees; selection separate from angle acceptance.
for arms in (1,2,3):
 nominees=[]
 for r in rows:
  if r['arms']==arms and len(nominees)<3:nominees.append(r)
 (OUT/f'stageA_budget_nominees_{arms}arm_v3.json').write_text(json.dumps({'arm_count':arms,'classification':'budget nominees only; packable_upper_bound; none is a validated pass','nominees':nominees},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rows':len(rows),'elapsed_seconds':meta['elapsed_seconds'],'budget_screens':sum(x['reference_budget_screen'] for x in rows),'angle_finalists':len(angle_results),'outputs':list(p.name for p in OUT.glob('*v3*') if p.is_file())},ensure_ascii=False))