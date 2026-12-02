from pathlib import Path
import json,sys,hashlib,numpy as np
ROOT=Path(__file__).resolve().parents[4];R=Path(__file__).resolve().parent;E=R.parent/'executor';sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
j=json.loads((E/'throughput_geometry_v2.json').read_text());raw=E/'throughput_native_grating_rays_v2.npz';assert hashlib.sha256(raw.read_bytes()).hexdigest()==j['native_grating_trial']['ray_data_sha256'];z=np.load(raw);P,Dp,mat,mapping,iv=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,Dp);si=F['si'];a=np.deg2rad(46);ai=np.array([-np.cos(a),0,np.sin(a)]);ci=np.cross(si,ai);t=np.deg2rad(-15);src=z['source_xy_mm'];u=src[:,0]*np.cos(t)-src[:,1]*np.sin(t);v=src[:,0]*np.sin(t)+src[:,1]*np.cos(t);expected=si+u[:,None]/z['f_col_mm'][:,None]*ai+v[:,None]/z['f_col_mm'][:,None]*ci;expected/=np.linalg.norm(expected,axis=1,keepdims=True);pre=z['pre_direction_lmn']@F['H'].T;preerr=float(np.linalg.norm(pre-expected,axis=1).max());post=z['post_direction_lmn']@F['H'].T;xx=pre[:,0]+z['order']*z['wavelength_nm']*1e-6/(1/54.49);yy=pre[:,1];pred=np.column_stack([xx,yy,np.sqrt(1-xx*xx-yy*yy)]);err=float(np.linalg.norm(pred-post,axis=1).max());cases=[]
for f in [300,1800,2400]:
 for m in [44,65,131]:
  q=(z['f_col_mm']==f)&(z['order']==m);assert q.sum()==5120;expectedfraction=(12.5/np.hypot(f,12.5)/.22)**2;total=float(z['input_weight'][q].sum());assert abs(expectedfraction-total)<1e-12;centers=[]
  for fi in range(5):
   vals=src[q&(z['source_id']==fi)];center=vals.mean(0);centers.append(center.tolist())
  assert np.max(abs(np.array(centers)[:,0]-np.arange(-2,3)*.8))<1e-12;cases.append(dict(f_col_mm=f,order=m,rows=int(q.sum()),absolute_weight_sum_all_five_inputs_normalized_to1=total))
assert abs(j['etendue']['five_fiber_source_etendue_mm2_sr']-5*np.pi*.1**2*np.pi*.22**2)<1e-15
for row in j['angular_acceptance_and_size']:
 assert abs(row['NA_exact_sin']-.22*np.sqrt(row.get('angular_fraction_uniform_radiance_eta',row.get('angular_fraction_uniform_radiance_solid_angle'))))<1e-12
assert preerr<1e-12 and err<1e-12
out=dict(task_id=j['task_id'],status='PASS_V2_IDEAL_GRATING_ONLY_DOES_NOT_PROVE_HIGH_THROUGHPUT_INSTRUMENT',script_sha256=hashlib.sha256((E/'calculate_throughput_geometry_v2.py').read_bytes()).hexdigest(),summary_sha256=hashlib.sha256((E/'throughput_geometry_v2.json').read_bytes()).hexdigest(),raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),native_rays_in_this_v2_run=len(src),input_source_direction_max_error=preerr,native_grating_direction_max_error=err,physical_pitch_mm=.8,cases=cases,first_v1_audit='initial v1 used unprojected solid angle and .4mm pitch; v1 later overwritten in executor before v2, so saved v1 is not a complete immutable record of first attempt. Earlier tool logs identify the corrections. V2 current exact hashes audited.',new_native_rays_in_this_audit=0)
(R/'executor_v2_independent_audit_v2.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in out.items() if k!='cases'},indent=2))
