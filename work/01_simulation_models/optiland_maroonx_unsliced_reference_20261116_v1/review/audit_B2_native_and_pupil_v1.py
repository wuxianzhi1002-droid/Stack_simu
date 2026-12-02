from pathlib import Path
import argparse, json, math, hashlib, importlib.util
import numpy as np
from scipy.spatial.transform import Rotation
T=Path(__file__).resolve().parents[1]
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def reflect(d,n):return d-2*np.sum(d*n,axis=1)[:,None]*n
def load_module(p):
 spec=importlib.util.spec_from_file_location('bodyaudit',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
 ap=argparse.ArgumentParser();ap.add_argument('raw_dir');ap.add_argument('output');ap.add_argument('--pattern',default='*.npz');args=ap.parse_args()
 P=json.loads((T/'executor/b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'));Q=json.loads((T/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'));f=P['fcol_mm'];off=P['parent_oap_offset_mm'];a=math.radians(P['blaze_deg']);R=Rotation.from_euler('x',math.radians(P['echelle_fixed_rx_global_deg'])).as_matrix();ng=R@np.array([math.sin(a),0,math.cos(a)]);tg=R@np.array([math.cos(a),0,-math.sin(a)]);GB=np.column_stack([tg,np.cross(ng,tg),ng]);G=np.array([off,0,off*off/(4*f)+P['echelle_distance_mm']]);C=np.array(Q['fold_center_mm']);nfold=np.array(Q['fold_normal']);fu=unit(np.array([1.,0,0])-nfold[0]*nfold);FB=np.column_stack([fu,np.cross(nfold,fu),nfold]);RV=np.array(Q['relay_vertex_mm']);RB=np.array(Q['relay_frame']);RP=np.array(Q['relay_patch_center_mm']);A=RB[:,2];UV=np.array([[1.,0],[0,0],[0,1.]])
 body=load_module(T/'review/audit_upstream_opaque_bodies_v1.py')
 bodies=[('primary',lambda x,y:body.shell_hit(x,y,np.zeros(3),np.eye(3),f,[off,0],P['parent_oap_radius_mm'],30)),('echelle',lambda x,y:body.slab_hit(x,y,G,GB,P['echelle_half_groove_mm'],P['echelle_half_cross_mm'],30)),('fold',lambda x,y:body.slab_hit(x,y,C,FB,180,10,30)),('relay',lambda x,y:body.shell_hit(x,y,RV,RB,f,[off,0],P['relay_oap_radius_mm'],30))]
 files=sorted((T/args.raw_dir).glob(args.pattern));groups=[];rows=[]
 for file in files:
  with np.load(file) as d:
   p=d['positions'];dirs=d['directions'];v=d['valid'].astype(bool);w=d['source_weight'];fid=d['fiber_id'];ctrl=d['is_geometry_control'].astype(bool);accepted=d['accepted_branch'].astype(bool);wanted=ctrl|accepted;res={};steps=[]
   for j in range(1,6):
    mask=v[:,j-1];delta=p[:,j]-p[:,j-1];dt=np.sum(delta*dirs[:,j-1],axis=1);lr=np.linalg.norm(delta-dt[:,None]*dirs[:,j-1],axis=1);steps.append(dict(stage=j,min_forward_mm=float(np.min(dt[mask])),max_line_residual_mm=float(np.max(lr[mask])),lost_science=int((mask&~v[:,j]&~ctrl).sum()),lost_controls=int((mask&~v[:,j]&ctrl).sum())))
   for j,name in [(1,'primary'),(3,'primary_return')]:
    mask=v[:,j];q=p[mask,j];n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]));res[name+'_surface_mm']=float(np.max(np.abs(q[:,2]-(q[:,:2]**2).sum(1)/(4*f))));res[name+'_reflection']=float(np.max(np.abs(dirs[mask,j]-reflect(dirs[mask,j-1],n))))
   mask=v[:,2];shift=(d['echelle_order'][mask]*d['source_lambda_nm'][mask]*P['echelle_density_per_mm']*1e-6)[:,None]*tg;dd=dirs[mask,2]-dirs[mask,1];res['echelle_plane_mm']=float(np.max(np.abs((p[mask,2]-G)@ng)));res['echelle_tangent_direction']=float(np.max(np.abs(dd-(dd@ng)[:,None]*ng-shift)))
   mask=v[:,4];res['fold_plane_mm']=float(np.max(np.abs((p[mask,4]-C)@nfold)));res['fold_reflection']=float(np.max(np.abs(dirs[mask,4]-reflect(dirs[mask,3],np.broadcast_to(nfold,(mask.sum(),3))))))
   mask=v[:,5];q=(p[mask,5]-RV)@RB;n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]))@RB.T;res['relay_surface_mm']=float(np.max(np.abs(q[:,2]-(q[:,:2]**2).sum(1)/(4*f))));res['relay_reflection']=float(np.max(np.abs(dirs[mask,5]-reflect(dirs[mask,4],n))));res['unit_direction']=float(np.max(np.abs(np.linalg.norm(dirs[v],axis=1)-1)))
   findings=[];bad=np.zeros(len(w),bool)
   for j in range(1,6):
    for name,hitfun in bodies:
     hit=hitfun(p[:,j-1],p[:,j])&v[:,j-1]
     if hit.any():
      bad|=hit;findings.append(dict(segment=j,body=name,count=int(hit.sum()),controls=int((hit&ctrl).sum())))
   footprints={}
   for j,name,center,frame in [(1,'primary',np.zeros(3),np.eye(3)),(2,'echelle',G,GB),(3,'primary_return',np.zeros(3),np.eye(3)),(4,'fold',C,FB),(5,'relay',RV,RB)]:
    q=(p[v[:,j-1],j]-center)@frame
    footprints[name]=dict(min_uv_mm=np.min(q[:,:2],axis=0).tolist(),max_uv_mm=np.max(q[:,:2],axis=0).tolist(),max_radius_about_aperture_center_mm=float(np.max(np.linalg.norm(q[:,:2]-([off,0] if 'primary' in name or name=='relay' else [0,0]),axis=1))))
   good=v[:,-1]&~ctrl;pr=p[:,-1]-RP;pa=pr@A;da=dirs[:,-1]@A;sl=(dirs[:,-1]@UV)/da[:,None];ic=pr@UV-pa[:,None]*sl
   for k in range(1,6):
    m=good&(fid==k);ww=w[m];groups.append(dict(case=file.stem,fiber=k,intercept=(np.average(ic[m],axis=0,weights=ww)).tolist(),slope=(np.average(sl[m],axis=0,weights=ww)).tolist()))
   rows.append(dict(file=str(file.relative_to(T)),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),records=len(w),controls=int(ctrl.sum()),all_intended_relay_alive=bool(v[wanted,-1].all()),no_revival=bool(not v[~wanted].any()),source_total_weight_each_fiber=[float(w[fid==k].sum()) for k in range(1,6)],relay_weight_each_fiber=[float(w[(fid==k)&v[:,-1]].sum()) for k in range(1,6)],steps=steps,residuals=res,footprints=footprints,opaque_hits=findings,opaque_bad_science=int((bad&~ctrl).sum()),opaque_bad_controls=int((bad&ctrl).sum())))
 ia=np.array([g['intercept'] for g in groups]);sa=np.array([g['slope'] for g in groups]);ii=ia-ia.mean(0);ss=sa-sa.mean(0);z=float(-np.sum(ii*ss)/np.sum(ss*ss));centroids=ia+z*sa
 # One globally fixed plane for all cases and fibers. This optimizes pilot centroid variance only.
 post=[]
 for file in files:
  with np.load(file) as d:
   p=d['positions'][:,-1];dirs=d['directions'][:,-1];valid=d['valid'][:,-1].astype(bool);ctrl=d['is_geometry_control'].astype(bool);t=(z-(p-RP)@A)/(dirs@A);q=p+t[:,None]*dirs;findings=[]
   for name,hitfun in bodies:
    hit=hitfun(p,q)&valid
    if hit.any():findings.append(dict(body=name,count=int(hit.sum()),controls=int((hit&ctrl).sum())))
   post.append(dict(file=file.name,min_forward_mm=float(t[valid].min()),uv_min_mm=((q[valid]-RP)@UV).min(0).tolist(),uv_max_mm=((q[valid]-RP)@UV).max(0).tolist(),opaque_hits=findings))
 native_ok=bool(rows and all(r['all_intended_relay_alive'] and r['no_revival'] and max(r['residuals'].values())<1e-8 and all(x['min_forward_mm']>0 and x['max_line_residual_mm']<1e-8 for x in r['steps']) for r in rows));out=dict(task_id=P['task_id'],native_subset_pass=native_ok,all_declared_body_paths_clear=bool(rows and all(not r['opaque_hits'] for r in rows) and all(not r['opaque_hits'] and r['min_forward_mm']>0 for r in post)),cases=rows,joint_pupil_plane=dict(criterion='Unweighted pilot case/fiber centroid variance minimum, one global plane, no case-specific shifts; NOT a full-band converged true-white-pupil proof.',from_relay_patch_along_axis_mm=z,center_mm=(RP+z*A).tolist(),normal=A.tolist(),centroid_span_uv_mm=np.ptp(centroids,axis=0).tolist(),case_fiber_count=len(groups),post_relay_cases=post),scope='Finite native B2 pilot, including declared 30mm opaque shells/slabs. Geometric reference only; boundary source audit and sampling convergence are separate gates. Not camera/CCD/PSF/resolution/efficiency qualification.')
 (T/'review'/args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),native_subset_pass=native_ok,body_clear=out['all_declared_body_paths_clear'],joint_pupil_mm=z,body_bad_cases=[r['file'] for r in rows if r['opaque_hits']]),ensure_ascii=False))
if __name__=='__main__':main()
