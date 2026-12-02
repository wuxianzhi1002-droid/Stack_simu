import sys,csv,json,hashlib,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(HERE));import build_entrance_native_v1 as N
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ctx=N.make_context()
# Summarize selected-condition convergence.
source=list(csv.DictReader((HERE/'results_refinement_per_surface_v1.csv').open(encoding='utf-8-sig')))
levels=['32x48','32x1024','32x4096','96x96'];conditions=sorted(set(x['condition_id'] for x in source),key=lambda x:next(i for i,a in enumerate(json.loads((HERE/'results_refinement_v2.json').read_text(encoding='utf-8'))['conditions']) if a['id']==x))
refined=[];spans=[]
for cond in conditions:
 for fi in range(1,6):
  by={}
  for lev in levels:
   row=lambda surf:next(x for x in source if x['condition_id']==cond and x['level']==lev and int(x['fiber_id'])==fi and x['surface']==surf)
   ccd=row('fixed_CCD');front=row('entrance_OAP');camera=row('camera_OAP')
   by[lev]={'front':float(front['full_NA_source_fraction']),'mirror':float(front['mirror_fraction']),'ccd':float(ccd['full_NA_source_fraction']),'ccd_conditional_to_mirror':float(ccd['conditional_to_mirror']),'ccd_conditional_to_valid_front':float(ccd['conditional_to_valid_front']),'camera_oap':float(camera['full_NA_source_fraction'])}
   for surf in ['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']:
    z=row(surf);spans.append({'condition_id':cond,'level':lev,'fiber_id':fi,'surface':surf,'xyz_span_mm':z['sampled_xyz_span_mm']})
  refined.append({'condition_id':cond,'fiber_id':fi,'mirror_fraction_32x48':by['32x48']['mirror'],'valid_front_fraction_32x48':by['32x48']['front'],'valid_front_fraction_32x1024':by['32x1024']['front'],'valid_front_fraction_32x4096':by['32x4096']['front'],'valid_front_fraction_96x96':by['96x96']['front'],'delta_front_1024_to_4096':by['32x4096']['front']-by['32x1024']['front'],'fullsource_CCD_32x48':by['32x48']['ccd'],'fullsource_CCD_32x1024':by['32x1024']['ccd'],'fullsource_CCD_32x4096':by['32x4096']['ccd'],'fullsource_CCD_96x96':by['96x96']['ccd'],'conditional_CCD_validfront_32x4096':by['32x4096']['ccd_conditional_to_valid_front'],'conditional_CCD_validfront_96x96':by['96x96']['ccd_conditional_to_valid_front']})
with (HERE/'results_refinement_comparison_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(refined[0]));w.writeheader();w.writerows(refined)
with (HERE/'results_refinement_footprint_spans_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(spans[0]));w.writeheader();w.writerows(spans)
# Quantify entrance 1024/4096 refinement vs independent 8192 full-NA path acceptance.
na=json.loads((HERE/'results_fullNA_acceptance_v2.json').read_text(encoding='utf-8'));nafine=na['levels']['8192'];scene=json.loads((HERE/'results_refinement_v2.json').read_text(encoding='utf-8'))
frontcompare=[]
for fi in range(1,6):
 q=next(x for x in scene['levels']['32x1024']['scene']['per_fiber_entrance'] if x['fiber']==fi)
 q4=next(x for x in scene['levels']['32x4096']['scene']['per_fiber_entrance'] if x['fiber']==fi)
 frontcompare.append({'fiber_id':fi,'fullNA8192_after_obstructions':nafine[fi-1]['fraction_after_prism_and_source_obstructions'],'core32_mirror1024':q['usable_weight'],'core32_mirror4096':q4['usable_weight'],'1024_minus_4096':q['usable_weight']-q4['usable_weight'],'4096_minus_fullNA8192':q4['usable_weight']-nafine[fi-1]['fraction_after_prism_and_source_obstructions'],'1024_face1_source_to_OAP':q['losses']['source_prism'],'1024_face1_OAP_to_grating':q['losses']['mirror_axis_prism'],'4096_face1_source_to_OAP':q4['losses']['source_prism'],'4096_face1_OAP_to_grating':q4['losses']['mirror_axis_prism']})
# Simpson integration of the three native FSR anchors from the coarse full-band run.
rows=list(csv.DictReader((HERE/'results_per_surface_power_v1.csv').open(encoding='utf-8-sig')))
surfaces=['entrance_OAP_after_prefilter','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD'];bands=[]
for b in ctx['intervals']:
 lo=float(b['lo']);hi=float(b['hi']);bands.append((int(b['m']),hi-lo))
integrated=[]
for fi in range(1,6):
 vals={'fiber_id':fi}
 for surf in surfaces:
  integ=0.
  for m,width in bands:
   rr=[next(x for x in rows if int(x['order'])==m and int(x['lambda_index'])==li and int(x['fiber_id'])==fi and x['surface']==surf) for li in range(3)]
   ws=[float(x['surface_weight_full_source_fraction']) for x in rr]
   integ+=width*(ws[0]+2*ws[1]+ws[2])/4
  vals[surf+'_fraction_full_source_400nm']=integ/400.
  vals[surf+'_integrated_nm']=integ
 integrated.append(vals)
# Save compact loss accounting.
with (HERE/'results_band_integrated_power_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(integrated[0]));w.writeheader();w.writerows(integrated)
# Raw sparse fixed-CCD track points and binned power.
D=ctx['detector'];du=N.unit(D['main_axis_design']);dv=N.unit(D['cross_axis_design']);center=np.asarray(D['center_design_mm']);pitch=D['pixel_um']/1000.;nx,ny=map(int,D['pixels'])
blocks=[];pixel_power={}
for m in range(44,132):
 p=HERE/'raw'/f'downstream_order_m{m:03d}_3wl_v1.npz'
 with np.load(p) as z:
  for li,wl in enumerate(z['wavelength_nm']):
   w=z['weight_by_surface'][li,:,-1];pos=z['position_design_mm'][li,:,-1];live=w>0
   if not live.any():continue
   pp=pos[live];delta=pp-center;u=delta@du;v=delta@dv;ix=np.floor(u/pitch+nx/2).astype(np.int32);iy=np.floor(v/pitch+ny/2).astype(np.int32);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny);fib=z['fiber_id'][live]
   blocks.append({'order':np.full(int(live.sum()),m,dtype=np.int16),'lambda_index':np.full(int(live.sum()),li,dtype=np.int8),'lambda_nm':np.full(int(live.sum()),wl,dtype=np.float64),'fiber_id':fib.astype(np.int8),'ccd_uv_mm':np.column_stack([u,v]),'pixel_index':np.column_stack([ix,iy]).astype(np.int32),'weight_full_source':w[live].astype(np.float64),'inside_CCD':inside})
   for f in range(1,6):
    sel=(fib==f)&inside
    if not sel.any():continue
    keys=np.column_stack([ix[sel],iy[sel]])
    uniq,inv=np.unique(keys,axis=0,return_inverse=True);summ=np.bincount(inv,weights=w[live][sel]);counts=np.bincount(inv)
    for k,xy in enumerate(uniq):
     key=(m,li,float(wl),f,int(xy[0]),int(xy[1]));prev=pixel_power.get(key,[0.,0]);prev[0]+=summ[k];prev[1]+=counts[k];pixel_power[key]=prev
arr={k:np.concatenate([b[k] for b in blocks],axis=0) for k in blocks[0]}
np.savez_compressed(HERE/'raw'/'ccd_sparse_hits_v1.npz',**arr)
with (HERE/'results_ccd_sparse_pixel_power_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 fields=['order','lambda_index','lambda_nm','fiber_id','pixel_x','pixel_y','sum_weight_full_source','hit_count'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for key,val in sorted(pixel_power.items()):w.writerow(dict(zip(fields,[*key,val[0],int(val[1])])))
# Nonshifted sparse geometry figure with the five fibers distinct.
fig,ax=plt.subplots(figsize=(12,9),dpi=170);palette=['#d73027','#4575b4','#1a9850','#984ea3','#fdae61']
sel=np.arange(len(arr['fiber_id']))[::max(1,len(arr['fiber_id'])//250000)]
for fi,col in enumerate(palette,1):
 m=(arr['fiber_id'][sel]==fi)&arr['inside_CCD'][sel]
 ax.scatter(arr['ccd_uv_mm'][sel[m],0],arr['ccd_uv_mm'][sel[m],1],s=.08,c=col,alpha=.35,label=f'Fiber {fi}',rasterized=True)
ax.set_aspect('equal');ax.set_xlabel('CCD local u (mm)');ax.set_ylabel('CCD local v (mm)');ax.set_title('Optiland sparse native CCD hits: 3 wavelength anchors/order, 5 fibers; fixed geometry, no spectral extraction');ax.grid(alpha=.2);ax.legend(markerscale=15);fig.tight_layout();fig.savefig(HERE/'figures'/'ccd_sparse_88order_5fiber_v1.png');plt.close(fig)
summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','native_coarse_histories':2027520,'coarse_full_band_trapezoid_nm':integrated,'coarse_integral_limit':'32 core x 48 projected mirror nodes missed front prism edge clipping. Values are diagnostic, not converged system efficiency.','entrance_comparison_1024_4096_vs_fullNA':frontcompare,'refinement_conditions':json.loads((HERE/'results_refinement_v2.json').read_text(encoding='utf-8'))['conditions'],'refinement_levels':{k:{'rays':v['scene']['ray_count'],'per_fiber_front':v['scene']['per_fiber_entrance']} for k,v in scene['levels'].items()},'refinement_comparison_rows':len(refined),'sparse_CCD_positive_ray_hits':int(len(arr['fiber_id'])),'sparse_CCD_binned_pixel_records':len(pixel_power),'pixel_range':{'nx':nx,'ny':ny,'pitch_mm':pitch},'post_processing_scope':'Sparse ray geometry only; no dense CCD integration, flat, extraction, or resolution claim.'}
N.dump(HERE/'results_analysis_summary_v1.json',summary)
print(json.dumps({'integrated_CCD_full_NA_coarse':[x['fixed_CCD_fraction_full_source_400nm'] for x in integrated],'front_delta_max_1024_4096':max(abs(x['1024_minus_4096']) for x in frontcompare),'front_delta_max_4096_fullNA':max(abs(x['4096_minus_fullNA8192']) for x in frontcompare),'sparse_hits':len(arr['fiber_id']),'pixel_records':len(pixel_power)},indent=2))
