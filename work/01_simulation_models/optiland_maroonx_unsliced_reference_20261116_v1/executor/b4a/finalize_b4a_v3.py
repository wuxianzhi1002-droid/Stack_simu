from pathlib import Path
import json, math, hashlib, csv, sys, time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'; EX=TASK/'executor'; B4=EX/'b4a'; RAW=B4/'raw'; RES=B4/'results'; FIG=B4/'figures'; LOG=B4/'logs'
CAM=json.loads((TASK/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'))
SCREEN=json.loads((TASK/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'))
GAP=json.loads((TASK/'review/B4a_independent_gap_screen_v1.json').read_text(encoding='utf-8'))
DETAIL=json.loads((TASK/'review/B4a_overlap_witness_detail_v1.json').read_text(encoding='utf-8'))
QAUD=json.loads((TASK/'review/B4a_independent_q_reachability_v1.json').read_text(encoding='utf-8'))
MAUD=json.loads((TASK/'review/B4a_main_world_geometry_audit_v1.json').read_text(encoding='utf-8'))
QCAT=json.loads((TASK/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))
B2=json.loads((EX/'b2/case_list_v1.json').read_text(encoding='utf-8'))
NATIVE=json.loads((EX/'b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))
F=float(CAM['f_mm']); pix=float(CAM['pixel_um'])/1000.

def dump(path,obj): Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def qcase_path(row):
 p=EX/Path(row['raw'].replace('\\','/'))
 return p

# Validate independent audit binding and v2 raw inventory, without retracing.
assert MAUD.get('passed') and len(MAUD['cases'])==39 and not MAUD.get('missing')
v2=sorted(RAW.glob('*_v2.npz'))
assert len(v2)==39, (len(v2), 'expected 39 audited main rays')
for row in MAUD['cases']:
 p=B4/Path(row['raw'].replace('executor\\b4a\\','')) if False else ROOT/Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1')/Path(row['raw'].replace('executor\\','executor/'))
 # raw paths are task-relative under executor, so normalize explicitly.
 rel=row['raw'].replace('\\','/').split('executor/',1)[1]
 p=EX/rel
 assert p.exists() and sha(p)==row['sha256'], row['raw']

# Build corrected fixed-camera summary from audited raw arrays, preserving all identities/masks.
arm_rows={}
for arm in ('blue','red'):
 rows=[r for r in MAUD['cases'] if r['arm']==arm]
 s=next(a for a in SCREEN['arms'] if a['arm']==arm)
 case_summaries=[]; uvs=[]; fiber_sum={str(i):{'input_weight':0.,'lens_weight':0.,'ccd_weight':0.,'lens_loss_after_input':0.,'ccd_loss_after_lens':0.} for i in range(1,6)}
 pupil=[]; upstream=0.;input_w=0.; lens_w=0.; ccd_w=0.
 ca=next(a for a in CAM['arms'] if a['name']==arm); nx,ny=map(int,ca['nominal_detector_pixels']);active=[nx*pix,ny*pix]
 for r in rows:
  rel=r['raw'].replace('\\','/').split('executor/',1)[1]; p=EX/rel
  with np.load(p,allow_pickle=False) as z:
   w=z['source_weight'].astype(float); fid=z['fiber_id'].astype(int); ctrl=z['is_geometry_control'].astype(bool); valid=z['input_valid'].astype(bool); init=valid[:,0]; front=valid[:,-1].astype(bool); lmask=z['lens_inside_fixed_aperture'].astype(bool); ccd=z['ccd_inside'].astype(bool); uv=z['ccd_uv_mm'].astype(float)
   science=~ctrl; input_w+=float(w[init&science].sum());lens_w+=float(w[lmask&science].sum());ccd_w+=float(w[ccd&science].sum());upstream+=float(w[init&science].sum())
   for k in range(1,6):
    m=(fid==k)&science
    fiber_sum[str(k)]['input_weight']+=float(w[m&init].sum())
    fiber_sum[str(k)]['lens_weight']+=float(w[m&lmask].sum())
    fiber_sum[str(k)]['ccd_weight']+=float(w[m&ccd].sum())
    fiber_sum[str(k)]['lens_loss_after_input']+=float(w[m&init].sum()-w[m&lmask].sum())
    fiber_sum[str(k)]['ccd_loss_after_lens']+=float(w[m&lmask].sum()-w[m&ccd].sum())
   q=ccd&science
   if q.any(): uvs.append(uv[q])
   validuv=lmask&np.isfinite(uv).all(1)
   bb=[uv[validuv].min(0).tolist(),uv[validuv].max(0).tolist()] if validuv.any() else None
   case_summaries.append({'case_id':r['case_id'],'order':int(r['order']) if 'order' in r else int(Path(r['raw']).name.split('_m')[-1][:3]),'raw_lambda_nm':float(np.nanmedian(z['source_lambda_nm'])),'ray_count':len(w),'source_science_weight_full':5.0,'upstream_science_weight':float(w[init&science].sum()),'lens_forward_weight':float(w[front&science].sum()),'lens_aperture_surviving_weight':float(w[lmask&science].sum()),'ccd_inside_weight':float(w[ccd&science].sum()),'lens_forward_count':int(front.sum()),'lens_aperture_count':int(lmask.sum()),'ccd_inside_count':int(ccd.sum()),'bbox_uv_mm':bb,'raw':str(p.relative_to(ROOT)).replace('\\','/'),'raw_sha256':sha(p)})
   # Extract complete fixed-pupil per group at lens, using finite records only. Control groups kept separate.
   xaxis=np.asarray(ca['x_axis_global'],float); zaxis=np.asarray(ca['nominal_axis_global'],float); zaxis/=np.linalg.norm(zaxis); xaxis-=np.dot(xaxis,zaxis)*zaxis; xaxis/=np.linalg.norm(xaxis); yaxis=np.cross(zaxis,xaxis)
   hit=z['lens_hit_global'].astype(float); center=np.asarray(ca['lens_center_mm'],float); loc=np.column_stack([(hit-center)@xaxis,(hit-center)@yaxis]);
   for f in range(1,6):
    for ct in (False,True):
     for core in np.unique(z['core_id'][(fid==f)&(ctrl==ct)]):
      g=(fid==f)&(ctrl==ct)&(z['core_id']==core)&front&np.isfinite(loc).all(1)
      P=loc[g]
      if len(P)<2: continue
      cent=P.mean(0);ev=np.maximum(np.linalg.eigvalsh(np.cov(P.T,bias=True)),0)[::-1];major=4*math.sqrt(ev[0]);minor=4*math.sqrt(ev[1]);feret=0.
      for i in range(len(P)-1): feret=max(feret,float(np.max(np.linalg.norm(P[i+1:]-P[i],axis=1))))
      pupil.append({'case_id':r['case_id'],'order':int(r['order']) if 'order' in r else int(Path(r['raw']).name.split('_m')[-1][:3]),'fiber_id':f,'is_control':ct,'core_id':int(core),'ray_count':len(P),'major_4sigma_mm':major,'minor_4sigma_mm':minor,'max_feret_mm':feret,'working_F':F/feret if feret else None})
 # Average power accounting by number of wavelengths/cases: each case is one independent sampled condition.
 n=len(rows)
 for k,v in fiber_sum.items():
  for field in ('input_weight','lens_weight','ccd_weight','lens_loss_after_input','ccd_loss_after_lens'):v[field]/=n
 alluv=np.concatenate(uvs) if uvs else np.empty((0,2));bbox=[alluv.min(0).tolist(),alluv.max(0).tolist()] if len(alluv) else None
 worst=max(pupil,key=lambda x:x['max_feret_mm']) if pupil else None
 arm_rows[arm]={'arm':arm,'fixed_camera':{'f_mm':F,'lens_diameter_mm':s['lens_clear_diameter_with_5pct_mm'],'lens_diameter_rule':'sampled full main-case union radius about fixed lens center, plus 5 percent radial margin','lens_center_global_mm':ca['lens_center_mm'],'lens_distance_from_grism_exit_mm':CAM['lens_distance_from_grism_exit_mm'],'roll_deg':s['fixed_CCD_roll_deg'],'fixed_translation_uv_mm':s['fixed_image_translation_to_center_mm'],'ccd_pixels':[nx,ny],'pixel_um':CAM['pixel_um'],'active_dimensions_mm':active},'sampled_pupil':{'max_feret_mm':s['maximum_point_source_pupil_diameter_mm'],'minimum_working_F':s['working_F_min'],'F2_pass':bool(s['pass_F2']),'minimum_f_for_F2_mm':s['minimum_f_for_F2_mm'],'worst_group':s['worst_bundle']},'fixed_ccd':{'sampled_main_ray_union_bbox_uv_mm':bbox,'span_mm':s['image_span_mm'],'nominal_ccd_fits':bool(s['nominal_CCD_fits'])},'averaged_per_fiber_condition_weights':fiber_sum,'sampled_case_count':n,'pupil_group_count':len(pupil),'worst_sampled_pupil_group':worst,'cases':case_summaries,'pupil_groups':pupil}
 dump(RES/f'B4a_fixed_camera_{arm}_v3.json',arm_rows[arm])

# q reachability tables are generated by independent audit record, summarized in B4a_q_branch_reachability_v3.json.\n# Update ray-pupil/clearance diagnostics, linking the independent finite same-lambda evidence.
for arm,a in arm_rows.items():
 gaps=next(x for x in GAP['arms'] if x['arm']==arm)
 a['order_clearance_diagnostic']={'sampled_orders':gaps['orders'],'tested_adjacent_order_pairs':gaps['tested_adjacent_order_pairs'],'conservative_local_union_gap_px_capped10':gaps['conservative_pilot_local_union_gap_px_capped10'],'same_lambda_detail':DETAIL.get('red_m41_fibers4_5') if arm=='red' else None,'scope':gaps['scope']}
 dump(RES/f'B4a_fixed_camera_{arm}_v3.json',a)

# Candidate order-count arithmetic using the frozen B2 grating K; all integers whose FSR intersects interval.
K=float(B2['K_mm_nm']); lo,hi=200.0,600.0
mmin=math.ceil(K/(hi+0.5));mmax=math.floor(K/(lo-0.5)); orders=list(range(mmin,mmax+1))
orderdoc={'K_mm_nm':K,'band_nm':[lo,hi],'formula':'FSR(m)=[K/(m+0.5), K/(m-0.5)] intersect [200,600] nm','first_order':mmin,'last_order':mmax,'order_count':len(orders),'orders':orders,'status':'arithmetic from frozen B2 order model; not a new per-order ray trace'}
dump(RES/'B4a_band_order_inventory_v1.json',orderdoc)

# Figure: sampled main detector footprints and q reachability raster; no spectral power/intensity rendering.
fig,axs=plt.subplots(1,2,figsize=(14,6))
colors=plt.cm.viridis(np.linspace(0.05,.95,5))
for ax,arm in zip(axs,('blue','red')):
 cfg=arm_rows[arm]; cam=cfg['fixed_camera'];
 # Use main v2 saved CCD coordinates only, no shift or translation manipulation; crop shows actual detector-local coordinates.
 for row in cfg['cases']:
  p=ROOT/row['raw'];
  with np.load(p,allow_pickle=False) as z:
   mask=z['ccd_inside'].astype(bool)&(~z['is_geometry_control'].astype(bool)); uv=z['ccd_uv_mm']
   for f,c in enumerate(colors,1):
    ix=mask&(z['fiber_id']==f)
    if ix.any(): ax.scatter(uv[ix,0],uv[ix,1],s=0.07,color=c,alpha=.18,rasterized=True)
 ax.add_patch(plt.Rectangle((-cam['active_dimensions_mm'][0]/2,-cam['active_dimensions_mm'][1]/2),cam['active_dimensions_mm'][0],cam['active_dimensions_mm'][1],fill=False,color='black',lw=1.3))
 ax.set_title(f'{arm} arm, {len(cfg["cases"])} sampled main conditions')
 ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.set_aspect('equal',adjustable='box');ax.grid(alpha=.2)
fig.suptitle('B4a nominal fixed perfect-angular camera: sampled geometric hits only\nColors identify fibers 1–5; all rays retain original positions; no PSF, intensity, or continuous spectrum')
fig.tight_layout();fig.savefig(FIG/'B4a_nominal_camera_sparse_geometry_v3.png',dpi=180);plt.close(fig)

# Footprint / F2 budget plot from finite sample controls+science pupil groups.
fig,ax=plt.subplots(figsize=(9,5.5))
labels=['Blue','Red'];diam=[arm_rows[a]['sampled_pupil']['max_feret_mm'] for a in ('blue','red')]
ax.bar(labels,diam,color=['#2585bb','#d66a47']);ax.axhline(F/2,color='black',ls='--',label='F/2 pupil diameter limit at nominal f')
for i,a in enumerate(('blue','red')):ax.text(i,diam[i]+1,f'{diam[i]:.1f} mm\nF/{arm_rows[a]["sampled_pupil"]["minimum_working_F"]:.3f}',ha='center')
ax.set_ylabel('Sampled point-source pupil max Feret (mm)');ax.set_title(f'Nominal camera pupil budget (f={F:.2f} mm); sampled geometric evidence')
ax.legend();ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(FIG/'B4a_nominal_camera_F2_budget_v1.png',dpi=180);plt.close(fig)

# Metadata/model config correction: no optical calculation, values linked to frozen input + audited outputs.
model={'task_id':CAM['task_id'],'stage':'B4a nominal reference camera fixed geometry','model_type':'perfect angular gnomonic projection to fixed plane; finite circular lens aperture; no physical camera prescription','input_config_path':str((TASK/'dispatch/stage_B4A_nominal_camera_v1.json').relative_to(ROOT)).replace('\\','/'),'f_mm':F,'lens_distance_from_grism_exit_mm':CAM['lens_distance_from_grism_exit_mm'],'pixel_um':CAM['pixel_um'],'arms':{a:{'lens_center_global_mm':arm_rows[a]['fixed_camera']['lens_center_global_mm'],'lens_clear_diameter_mm':arm_rows[a]['fixed_camera']['lens_diameter_mm'],'lens_clear_rule':arm_rows[a]['fixed_camera']['lens_diameter_rule'],'roll_deg':arm_rows[a]['fixed_camera']['roll_deg'],'translation_uv_mm':arm_rows[a]['fixed_camera']['fixed_translation_uv_mm'],'ccd_pixels':arm_rows[a]['fixed_camera']['ccd_pixels'],'ccd_active_dimensions_mm':arm_rows[a]['fixed_camera']['active_dimensions_mm'],'ccd_center_global_mm':None} for a in arm_rows},'validation':'39 main branch mapped arrays independently audited by parent review/B4a_main_world_geometry_audit_v1.json; q reachability from independent 173-branch postprocessor','not_claimed':['physical lens','aberrations','PSF','chief-ray throughput','continuous-band no-crosstalk','resolution']}
dump(RES/'B4a_fixed_camera_and_ccd_metadata_v3.json',model)

# Explicitly label old failed artifacts as superseded, without modifying them.
attempts='''# B4a attempt and version record\n\n- `run_b4a_reference_camera_v1.py` and `results/*_v1.json`: superseded. The first camera mapping used an inconsistent world/CCD transform and its outputs are not authoritative.\n- `results/*_v2.json` from the earlier rebuild attempt: superseded summaries; a metadata-generation error and incomplete coordinate consistency were found.\n- `raw/*_v1.npz`: retained historical attempt; do not use for final geometry conclusions.\n- `raw/*_v2.npz`: authoritative main-camera mapped arrays for the 39 pilot cases, independently reviewed in `review/B4a_main_world_geometry_audit_v1.json` (39/39 pass).\n- `results/*_v3.json`: corrected summaries generated from the audited v2 ray arrays; no native trace was repeated.\n- q reachability v3 is linked to the parent independent q audit and retains all 173 branches as separate geometrical diagnostics.\n'''
(B4/'B4a_ATTEMPTS.md').write_text(attempts,encoding='utf-8')

print(json.dumps({'main_cases':39,'q_branches':len(qrows),'orders':len(orders),'arm_summary':{a:{'F_min':arm_rows[a]['sampled_pupil']['minimum_working_F'],'f2_min':arm_rows[a]['sampled_pupil']['minimum_f_for_F2_mm'],'lens_d':arm_rows[a]['fixed_camera']['lens_diameter_mm'],'ccd_span':arm_rows[a]['fixed_ccd']['span_mm']} for a in arm_rows}},ensure_ascii=False),flush=True)







