from pathlib import Path
import sys,json,hashlib,numpy as np
OUT=Path(__file__).resolve().parent;TASK=OUT.parent;ROOT=OUT.parents[3];E=TASK/'executor'
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
P,Dp,mat,mapping,intervals=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,Dp)
b=json.loads((TASK/'dispatch/candidate_entrance75_v1.json').read_text(encoding='utf8'));old=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch/baseline_M1_fixed_v1.json').read_text())
assert b['unchanged_downstream']=={k:old[k] for k in ['spectral_system','camera','detector']}
def unit(x):a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
D=old['detector'];C=old['camera'];dc=np.array(D['center_design_mm']);du=unit(D['main_axis_design']);dv=unit(D['cross_axis_design']);dn=unit(D['normal_design']);half=np.array(D['pixels'])*D['pixel_um']/2000;Q=np.column_stack((C['ex'],C['ey'],C['axis']));N=np.array(F['N']);T=np.array(F['T']);G=np.cross(N,T);spacing=1/P['line_density_per_mm']
scenePath=E/'raw/entrance_scene_core32_mirror48_v1.npz'
with np.load(scenePath) as s:
 fid=s['fiber_id'];basew=s['weight_after_checked_front_obstructions'];sp=s['source_position_design_mm'];sd=s['source_direction_design'];hp=s['mirror_hit_design_mm'];hd=s['mirror_output_direction_design'];ci=s['core_id'];mi=s['mirror_id'];iw=s['input_weight_full_source'];mw=s['weight_after_oap']
assert np.array_equal(fid,np.repeat(np.arange(1,6),1536));assert np.array_equal(ci,np.tile(np.repeat(np.arange(32),48),5));assert np.array_equal(mi,np.tile(np.arange(48),160));assert len(basew)==7680
rows=[];stages=np.zeros((5,6));mins=np.full(5,np.inf);maxs=np.full(5,-np.inf);allbbox=[];badconic_positive=0
for m in range(44,132):
 path=E/'raw'/f'downstream_order_m{m:03d}_3wl_v1.npz'
 with np.load(path) as z:
  wl=z['wavelength_nm'];pos=z['position_design_mm'];di=z['direction_design'];wt=z['weight_by_surface'];assert wt.shape==(3,7680,6);assert pos.shape==di.shape==(3,7680,6,3)
  ib=next(x for x in intervals if x['m']==m);expected=np.array([ib['lo'],.5*(ib['lo']+ib['hi']),np.nextafter(ib['hi'],ib['lo'])]);assert np.array_equal(wl,expected);assert np.array_equal(z['fiber_id'],fid);assert np.array_equal(z['core_id'],ci);assert np.array_equal(z['mirror_id'],mi)
  for key,a in [('source_position_design_mm',sp),('source_direction_design',sd),('mirror_hit_design_mm',hp),('mirror_output_direction_design',hd),('input_weight_full_source',iw),('weight_after_oap',mw),('weight_after_checked_front_obstructions',basew)]:assert np.array_equal(z[key],a)
  assert np.max(np.abs(pos[:,:,0]-hp))<1e-12 and np.max(np.abs(di[:,:,0]-hd))<1e-12;assert np.max(abs(wt[:,:,0]-basew))<1e-15;assert np.min(wt)>=0 and np.max(np.diff(wt,axis=2))<1e-14
  live=wt>0;assert np.isfinite(pos[live]).all() and np.isfinite(di[live]).all();assert np.max(abs(np.linalg.norm(di[live],axis=-1)-1))<1e-11
  good=wt[:,:,1]>0;rr=abs((di[:,:,1]-di[:,:,0])@T-m*wl[:,None]*1e-6/spacing);gr=float(rr[good].max(initial=0));gv=float(abs((di[:,:,1]-di[:,:,0])@G)[good].max(initial=0));assert max(gr,gv)<1e-11 and np.all((di[:,:,1]@N)[good]>0)
  sn=[]
  n=np.array([cm.upstream.sellmeier_nm(x,mat) for x in wl])
  for k,face in enumerate(old['spectral_system']['prism_pose'],2):
   nn=unit(face['normal_design']);a=di[:,:,k-1];o=di[:,:,k];ni=np.ones_like(n) if k==2 else n;no=n if k==2 else np.ones_like(n);ta=a-(a@nn)[:,:,None]*nn;to=o-(o@nn)[:,:,None]*nn;dif=ni[:,None,None]*ta-no[:,None,None]*to;gg=wt[:,:,k]>0;er=float(np.linalg.norm(dif[gg],axis=-1).max(initial=0));assert er<1e-11;sn.append(er);assert abs((pos[:,:,k]-face['center_design_mm'])@nn)[gg].max(initial=0)<1e-8
  local=(pos[:,:,4]-C['vertex_design_mm'])@Q;gg=wt[:,:,4]>0;sagerr=float(abs(local[:,:,2]-(local[:,:,0]**2+local[:,:,1]**2)/(2*C['radius_mm']))[gg].max(initial=0));nl=unit(np.stack((-local[:,:,0]/C['radius_mm'],-local[:,:,1]/C['radius_mm'],np.ones_like(local[:,:,0])),axis=-1));nn=nl@Q.T;pred=di[:,:,3]-2*np.sum(di[:,:,3]*nn,axis=-1)[:,:,None]*nn;refl=float(np.linalg.norm(pred-di[:,:,4],axis=-1)[gg].max(initial=0));assert sagerr<2e-8 and refl<1e-11
  uv=np.stack(((pos[:,:,-1]-dc)@du,(pos[:,:,-1]-dc)@dv),axis=-1);last=wt[:,:,-1]>0;assert np.all(abs(uv[last])<=half+1e-9);assert abs((pos[:,:,-1]-dc)@dn)[last].max(initial=0)<1e-8
  sums=np.array([[wt[:,fid==fi,k].sum(1) for k in range(6)] for fi in range(1,6)])
  for fi in range(5):
   stages[fi]+=np.trapz(sums[fi],wl,axis=-1);mins[fi]=min(mins[fi],sums[fi,-1].min());maxs[fi]=max(maxs[fi],sums[fi,-1].max())
  allbbox.append(uv[last]);rows.append({'order':m,'sha256':sha(path),'native_histories':3*7680,'grating_tangent_residual':gr,'grating_groove_residual':gv,'Snell_residuals':sn,'camera_sag_residual_mm':sagerr,'camera_reflection_residual':refl,'CCD_fraction_nodes_per_fiber':sums[:,-1,:].tolist(),'post_mask_entrance_per_fiber':[float(basew[fid==fi].sum()) for fi in range(1,6)],'early_CCD_masks':int(z['early_CCD_intersection'].sum()),'return_prism_masks':int(z['return_prism_intersection'].sum()),'entrance_OAP_return_masks':int(z['entrance_OAP_return_intersection'].sum())})
frac=stages[:,-1]/400;entry=np.array([basew[fid==fi].sum() for fi in range(1,6)]);mirror=np.array([mw[fid==fi].sum() for fi in range(1,6)]);bbox=np.concatenate(allbbox)
res={'status':'PASS_COARSE_NATIVE_IDENTITY_AND_VECTOR_PHYSICS_CHECKS','task_id':b['task_id'],'native_histories_audited':88*3*7680,'downstream_geometry_unchanged':True,'source_scene_sha256':sha(scenePath),'coarse_band_integrated_CCD_fraction_full_fiber':frac.tolist(),'coarse_CCD_conditional_to_coarse_front':(frac/entry).tolist(),'coarse_entrance_valid_fractions':entry.tolist(),'coarse_mirror_fractions':mirror.tolist(),'coarse_CCD_min_node_per_fiber':mins.tolist(),'coarse_CCD_max_node_per_fiber':maxs.tolist(),'band_integrated_stages_full_source_nm':stages.tolist(),'coarse_CCD_sampled_uv_bounds_mm':{'lo':bbox.min(0).tolist(),'hi':bbox.max(0).tolist()},'rows':rows,'limitations':['Only three wavelength anchors per order and 32 core x 48 mirror grid.','Sparse mirror grid misses front-edge interception observed in full-NA data. All-band power fractions above are coarse diagnostics, not converged efficiency.','No PSF or reliable spectral-resolution/extraction qualification.']}
(OUT/'coarse_downstream_independent_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in res.items() if k not in ['rows','band_integrated_stages_full_source_nm']},indent=2))
