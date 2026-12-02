from pathlib import Path
import sys,json,copy,warnings
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s
cm=s.cm;up=cm.upstream

def unit(v):return np.asarray(v)/np.linalg.norm(v)
def faces_minimum(sin,axis,apex,nref):
 A=np.radians(apex);i=np.arcsin(nref*np.sin(A/2));return Rotation.from_rotvec(axis*i).apply(sin),Rotation.from_rotvec(axis*(i-A)).apply(sin)
def camera_after(cam0,D0,oldref,oldout,newref,newout):
 axis=np.cross(oldout,newout);angle=np.arctan2(np.linalg.norm(axis),np.dot(oldout,newout));rot=np.eye(3) if abs(angle)<1e-12 else Rotation.from_rotvec(unit(axis)*angle).as_matrix();cam=copy.deepcopy(cam0);D=copy.deepcopy(D0)
 for k in ['axis','ex','ey']:cam[k]=rot@np.asarray(cam0[k])
 for k in ['vertex_design_mm','patch_center_design_mm']:cam[k]=newref+rot@(np.asarray(cam0[k])-oldref)
 for k in ['normal_design','main_axis_design','cross_axis_design']:D[k]=(rot@np.asarray(D0[k])).tolist()
 D['center_design_mm']=(newref+rot@(np.asarray(D0['center_design_mm'])-oldref)).tolist();D['pixels']=[4096,4096];D['active_side_mm']=4096*.0135;cam['detector']=D
 return cam,D,rot

def layout(kind,P,F,mat,Dp):
 c1,c2,n400,_=up.prism_pose(P,F,mat);sg=F['sg'];h1=F['h1'];h2=F['h2'];inside=up.refract(sg,h1,h1,1,n400);baseout=up.refract(inside,h2,h2,n400,1);k=unit(np.cross(sg,h1));faces=[(h1,c1,True),(h2,c2,False)];oldc2=c2.copy()
 if kind=='single60_min400':
  h1,h2=faces_minimum(sg,k,60,n400);inside=up.refract(sg,h1,h1,1,n400);c2=c1+45*inside;faces=[(h1,c1,True),(h2,c2,False)];newout=up.refract(inside,h2,h2,n400,1)
 elif kind=='double55_min400':
  h3,h4=faces_minimum(baseout,k,55,n400);c3=c2+100*baseout;si2=up.refract(baseout,h3,h3,1,n400);c4=c3+45*si2;newout=up.refract(si2,h4,h4,n400,1);faces.extend([(h3,c3,True),(h4,c4,False)]);c2=c4
 else:newout=baseout
 cam0=cm.camera_design(Dp,F,oldc2,cm.candidate_detector());cam,D,rot=camera_after(cam0,cm.candidate_detector(),oldc2,baseout,c2,newout)
 return faces,cam,D,rot

def build(m,P,F,mat,faces,cam):
 # Reuse only source + grating from frozen builder; all prism faces are actual native surfaces.
 model=up.build_system(P,F,mat,m,'no_prism',np.zeros(3),np.zeros(3),1.)
 glass=up.CaF2Sellmeier(mat['A'],mat['B_um2'])
 for h,c,entry in faces:
  _,_,_,e=up.face_frame(h,F['main'],F['H']);p=F['H'].T@c
  model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=up.RectangularAperture(-25,25,-20,20),material=glass if entry else 'air')
 H=F['H'];p=H.T@cam['vertex_design_mm'];e=Rotation.from_matrix(H.T@np.column_stack([cam['ex'],cam['ey'],cam['axis']])).as_euler('xyz')
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=cam['radius_mm'],conic=-1,material='mirror',aperture=cm.OffsetRadialAperture(34,offset_x=35,offset_y=0))
 D=cam['detector'];axes=np.column_stack([D['main_axis_design'],D['cross_axis_design'],D['normal_design']]);axes[:,1]*=1 if np.linalg.det(axes)>0 else -1;e=Rotation.from_matrix(H.T@axes).as_euler('xyz');p=H.T@D['center_design_mm'];half=D['active_side_mm']/2
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=up.RectangularAperture(-half,half,-half,half))
 return model

def main():
 P,Dp,mat,mapping,iv=up.load_inputs();F=up.build_frames(mapping,Dp);core=s.nodes(2,12,.1);pupil=s.nodes(2,12,12.5);fields=(core[None,:,:]+np.column_stack([np.arange(-2,3)*.8,np.zeros(5)])[:,None,:])*.1;allrows=[];native=0;configs={}
 for kind in ['single55_control','single60_min400','double55_min400']:
  faces,cam,D,rot=layout(kind,P,F,mat,Dp);configs[kind]={'faces':[{'normal':h.tolist(),'center_mm':c.tolist(),'enter_CaF2':en} for h,c,en in faces],'camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items()},'proper_rigid_rotation':rot.tolist()}
  for m in [44,45,46,66,88,110,130,131]:
   b=next(x for x in iv if x['m']==m);lams=np.linspace(b['lo'],b['hi'],5);model=build(m,P,F,mat,faces,cam);r=cm.make_rays(F,D,P,lams[0],pupil,np.tile(fields[None],(5,1,1,1)).reshape(-1,2));r.w=np.repeat(lams/1000,5*len(core)*len(pupil));n=len(r.i);native+=n;alive=[];positions=[];directions=[]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    for surf in model.surfaces:
     surf.trace(r);p,d=cm.positions_dirs(r);positions.append((F['H']@p.T).T);directions.append((F['H']@d.T).T);alive.append(np.asarray(r.i)>0)
   u,v,ix,iy,inside=cm.pixel_indices(positions[-1],D,F);a=np.asarray(alive).T;alive_final=a[:,-1];forward=[]
   for j in range(1,len(positions)):
    forward.append(np.sum((positions[j]-positions[j-1])*directions[j-1],axis=1))
   dst=OUT/f'prism_preflight_{kind}_m{m:03d}.npz';np.savez_compressed(dst,wavelengths_nm=lams,source_image_unique_mm=fields,pupil_xy_mm=pupil,ccd_uv_mm=np.column_stack([u,v]),alive=a,inside=inside,positions_design_mm=np.stack(positions,axis=1),directions_design=np.stack(directions,axis=1),forward_segment_mm=np.stack(forward,axis=1))
   good=alive_final&inside;allrows.append({'kind':kind,'order':m,'rays':n,'alive_fraction_by_surface':[float(np.mean(z)) for z in alive],'at4096_fraction':float(np.mean(good)),'at2048_fraction_of_input':float(np.mean(good&(abs(u)<13.824)&(abs(v)<13.824))),'negative_segment_count':int(np.sum(np.asarray(forward)<-1e-7)),'alive_ccd_bounds_mm':[float(np.min(u[alive_final])),float(np.max(u[alive_final])),float(np.min(v[alive_final])),float(np.max(v[alive_final]))] if np.any(alive_final) else None,'raw':dst.name})
 result={'task_id':'TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A','scope':'Independent native physical-prism preflight, 8 representative orders only; ideal source M=.1 p=.8. Not executor delivery or full-band separation/convergence. Final CCD physical4096square,2048comparison same coordinates.','native_rays':native,'configurations':configs,'rows':allrows};(OUT/'physical_prism_preflight_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({'native_rays':native,'rows':allrows},indent=2))
if __name__=='__main__':main()
