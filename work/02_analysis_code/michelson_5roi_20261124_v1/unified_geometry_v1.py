"""RF -> sample-return extraction -> P0 -> two Optiland arms -> fixed mirror.
Geometry only. No coherent fields, all-mode acceptance, finite apertures or FTS qualification.
"""
import json, time
from pathlib import Path
import numpy as np
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'unified_geometry_01';O.mkdir(parents=True,exist_ok=False)
G=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));P=G['p0_frame'];BP=np.column_stack([P['x_global'],P['y_global'],P['z_global']]);p0=np.array(P['origin_mm']);a=np.pi/4;normal=np.array([-np.sin(a),0,np.cos(a)]);back=3*normal;cf=np.array([100.,0,0]);cb=cf-3*normal
positions=np.array([[0,0],[-.25,0],[.25,0],[0,-.25],[0,.25]]);angles=np.array([[0,0],[-.001,0],[.001,0],[0,-.001],[0,.001]])
def hit(p,d,o,n):
 t=np.einsum('ij,j->i',o-p,n)/np.einsum('ij,j->i',d,n)
 if np.min(t)<-1e-7:raise ValueError('backward ray')
 return p+t[:,None]*d,t
def refract(d,n,n1,n2):
 n=n*np.sign(np.mean(d@n));ci=d@n;tang=n1/n2*(d-ci[:,None]*n);return tang+np.sqrt(1-np.sum(tang*tang,axis=1))[:,None]*n
def initial(meta):
 pl=meta['planes'];B=np.array(pl['15']['R']);nr=meta['medium_index']; origin=np.array(pl['15']['origin_mm']);
 xy=np.repeat(positions,len(angles),axis=0);q=np.tile(angles,(len(positions),1))+np.array(meta['carrier']);p=origin+xy[:,0,None]*B[:,0]+xy[:,1,None]*B[:,1]
 d=(np.column_stack((q/nr,-np.sqrt(1-np.sum((q/nr)**2,axis=1))))@B.T)
 lengths=[]
 for index in ('13','10'):
  S=pl[index];loc=np.array(S['origin_mm']);norm=np.array(S['R'])[:,2];p,dl=hit(p,d,loc,norm);lengths.append(dl)
  if index=='13': d=refract(d,norm,nr,1.)
  else:d=d-2*(d@norm)[:,None]*norm
 p,dl=hit(p,d,p0,BP[:,2]);lengths.append(dl)
 local=(p-p0)@BP;direction=d@BP
 return local,direction,np.column_stack(lengths)
def surf(pos,mat='air',ry=-a):return dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=ry,material=mat)
def arm(meta,kind,loc,vec):
 glass=materials.IdealMaterial(n=float(meta['medium_index']))
 if kind=='reflected':seq=[surf([0,0,0],'mirror'),surf(cf,glass),surf(cb),surf([200,0,0],'mirror',np.pi/2),surf(cb,glass),surf(cf),surf([0,0,0],glass),surf(back),surf([-100,0,0],'air',np.pi/2)]
 else:seq=[surf([0,0,0],glass),surf(back),surf([0,0,200],'mirror',0),surf(back,glass),surf([0,0,0],'mirror'),surf(back),surf([-100,0,0],'air',np.pi/2)]
 o=optic.Optic(kind);o.surfaces.add(index=0,z=-100)
 for j,s in enumerate(seq,1):o.surfaces.add(index=j,**s)
 n=len(loc);ray=RealRays(x=loc[:,0],y=loc[:,1],z=np.full(n,-100.),L=vec[:,0],M=vec[:,1],N=vec[:,2],intensity=np.ones(n),wavelength=np.full(n,float(meta['wavelength_nm'])/1000.))
 trace=[]
 for j in range(1,len(seq)+1):
  o.surfaces[j].trace(ray);trace.append({'surface_index':j,'xyz_mm':np.column_stack([ray.x,ray.y,ray.z]).tolist(),'direction':np.column_stack([ray.L,ray.M,ray.N]).tolist(),'opd_mm':np.asarray(ray.opd).tolist(),'intensity':np.asarray(ray.i).tolist()})
 pp=np.column_stack((ray.z-.9575412395817,ray.y,np.zeros(n)));dd=np.column_stack((ray.N,ray.M,-ray.L))
 return pp,dd,trace
def mirror(points,dirs,mirror_z):
 # Fixed P1 frame: +z is outgoing chief at 400nm; image plane is 4m behind mirror.
 tilt=np.deg2rad(.25);o=optic.Optic('fixed 1:1 mirror');o.surfaces.add(index=0,z=0);o.surfaces.add(index=1,z=float(mirror_z),ry=tilt,radius=-4000.,material='mirror',aperture=100.);o.surfaces.add(index=2,z=float(mirror_z-4000.));
 n=len(points);ray=RealRays(x=points[:,0],y=points[:,1],z=points[:,2],L=dirs[:,0],M=dirs[:,1],N=dirs[:,2],intensity=np.ones(n),wavelength=np.full(n,.4));o.surfaces[1].trace(ray);mp=np.column_stack([ray.x,ray.y,ray.z]);mi=np.asarray(ray.i).copy();o.surfaces[2].trace(ray);return np.column_stack([ray.x,ray.y,ray.z]),np.column_stack([ray.L,ray.M,ray.N]),mp,mi,np.asarray(ray.i)
start=time.perf_counter();m400=json.loads((D/'field_400.000000.json').read_text(encoding='utf8'));loc,vec,seg=initial(m400);pp,dd,tr=arm(m400,'reflected',loc,vec)
# Same RF point, symmetric angular probes. Propagation back from P1 to
# virtual object: x=P1_x - distance*(d_x/d_z).
slope=dd[:,0]/dd[:,2];leff=(pp[2,0]-pp[1,0])/(slope[2]-slope[1]);mirror_z=4000-leff
if not (0<mirror_z<4000):raise ValueError('No positive physically accessible mirror spacing: '+str(mirror_z))
image,dout,mp,mi,ii=mirror(pp,dd,mirror_z);center=image[0,:2].copy();results=[]
for path in sorted(D.glob('field_*.json')):
 meta=json.loads(path.read_text(encoding='utf8'));loc,vec,segments=initial(meta)
 for kind in ('reflected','transmitted'):
  pp,dd,trace=arm(meta,kind,loc,vec);image,dout,mp,mi,ii=mirror(pp,dd,mirror_z)
  results.append({'wavelength_nm':meta['wavelength_nm'],'arm':kind,'p0_xy_mm':loc[:,:2].tolist(),'p0_direction':vec.tolist(),'p1_xy_mm':pp[:,:2].tolist(),'p1_direction':dd.tolist(),'mirror_xyz_mm':mp.tolist(),'image_xyz_mm':image.tolist(),'image_direction':dout.tolist(),'mirror_intensity':mi.tolist(),'image_intensity':ii.tolist(),'prior_segment_mm':segments.tolist(),'optiland_surfaces':trace})
report={'scope':'Engineering geometric rays only: saved RF planes and nominal carrier, actual ray refraction/reflection through glass and pickoff, fixed P0 and two fixed Optiland arm prescriptions, fixed spherical mirror. 25 RF position/direction probes per node. Not sampled finite-source modes, vector wavefront, fiber diffraction, real finite pickoff aperture, ghosts or measured hardware.','object_position_mm':positions.tolist(),'RF_kt_offsets_over_k0':angles.tolist(),'p0_frame_global':P,'FTS_local_origin':'P0 is (0,0,-100mm); mirror frame P1 origin is FTS (-100,0,0.9575412395817) and basis (+Z,+Y,-X).','mirror_z_from_p1_mm':float(mirror_z),'effective_rf_distance_to_p1_400mm':float(leff),'mirror_radius_mm':-4000.,'mirror_tilt_y_deg':.25,'mirror_aperture_mm':100.,'image_plane_z_from_p1_mm':float(mirror_z-4000.),'fiber_array_center_image_xy_mm':center.tolist(),'fiber_centers_image_xy_mm':(center+np.array([[0,0],[.25,0],[-.25,0],[0,.25],[0,-.25]])).tolist(),'running_seconds':time.perf_counter()-start,'results':results}
(O/'geometry.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
