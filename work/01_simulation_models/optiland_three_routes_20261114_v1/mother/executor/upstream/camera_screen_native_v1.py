from __future__ import annotations
import numpy as np
from scipy.spatial.transform import Rotation
import build_camera_model as cm

def unit(x):
 a=np.asarray(x,float); return a/np.linalg.norm(a,axis=-1,keepdims=True)

def build_model(P,F,mat,m,faces,cam,D):
 model=cm.upstream.build_system(P,F,mat,int(m),'no_prism',np.zeros(3),np.zeros(3),1.)
 glass=cm.upstream.CaF2Sellmeier(mat['A'],mat['B_um2'])
 for h,c,entry in faces:
  _,_,_,e=cm.upstream.face_frame(h,F['main'],F['H']); p=F['H'].T@c
  model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=cm.upstream.RectangularAperture(-25,25,-20,20),material=glass if entry else 'air')
 H=np.asarray(F['H']); Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]); p=H.T@cam['vertex_design_mm']; e=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=cam['radius_mm'],conic=-1,material='mirror',aperture=cm.OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0.0))
 return model

def add_detector(model,F,D):
 H=np.asarray(F['H']); center=np.asarray(D['center_design_mm'],float); normal=unit(D['normal_design']); main=unit(D['main_axis_design']); cross=unit(D['cross_axis_design'])
 if np.linalg.det(np.column_stack([main,cross,normal]))<0: cross=-cross
 e=Rotation.from_matrix(H.T@np.column_stack([main,cross,normal])).as_euler('xyz'); c=H.T@center
 hx=float(D['pixels'][0])*float(D['pixel_um'])/2000.; hy=float(D['pixels'][1])*float(D['pixel_um'])/2000.
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(c[0]),y=float(c[1]),z=float(c[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=cm.upstream.RectangularAperture(-hx,hx,-hy,hy),comment=f"Physical rectangular CCD {D['pixels'][0]}x{D['pixels'][1]} at {D['pixel_um']} um")
 return model
