"""Independent raw-data audit of five-fiber geometry; no optical re-tracing here."""
from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='4'
import json,hashlib,csv,math
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent;ROOT=P.parents[3];N=2048;pitch=.0135;checks={};metadata=[]
def jr(f):return json.loads(f.read_text(encoding='utf-8'))
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for c in iter(lambda:x.read(1048576),b''):h.update(c)
 return h.hexdigest()
def pack(f):
 with np.load(f) as z:return {k:z[k] for k in z.files}
def nodes(nr,na,R):
 a=2*np.pi*np.arange(na)/na;r=R*np.sqrt((np.arange(nr)+.5)/nr);return np.stack([np.repeat(r,na)*np.tile(np.cos(a),nr),np.repeat(r,na)*np.tile(np.sin(a),nr)],axis=1)
manifest=jr(D/'run_manifest.json');manifestsha=sha(D/'run_manifest.json');files=manifest['files'];hashfail=[]
for x in files:
 f=ROOT/x['path'];ok=f.is_file() and f.stat().st_size==x['size_bytes'] and sha(f)==x['sha256'];checks['hash:'+x['path']]=ok
 if not ok:hashfail.append(x['path'])
checks['227_manifest_files']=len(files)==227==manifest['file_count'];checks['old_geometry_frozen']=sha(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json')=='7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b';checks['old_source_frozen']=sha(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py')=='702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb'
core=nodes(4,24,.1);pupil=nodes(4,24,12.5);centralcount=0;fivecount=0;keys=[];corewrong=0;ctpix={};maxdirs=0.;allmaps=np.zeros(5*N*N,dtype=np.float64);ids=np.arange(9*5*96*96);block=5*96*96;expectLam=ids//block;expectFi=(ids//96)%480//96+1;expectCi=(ids//96)%96;expectPi=ids%96
for m in range(44,132):
 c=pack(D/f'central_ray_hits/order_{m:03d}.npz');f=pack(D/f'five_fiber_preview/order_hits/order_{m:03d}.npz');nc=len(c['u_mm']);nf=len(f['u_mm']);centralcount+=nc;fivecount+=nf;checks[f'm{m}:shape']=nc==9*96*96 and nf==9*5*96*96
 checks[f'm{m}:central_alive_ccd']=c['inside'].all() and c['stage_alive'].all() and np.isfinite(c['u_mm']).all() and np.isfinite(c['v_mm']).all()
 checks[f'm{m}:five_alive_ccd']=f['inside'].all() and f['stage_alive'].all() and np.isfinite(f['u_mm']).all() and np.isfinite(f['v_mm']).all();checks[f'm{m}:index_ranges']=all(np.array_equal(f[k],v) for k,v in [('lambda_index',expectLam),('fiber_id',expectFi),('core_index',expectCi),('pupil_index',expectPi)])
 checks[f'm{m}:full_core_centers']=np.max(abs(f['fiber_core_duv_mm']-(core[None,:,:]+np.stack([np.array([-.8,-.4,0,.4,.8]),np.zeros(5)],axis=1)[:,None,:])))<5e-8 and np.max(abs(f['pupil_xy_mm']-pupil))<5e-7
 checks[f'm{m}:weights']=np.max(abs(f['input_ray_weight']-1/(5*96*96)))<1e-11 and np.max(abs(f['intensity']-f['input_ray_weight']))<1e-12 and np.max(abs(c['intensity']-1/(96*96)))<1e-10
 # Same central source actually traces to the same detector coordinates in the five-fiber frame.
 ci=f['fiber_id']==3;checks[f'm{m}:central_equals_five_center']=np.array_equal(c['ix'],f['ix'][ci]) and np.array_equal(c['iy'],f['iy'][ci]) and np.max(abs(c['u_mm']-f['u_mm'][ci]))<1e-7 and np.max(abs(c['v_mm']-f['v_mm'][ci]))<1e-7
 # Original central core_xy metadata is known wrong; diagnose, do not silently use it.
 correct=np.tile(np.repeat(core,96,axis=0),(9,1));corewrong+=int(np.sum(np.linalg.norm(c['core_xy_mm']-correct,axis=1)>1e-7))
 pid=f['ix'].astype(np.int64)+N*f['iy'].astype(np.int64);checks[f'm{m}:pixel_bounds']=(pid>=0).all() and (pid<N*N).all();group=(f['fiber_id'].astype(np.int64)-1)*88+m-44;keys.append(np.unique(pid*440+group))
 l=f['wavelengths_nm'];dl=np.r_[(l[1]-l[0])/2,(l[2:]-l[:-2])/2,(l[-1]-l[-2])/2];ww=f['intensity'].astype(np.float64)*5*dl[f['lambda_index']];np.add.at(allmaps,(f['fiber_id'].astype(np.int64)-1)*N*N+pid,ww)
 maxdirs=max(maxdirs,float(np.max(abs(np.linalg.norm(f['source_lmn'],axis=1)-1))))
 if m in [45,46]:ctpix[m]=np.unique(c['ix'].reshape(9,-1)[3].astype(np.int64)+N*c['iy'].reshape(9,-1)[3].astype(np.int64))
checks['central_ray_count']=centralcount==7299072;checks['five_ray_count']=fivecount==36495360;checks['source_direction_unit_float32']=maxdirs<2e-7
ks=np.unique(np.concatenate(keys));pid=ks//440;cnt=np.bincount(pid,minlength=N*N);multi=int(np.sum(cnt>1));checks['multigroup_pixels']=multi==204897;checks['max_groups']=int(cnt.max())==4
# Recalculate all distinct pair multiplicities, including nonadjacent orders.
starts=np.r_[0,np.flatnonzero(pid[1:]!=pid[:-1])+1];ends=np.r_[starts[1:],len(pid)];pairs={};gid=ks%440
for i in np.flatnonzero(ends-starts>1):
 g=gid[starts[i]:ends[i]]
 for a in range(len(g)):
  for b in range(a+1,len(g)):
   key=(int(g[a]),int(g[b]));pairs[key]=pairs.get(key,0)+1
checks['all_pair_count']=len(pairs)==779
# Conservative one-pixel square dilation, independently accumulated in group/pixel keys.
p0=ks//440;g0=ks%440;x=p0%N;y=p0//N;expanded=[]
for dx in [-1,0,1]:
 for dy in [-1,0,1]:
  xx=x+dx;yy=y+dy;ok=(xx>=0)&(xx<N)&(yy>=0)&(yy<N);expanded.append((yy[ok]*N+xx[ok])*440+g0[ok])
k2=np.unique(np.concatenate(expanded));c2=np.bincount(k2//440,minlength=N*N);guard=int(np.sum(c2>1));checks['guard_multigroup_pixels']=guard==333841
maps=pack(D/'five_fiber_preview/discrete_weighted_maps.npz');calc=allmaps.reshape(5,N*N);checks['weighted_maps']=np.max(abs(calc-maps['fiber_maps']))<2e-6;checks['summed_map']=np.max(abs(calc.sum(axis=0).reshape(N,N)-maps['sum_map']))<2e-6;checks['each_fiber_integral400_relative']=np.max(abs(calc.sum(axis=1)-400))<5e-5
# Direct decisive monochromatic overlap, independent of convex hull construction.
critical=[];cs=[];det=jr(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json')['detector'];C=np.array(det['center_design_mm']);U=np.array(det['main_axis_design']);V=np.array(det['cross_axis_design']);normal=np.array(det['normal_design'])
for m in [45,46]:
 q=pack(D/f'direct_worst_order_{m}.npz');idx=q['ccd_ix'].astype(np.int64)+N*q['ccd_iy'].astype(np.int64);cs.append(np.unique(idx));raw=q['positions_design_mm'][:,-1];uv=np.column_stack([(raw-C)@U,(raw-C)@V]);err=float(np.max(abs(uv-np.column_stack([q['ccd_u_mm'],q['ccd_v_mm']]))));checks[f'direct{m}:true_CCD_projection']=err<3e-5;checks[f'direct{m}:true_plane']=np.max(abs((raw-C)@normal))<3e-5;checks[f'direct{m}:all_alive']=q['alive'].all() and q['ccd_inside'].all();checks[f'direct{m}:count']=len(idx)==262144
 correct=np.repeat(nodes(8,64,.1),512,axis=0);metadata.append({'file':f'direct_worst_order_{m}.npz','wrong_original_core_rows':int(np.sum(np.linalg.norm(q['core_xy_mm']-correct,axis=1)>1e-7))});critical.append({'order':m,'lambda_nm':float(q['wavelength_nm']),'rays':len(idx),'CCD_projection_max_mm':err})
common=np.intersect1d(*cs);checks['central_direct123_pixels']=len(common)==123;checks['central_coarse113_pixels']=len(np.intersect1d(ctpix[45],ctpix[46]))==113
# Recount the 17x17 candidate wavelength pairs directly from stored native integer pixels.
supports=[]
for m in [45,46]:
 q=pack(D/f'critical_order_{m}_17node_8x64.npz');nr=len(q['ix'])//17;supports.append([np.unique(q['ix'].reshape(17,nr)[j].astype(np.int64)+N*q['iy'].reshape(17,nr)[j].astype(np.int64)) for j in range(17)])
collisions=[(i,j,len(np.intersect1d(a,b))) for i,a in enumerate(supports[0]) for j,b in enumerate(supports[1]) if np.intersect1d(a,b).size];checks['seventeen_cross_pairs']=len(collisions)==17
# Exact signed SAT-gap stability is separate from zero distance between shared square pixels.
a=jr(D/'additional_local_refinement.json')['criterion_comparison'];gapdelta=abs(a['new_combined_10x96_gap_mm']-a['prev_combined_8x64_gap_mm'])/pitch;width=np.array([[.26429672581309194,.23673449961989057,.2633263516236597,.23668349664291988],[.2661493879263137,.23850135194938105,.2651712552069021,.23844191868391285]]);wdelta=float(np.max(abs(width[1]/width[0]-1)));checks['width_lastlevel_lt2pct']=wdelta<.02
checks={k:bool(v) for k,v in checks.items()};out={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','status':'PASS_NEGATIVE_GEOMETRIC_CONCLUSION_METADATA_CORRECTION_REQUIRED' if all(checks.values()) else 'FAIL_INDEPENDENT_DATA_CHECKS','failed':[k for k,v in checks.items() if not v],'checks':checks,'manifest_sha256':manifestsha,'hash_mismatches':hashfail,'central_rays':centralcount,'five_rays':fivecount,'central_coarse_shared_pixels':len(np.intersect1d(ctpix[45],ctpix[46])),'central_refined_shared_pixels':len(common),'critical_native_cases':critical,'critical17_cross_pairs':collisions,'five_multigroup_pixels':multi,'five_guard_multigroup_pixels':guard,'five_distinct_pair_count':len(pairs),'original_central_metadata_wrong_rows':corewrong,'original_direct_metadata':metadata,'signed_SAT_gap_change_pixels':gapdelta,'signed_SAT_gap_stable_0p1px':gapdelta<=.1,'last_width_max_relative_change':wdelta,'NA_accept_estimate':12.5/math.sqrt(300**2+12.5**2),'NA_fraction_uniform_radiance_estimate':(12.5/math.sqrt(300**2+12.5**2)/.22)**2,'scope':'All88 central/five raw arrays and manifest; independent CCD projection and shared-pixel support. Negative geometric finding supported, no continuous-band/noise/PSF/crosstalk qualification. Source-coordinate metadata and signed-gap convergence limits are explicitly separated.'}
f=P/'independent_geometry_audit_v1.json';assert not f.exists();f.write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['checks','critical17_cross_pairs']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
