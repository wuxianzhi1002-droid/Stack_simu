from pathlib import Path
import numpy as np,json,math,hashlib,argparse
from scipy.spatial.transform import Rotation
T=Path(__file__).resolve().parents[1]
def roots(a,b,c):
 a=np.asarray(a);b=np.asarray(b);c=np.asarray(c);linear=np.abs(a)<1e-12;disc=b*b-4*a*c;sq=np.sqrt(np.maximum(disc,0));q=-.5*(b+np.copysign(sq,b));aa=np.where(linear,1,a);qq=np.where(np.abs(q)<1e-25,1,q);r1=q/aa;r2=c/qq
 r1=np.where(linear,np.where(np.abs(b)>1e-12,-c/np.where(np.abs(b)>1e-12,b,1),np.nan),r1);r2=np.where(linear,np.nan,r2);r1=np.where((~linear)&(disc<0),np.nan,r1);r2=np.where(disc<0,np.nan,r2);return np.column_stack([r1,r2])
def shell_hit(p0,p1,vertex,frame,f,offset,radius,thickness):
 p=(p0-vertex)@frame;v=(p1-p0)@frame;dx,dy,dz=v.T;x,y,z=p.T
 ac=dx*dx+dy*dy;bc=2*((x-offset[0])*dx+(y-offset[1])*dy);cc=(x-offset[0])**2+(y-offset[1])**2-radius**2
 af=-ac/(4*f);bf=dz-(x*dx+y*dy)/(2*f);cf=z-(x*x+y*y)/(4*f)
 rs=np.column_stack([np.zeros(len(p)),np.ones(len(p)),roots(ac,bc,cc),roots(af,bf,cf),roots(af,bf,cf+thickness)]);rs=np.clip(np.nan_to_num(rs,nan=0,posinf=1,neginf=0),0,1);rs.sort(axis=1);lo=rs[:,:-1];hi=rs[:,1:];mid=(lo+hi)/2
 fv=af[:,None]*mid*mid+bf[:,None]*mid+cf[:,None];cv=ac[:,None]*mid*mid+bc[:,None]*mid+cc[:,None];length=np.linalg.norm(v,axis=1)
 inside=(hi-lo)*length[:,None]>1e-7;inside&=(cv<=1e-8)&(fv>=-thickness-1e-9)&(fv<=1e-9);return np.any(inside,axis=1)
def slab_hit(p0,p1,C,B,hu,hv,thickness):
 a=(p0-C)@B;d=(p1-p0)@B;enter=np.zeros(len(a));leave=np.ones(len(a));ok=np.ones(len(a),bool)
 for j,(l,h) in enumerate(zip([-hu,-hv,0],[hu,hv,thickness])):
  parallel=np.abs(d[:,j])<1e-14;ok&=(~parallel)|((a[:,j]>=l)&(a[:,j]<=h));den=np.where(parallel,1,d[:,j]);v1=(l-a[:,j])/den;v2=(h-a[:,j])/den;enter=np.maximum(enter,np.where(parallel,-np.inf,np.minimum(v1,v2)));leave=np.minimum(leave,np.where(parallel,np.inf,np.maximum(v1,v2)))
 return ok&((leave-enter)*np.linalg.norm(p1-p0,axis=1)>1e-7)&(leave>0)&(enter<1)
def audit(raw,P,overrides=None):
 D=np.load(raw);M=json.loads(raw.with_suffix('.json').read_text(encoding='utf-8'));p=D['positions'];d=D['directions'];valid=D['valid'];w=D['source_weight'];fid=D['fiber_id'];N=len(w);control=D['is_geometry_control'] if 'is_geometry_control' in D else np.zeros(N,bool);f=P['fcol_mm'];off=P['parent_oap_offset_mm'];a=math.radians(P['blaze_deg']);rot=Rotation.from_euler('x',math.radians(P['echelle_fixed_rx_global_deg'])).as_matrix();gn=rot@np.array([math.sin(a),0,math.cos(a)]);gt=rot@np.array([math.cos(a),0,-math.sin(a)]);G=np.array([off,0,off*off/(4*f)+P['echelle_distance_mm']]);fg=np.column_stack([gt,np.cross(gn,gt),gn]);C=np.array(M['fold']['center_mm']);FB=np.array(M['fold']['frame_global']);RV=np.array(M['relay_oap']['vertex_mm']);RB=np.array(M['relay_oap']['frame_global']);fu=P['fold_half_u_mm'];fv=P['fold_half_v_mm']
 if overrides:fu=overrides.get('fold_half_u_mm',fu);fv=overrides.get('fold_half_v_mm',fv)
 bodies=[('primary',lambda x,y:shell_hit(x,y,np.zeros(3),np.eye(3),f,[off,0],P['parent_oap_radius_mm'],30)),('echelle',lambda x,y:slab_hit(x,y,G,fg,P['echelle_half_groove_mm'],P['echelle_half_cross_mm'],30)),('fold',lambda x,y:slab_hit(x,y,C,FB,fu,fv,30)),('relay',lambda x,y:shell_hit(x,y,RV,RB,f,[off,0],P['relay_oap_radius_mm'],30))]
 segments=[(M['stages'][j-1]['name'],p[:,j-1],p[:,j],valid[:,j-1]) for j in range(1,p.shape[1])]
 if 'white_pupil_reference_positions' in D:segments.append(('post_relay_to_reference_plane',p[:,-1],D['white_pupil_reference_positions'],valid[:,-1]))
 union=np.zeros(N,bool);findings=[]
 for stage,x,y,alive in segments:
  for body,fun in bodies:
   hit=fun(x,y)&alive
   if hit.any():
    union|=hit;findings.append(dict(segment=stage,body=body,records=int(hit.sum()),control_records=int((hit&control).sum()),source_weight_each_fiber=[float(w[hit&(fid==k)].sum()) for k in range(1,6)],example_ray_indices=np.flatnonzero(hit)[:8].tolist()))
 return dict(raw_file=str(raw.relative_to(T)),raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),unexpected_body_hits=findings,unique_bad_records=int(union.sum()),bad_controls=int((union&control).sum()),affected_original_source_weight_each_fiber=[float(w[union&(fid==k)].sum()) for k in range(1,6)],declared_body_assumptions={'all_backings_mm':30,'parent_axis_backing_shell_mm':[-30,0],'plane_coating_backing_normal_slab_mm':[0,30],'fold_clear_mm':[2*fu,2*fv]},scope='Exact segment/slab and paraboloidal-shell inequality intervals at finite recorded native rays, 1e-7mm interval tolerance. Intended endpoint zero-volume contact excluded; all other positive-length body occupancy invalidates intended path. No mount/manufacturing/continuum qualification.')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('case_dir');ap.add_argument('parameter');ap.add_argument('output');ap.add_argument('--fold-u',type=float);ap.add_argument('--fold-v',type=float);args=ap.parse_args();P=json.loads((T/args.parameter).read_text(encoding='utf-8'));over={}
 if args.fold_u is not None:over['fold_half_u_mm']=args.fold_u
 if args.fold_v is not None:over['fold_half_v_mm']=args.fold_v
 rows=[audit(p,P,over) for p in sorted((T/args.case_dir).glob('*.npz'))];out=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',parameter_file=args.parameter,parameter_sha256=hashlib.sha256((T/args.parameter).read_bytes()).hexdigest(),effective_overrides=over,cases=rows,all_recorded_paths_clear=bool(rows and all(r['unique_bad_records']==0 for r in rows)))
 (T/'review'/args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'cases':len(rows),'all_clear':out['all_recorded_paths_clear'],'findings':[(r['raw_file'],r['unexpected_body_hits']) for r in rows if r['unexpected_body_hits']]},ensure_ascii=False))
if __name__=='__main__':main()
