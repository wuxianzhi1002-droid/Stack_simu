"""RF -> sample-return extraction -> P0 -> two Optiland arms -> fixed mirror.
Geometry only. No coherent fields, all-mode acceptance, finite apertures or FTS qualification.
"""
import json, time
from pathlib import Path
import numpy as np
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'fold_pupil_probe_01';O.mkdir(parents=True,exist_ok=False)
G=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));P=G['p0_frame'];BP=np.column_stack([P['x_global'],P['y_global'],P['z_global']]);p0=np.array(P['origin_mm']);a=np.pi/4;normal=np.array([-np.sin(a),0,np.cos(a)]);back=3*normal;cf=np.array([100.,0,0]);cb=cf-3*normal
positions=np.array([[0,0],[-.25,0],[.25,0],[0,-.25],[0,.25]]);angles=np.array([[0,0],[-.006,0],[.006,0],[0,-.006],[0,.006]])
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

f=json.loads((R/'folded_layout_01/layout.json').read_text(encoding='utf8'));F=np.array(f['fold_center_p1_mm']);fn=np.array(f['fold_normal_p1']);mirror_z=2304.0846532586647;rows=[]
for w in [200.,400.,600.]:
 meta=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'));loc,vec,segs=initial(meta)
 for kind in ['reflected','transmitted']:
  pp,dd,tr=arm(meta,kind,loc,vec);image,di,mp,mi,ii=mirror(pp,dd,mirror_z);out=image-mp;out/=np.linalg.norm(out,axis=1)[:,None];tf=((F-mp)@fn)/(out@fn);q=mp+tf[:,None]*out;rad=np.linalg.norm(q-F,axis=1)
  tin=((F-pp)@fn)/(dd@fn);qi=pp+tin[:,None]*dd;ri=np.linalg.norm(qi-F,axis=1);blocked=(tin>0)&(tin<np.linalg.norm(mp-pp,axis=1))&(ri<10.)
  rows.append({'wavelength_nm':w,'arm':kind,'p0_window_exceed_4mm_count':int(np.sum(np.max(abs(loc[:,:2]),axis=1)>4)),'mirror_transmitted':int(np.count_nonzero(mi)),'mirror_total':len(mi),'fold_outside_radius10_count':int(np.sum(rad>10)),'fold_radius_max_mm':float(np.max(rad)),'incoming_blocked_by_fold_count':int(np.sum(blocked)),'incoming_min_fold_radius_mm':float(np.min(ri))})
report={'scope':'Conservative deterministic 5 RF directions including ±.006 k0 and 5 object positions; not actual GH5 angular support, not diffraction or full aperture certification.','rows':rows};(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
