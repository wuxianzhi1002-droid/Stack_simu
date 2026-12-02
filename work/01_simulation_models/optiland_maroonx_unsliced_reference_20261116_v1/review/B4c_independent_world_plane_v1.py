"""Independent world-space line/CCD-plane reference. No native trace or lens prescription."""
from pathlib import Path
import json,numpy as np

def unit(x):
 a=np.asarray(x,dtype=float);return np.divide(a,np.linalg.norm(a,axis=-1,keepdims=True))

def plane_basis(x,y,z,delta_mm,tx,ty,f_mm,lens,roll_deg=0.,shift_mm=(0.,0.)):
 x,y,z=map(lambda a:np.asarray(a,float),(x,y,z));normal=unit(z-tx*x-ty*y);ex=unit(x+tx*z);ey=np.cross(normal,ex);theta=np.deg2rad(roll_deg);u=np.cos(theta)*ex+np.sin(theta)*ey;v=-np.sin(theta)*ex+np.cos(theta)*ey;origin=np.asarray(lens,float)+(f_mm+delta_mm)*z;center=origin+shift_mm[0]*u+shift_mm[1]*v
 return dict(normal=normal,u=u,v=v,origin=origin,center=center)

def intersect(q,post,alive,frame,pixels=(4096,6144),pixel_mm=.015):
 q=np.asarray(q,float);post=np.asarray(post,float);alive=np.asarray(alive,bool);normal=frame['normal'];den=post@normal;numerator=(frame['center']-q)@normal;t=np.divide(numerator,den,out=np.full(len(q),np.nan),where=np.abs(den)>1e-14);hit=q+t[:,None]*post;uv=(hit-frame['center'])@np.column_stack([frame['u'],frame['v']]);valid=alive&np.isfinite(hit).all(1)&np.isfinite(post).all(1)&(t>0)&(den>1e-12);inside=valid&(np.abs(uv)<=np.asarray(pixels)*pixel_mm/2+1e-9).all(1)
 return dict(t_mm=t,hit=hit,uv=uv,valid=valid,inside=inside)

def map_native(p,d,alive,spec,f_mm,radius_mm,frame,pixels,pixel_mm):
 z=unit(spec['nominal_axis_global']);x=np.asarray(spec['x_axis_global'],float);x=unit(x-z*np.dot(x,z));y=np.cross(z,x);lens=np.array(spec['lens_center_mm']);den=d@z;t=np.divide((lens-p)@z,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);hit=p+t[:,None]*d;rad=np.linalg.norm(hit-lens,axis=1);lens_valid=alive&np.isfinite(hit).all(1)&(den>1e-12)&(t>0)&(rad<=radius_mm+1e-9);nominal=lens+f_mm*z;slope=np.column_stack([d@x,d@y])/den[:,None];qf=nominal+f_mm*slope[:,0,None]*x+f_mm*slope[:,1,None]*y;post=unit(qf-hit);r=intersect(hit,post,lens_valid,frame,pixels,pixel_mm);r.update(lens_hit=hit,lens_t_mm=t,lens_radial_mm=rad,lens_valid=lens_valid,qf=qf,post=post);return r

def controls():
 x=np.array([1.,0,0]);y=np.array([0.,1,0]);z=np.array([0.,0,1]);fr=plane_basis(x,y,z,0,.1,0,10,[0,0,0]);p=np.array([[2.,0,0]]);v=unit([[-.2,0,1]]);a=intersect(p,v,[True],fr,pixels=(10000,10000));tests={'known_tilted_plane_hit':np.allclose(a['hit'][0],[0,0,10],atol=1e-12),'orthonormal_pixel_axes':np.max(np.abs(np.column_stack([fr['u'],fr['v'],fr['normal']]).T@np.column_stack([fr['u'],fr['v'],fr['normal']])-np.eye(3)))<1e-12}
 fr2=plane_basis(x,y,z,2,0,0,100,[0,0,0]);h=intersect(np.array([[5.,2,0]]),unit([[-.05,-.02,1]]),[True],fr2,pixels=(10000,10000));tests['parallel_shift_analytic']=np.allclose(h['hit'][0],[-.1,-.04,102],atol=1e-12)
 a=intersect(p,v,[False],fr);tests['dead_not_revived']=not a['valid'][0]
 b=intersect(p,-v,[True],fr);tests['backward_plane_rejected']=not b['valid'][0]
 c=intersect(np.array([[10.,10,0]]),np.array([[0.,0,1]]),[True],fr,pixels=(10,10));tests['finite_CCD']=bool(c['valid'][0] and not c['inside'][0])
 th=.71;rot=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]]);shift=np.array([3.,4,5]);fr3={k:(val@rot.T+shift if k in ['origin','center'] else val@rot.T) for k,val in fr.items()};b=intersect(p@rot.T+shift,v@rot.T,[True],fr3,pixels=(10000,10000));a=intersect(p,v,[True],fr,pixels=(10000,10000));tests['rigid_world_transform']=np.max(np.abs(b['hit']-(a['hit']@rot.T+shift)))<1e-12;tests['pixel_distance_invariant']=np.max(np.abs(a['uv']-b['uv']))<1e-12
 spec=dict(nominal_axis_global=z,x_axis_global=x,lens_center_mm=[0,0,0]);plain=plane_basis(x,y,z,0,0,0,100,[0,0,0]);r=map_native(np.array([[1.,0,-10],[1000,0,-10]]),unit([[.1,0,1],[0,0,1]]),np.array([True,True]),spec,100,10,plain,(10000,10000),.015);tests['nominal_reference_regression']=np.max(np.abs(r['hit'][0]-[10,0,100]))<1e-12;tests['finite_lens_no_revival']=not r['lens_valid'][1] and not r['inside'][1];tests['finite_unit_post_direction']=np.isfinite(r['post'][r['lens_valid']]).all() and np.max(np.abs(np.linalg.norm(r['post'][r['lens_valid']],axis=1)-1))<1e-12
 return {k:bool(v) for k,v in tests.items()}
if __name__=='__main__':
 tests=controls();out=dict(tests=tests,passed=all(tests.values()),scope='Independent exact world-line intersection and orthonormal detector plane controls, not physical camera qualification.');Path(__file__).with_suffix('.controls.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
