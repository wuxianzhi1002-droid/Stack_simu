"""Optiland 0.6.2 native sequential traces of final FTS arms and folded relay."""
import json,hashlib
from pathlib import Path
from importlib.metadata import version
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import optiland
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'goal1_optical_continuous_3d_04'
if O.exists():raise FileExistsError(O)
g=json.loads((R/'unified_geometry_02/geometry.json').read_text(encoding='utf-8'));f=json.loads((R/'folded_layout_02/layout.json').read_text(encoding='utf-8'));m=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text(encoding='utf-8'));meta=json.loads((D/'field_400.000000.json').read_text(encoding='utf-8'));glass=materials.IdealMaterial(n=meta['medium_index']);ang=np.pi/4;normal=np.array([-np.sin(ang),0,np.cos(ang)]);back=3*normal;cf=np.array([100.,0,0]);cb=cf-3*normal

def surf(pos,mat='air',ry=-ang,diam=50.):return dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=ry,material=mat,aperture=diam)
def arm(kind):
 if kind=='reflected':seq=[('BS front',surf([0,0,0],'mirror')),('compensator front',surf(cf,glass)),('compensator rear',surf(cb)),('fixed mirror',surf([200,0,0],'mirror',np.pi/2,100.)),('compensator rear',surf(cb,glass)),('compensator front',surf(cf)),('BS front',surf([0,0,0],glass)),('BS rear',surf(back)),('P1',surf([-100,0,0],'air',np.pi/2,200.))]
 else:seq=[('BS front',surf([0,0,0],glass)),('BS rear',surf(back)),('scan mirror',surf([0,0,200],'mirror',0,100.)),('BS rear',surf(back,glass)),('BS front',surf([0,0,0],'mirror')),('BS rear',surf(back)),('P1',surf([-100,0,0],'air',np.pi/2,200.))]
 o=optic.Optic('FTS '+kind);o.surfaces.add(index=0,z=-100,comment='P0')
 for i,(name,kw) in enumerate(seq,1):o.surfaces.add(index=i,comment=name,is_stop=(i==1),**kw)
 o.set_aperture('EPD',1.6);o.fields.set_type('object_height');o.fields.add(y=0);o.wavelengths.add(.4,is_primary=True);ray=RealRays(x=[0.],y=[0.],z=[-100.],L=[0.],M=[0.],N=[1.],intensity=[1.],wavelength=[.4]);trace=[]
 for i,(name,kw) in enumerate(seq,1):
  o.surfaces[i].trace(ray);trace.append({'surface':name,'xyz_mm':[float(ray.x[0]),float(ray.y[0]),float(ray.z[0])],'direction':[float(ray.L[0]),float(ray.M[0]),float(ray.N[0])],'intensity':float(ray.i[0])})
 return o,trace
F=np.array(f['fold_center_p1_mm']);basis=np.array(m['fold_frame_basis']);front=F+basis@np.array(m['plate_front_mm']);rear=F+basis@np.array(m['plate_rear_mm']);fiber=F+basis@np.array([0.,0.,2000.]);theta=np.arctan2(m['plate_normal'][2],m['plate_normal'][0]);o=optic.Optic('Final folded relay');o.surfaces.add(index=0,z=0,comment='P1');o.surfaces.add(index=1,z=g['mirror_z_from_p1_mm'],ry=np.deg2rad(.5),radius=-4000.,material='mirror',aperture=100.,is_stop=True,comment='Spherical mirror R=-4000');o.surfaces.add(index=2,x=F[0],y=F[1],z=F[2],rx=-np.pi/4,ry=np.deg2rad(1),material='mirror',aperture=40.,comment='40mm fold mirror');o.surfaces.add(index=3,x=front[0],y=front[1],z=front[2],ry=np.pi/2,rz=theta,material=glass,aperture=100.,comment='Corrector front');o.surfaces.add(index=4,x=rear[0],y=rear[1],z=rear[2],ry=np.pi/2,rz=theta,material='air',aperture=100.,comment='Corrector rear');o.surfaces.add(index=5,x=fiber[0],y=fiber[1],z=fiber[2],rx=-np.pi/2,aperture=100.,comment='Fiber plane');o.set_aperture('EPD',26.);o.fields.set_type('object_height');o.fields.add(y=0);o.wavelengths.add(.4,is_primary=True)
ray=RealRays(x=[0.],y=[0.],z=[0.],L=[0.],M=[0.],N=[1.],intensity=[1.],wavelength=[.4]);tr=[]
for i in range(1,6):
 o.surfaces[i].trace(ray);tr.append({'surface':i,'xyz_mm':[float(ray.x[0]),float(ray.y[0]),float(ray.z[0])],'direction':[float(ray.L[0]),float(ray.M[0]),float(ray.N[0])],'intensity':float(ray.i[0])})
ref=next(x for x in g['results'] if x['wavelength_nm']==400 and x['arm']=='reflected');savedfold=next(x for x in f['rows'] if x['wavelength_nm']==400 and x['arm']=='reflected');savedmap=next(x for x in m['rows'] if x['wavelength_nm']==400 and x['arm']=='reflected');expected=[np.array(ref['mirror_xyz_mm'][0]),np.array(savedfold['fold_points_mm'][0]),F+basis@np.array(savedmap['plate_front_mm'][0]),F+basis@np.array(savedmap['plate_rear_mm'][0]),F+basis@np.r_[savedmap['image_xy_mm'][0],2000.]];err=[float(np.linalg.norm(np.array(x['xyz_mm'])-y)) for x,y in zip(tr,expected)]
if max(err)>1e-7 or any(x['intensity']<=0 for x in tr):raise ValueError('native relay does not close with saved geometry')

from mpl_toolkits.mplot3d.art3d import Poly3DCollection
O.mkdir(); arms={k:arm(k) for k in ('reflected','transmitted')}
p1=np.array([-100.,0.,.9575412395817])
def to_p1(p):
 p=np.asarray(p);return np.stack((p[...,2]-p1[2],p[...,1],-(p[...,0]-p1[0])),axis=-1)
refp=to_p1(arms['reflected'][1][-1]['xyz_mm']);transp=to_p1(arms['transmitted'][1][-1]['xyz_mm']);d0=np.array(arms['reflected'][1][-1]['direction']);d1=np.array(arms['transmitted'][1][-1]['direction']);assert max(np.linalg.norm(refp),np.linalg.norm(transp),np.linalg.norm(d0-d1))<1e-9
# Trace the actual two FTS output rays through the same relay surfaces, not merely join separate sketches.
chains={}
for key,(model,t) in arms.items():
 pos=to_p1(t[-1]['xyz_mm']); q=t[-1]['direction']; direction=np.array([q[2],q[1],-q[0]]);ray=RealRays(x=[pos[0]],y=[pos[1]],z=[pos[2]],L=[direction[0]],M=[direction[1]],N=[direction[2]],intensity=[1.],wavelength=[.4]);relay=[]
 for i in range(1,6):
  o.surfaces[i].trace(ray);relay.append([float(ray.x[0]),float(ray.y[0]),float(ray.z[0])]);assert float(ray.i[0])>0
 chains[key]={'fts':to_p1(np.vstack((np.array([0.,0.,-100.]),*[np.array(a['xyz_mm']) for a in t]))),'relay':np.asarray(relay)}
chainerr={k:float(max(np.linalg.norm(a-np.asarray(b['xyz_mm'])) for a,b in zip(v['relay'],tr))) for k,v in chains.items()}
if max(chainerr.values())>1e-7:raise ValueError(chainerr)
# Native Optiland geometry sag + local-to-global coordinate conversion build surface meshes.
def mesh(surface, tf=lambda x:x):
 rad=float(surface.aperture.r_max);r=np.linspace(0,rad,10);a=np.linspace(0,2*np.pi,60);rr,aa=np.meshgrid(r,a);x=rr*np.cos(aa);y=rr*np.sin(aa);z=np.broadcast_to(np.asarray(surface.geometry.sag(x,y)),x.shape)
 rays=RealRays(x=x.ravel(),y=y.ravel(),z=z.ravel(),L=np.zeros(x.size),M=np.zeros(x.size),N=np.ones(x.size),intensity=np.ones(x.size),wavelength=np.full(x.size,.4));surface.geometry.globalize(rays);return tf(np.column_stack((rays.x,rays.y,rays.z))).reshape(*x.shape,3)
def coordinates(ax,p,**kw):
 p=np.asarray(p);return ax.plot(p[:,2],p[:,1],p[:,0],**kw)
def sheet(ax,s,tf,color,alpha):
 p=mesh(s,tf);ax.plot_surface(p[:,:,2],p[:,:,1],p[:,:,0],color=color,alpha=alpha,linewidth=0,shade=False,antialiased=True)
fig=plt.figure(figsize=(16,10));ax=fig.add_axes([.03,.06,.70,.84],projection='3d');ins=fig.add_axes([.67,.49,.31,.37],projection='3d');colors={'reflected':'#eb6c23','transmitted':'#295cbb'}
for a in (ax,ins):
 for k,v in chains.items():coordinates(a,v['fts'],color=colors[k],lw=2.4,label=('fixed + compensator' if k=='reflected' else 'scan mirror'))
 coordinates(a,(np.array([[0.,0.,0.],[0.,0.,100.]]) if a is ins else np.vstack((np.zeros(3),chains['reflected']['relay']))),color='#128b64',lw=2.4,label='shared output')
 # BS front/rear, compensator, two mirrors; common elements drawn once.
 for model,i,color in [(arms['transmitted'][0],1,'#5382ad'),(arms['transmitted'][0],2,'#5382ad'),(arms['reflected'][0],2,'#9fb8cd'),(arms['reflected'][0],3,'#9fb8cd'),(arms['reflected'][0],4,'#b5b5b5'),(arms['transmitted'][0],3,'#b5b5b5')]:sheet(a,model.surfaces[i],to_p1,color,.52)
for i,c in [(1,'#9b9b9b'),(2,'#b0b0b0'),(3,'#70a1c5'),(4,'#70a1c5'),(5,'#9569ad')]:sheet(ax,o.surfaces[i],lambda x:x,c,.6)
ax.set(xlim=(-120,2400),ylim=(-150,2100),zlim=(-340,250),xlabel='P1 Z (mm)',ylabel='P1 Y (mm)',zlabel='P1 X (mm)');ax.set_box_aspect((2520,2250,590));ax.view_init(elev=24,azim=-64)
ins.set(xlim=(-130,125),ylim=(-100,100),zlim=(-340,250),xlabel='Z (mm)',ylabel='Y (mm)',zlabel='X (mm)');ins.set_box_aspect((255,200,590));ins.view_init(elev=24,azim=-62);ins.set_title('FTS detail: same 3D coordinates',fontsize=10)
# Place numbered labels at actual vertices, with legend as text to avoid overlap.
points={'1':to_p1([0,0,-100]),'2':to_p1([0,0,0]),'3':to_p1([200,0,0]),'4':to_p1([0,0,200]),'5':np.zeros(3),'6':np.asarray(tr[0]['xyz_mm']),'7':np.asarray(tr[1]['xyz_mm']),'8':np.asarray(tr[2]['xyz_mm']),'9':np.asarray(tr[4]['xyz_mm'])}
for i,p in points.items():
 ax.scatter([p[2]],[p[1]],[p[0]],color='black',s=13,depthshade=False);ax.text(p[2],p[1],p[0],i,fontsize=9,color='black',weight='bold')
 if i in ('1','2','3','4','5'):
  ins.scatter([p[2]],[p[1]],[p[0]],color='black',s=10,depthshade=False);ins.text(p[2],p[1],p[0],i,fontsize=9,weight='bold')
fig.text(.72,.37,'1  P0 entrance\n2  Shared 45° beamsplitter\n3  Fixed mirror + compensator\n4  Scanning mirror\n5  P1 virtual reference plane\n6  Spherical mirror, R = −4000 mm\n7  Fold mirror, diameter 40 mm\n8  Fixed corrector plate\n9  Five-core receiving plane',fontsize=10,linespacing=1.55,va='top')
core=fig.add_axes([.10,.075,.20,.14]);cent=np.array(m['fixed_fiber_centers_mm']);
for i,c in enumerate(cent):core.add_patch(Circle(c,.1,fill=False,lw=1.1,color='#70448b'));core.text(c[0],c[1],str(i),ha='center',va='center',fontsize=8)
core.set(xlim=(cent[0,0]-.42,cent[0,0]+.42),ylim=(-.42,.42),xlabel='local x (mm)',ylabel='local y (mm)',title='9: fixed cores (annotation)');core.set_aspect('equal');core.tick_params(labelsize=7);core.grid(alpha=.2)
fig.text(.05,.015,'Optiland 0.6.2 traced rays and sag/coordinate surface meshes; 400 nm nominal chief ray. P1 axes: (+Z, +Y, −X) of FTS frame.\nColors distinguish arms and common path. P1 and five cores are references / annotations; surfaces shown at nominal diameter; no beam-clearance claim.',fontsize=9)
ax.legend(loc='upper left',fontsize=9);fig.suptitle('Continuous 3D optical layout: P0 → shared Michelson → folded relay → five fibers',fontsize=15)
fig.savefig(O/'continuous_optical_path_3d.png',dpi=180);fig.savefig(O/'continuous_optical_path_3d.pdf');fig.savefig(O/'continuous_optical_path_3d.svg');plt.close(fig)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[R/'unified_geometry_02/geometry.json',R/'folded_layout_02/layout.json',R/'folded_plate_mapping_02/mapping.json',D/'field_400.000000.json',Path(__file__),ROOT/'work/02_analysis_code/michelson_5roi_20261124_v1/vector_fts_transfer_multi_v2.py'];report={'scope':'One continuous 3D view made from Optiland RealRays traces and Optiland surface sag transformed by surface.geometry.globalize; two real sequential arms propagate through shared relay. Labels and fiber references are annotations; chief rays only, not wave or clearance simulation.','distribution_version':version('optiland'),'module_version':getattr(optiland,'__version__','unknown'),'fts_p1_offset_mm':{'reflected':refp.tolist(),'transmitted':transp.tolist()},'p1_direction_difference':float(np.linalg.norm(d0-d1)),'relay_saved_geometry_error_mm':err,'continuous_chain_vs_relay_max_error_mm':chainerr,'chains_p1_frame_mm':{k:{q:w.tolist() for q,w in v.items()} for k,v in chains.items()},'inputs':{str(x.relative_to(ROOT)).replace(chr(92),'/'):sha(x) for x in inputs},'outputs':{x.name:sha(x) for x in O.iterdir() if x.is_file()}}
(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({'P1_error':float(np.linalg.norm(refp-transp)),'chain_errors':chainerr,'saved_error_mm':max(err)},indent=2))
