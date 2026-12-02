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
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'goal1_optiland_native_final_04'
if O.exists():raise FileExistsError(O)
g=json.loads((R/'unified_geometry_02/geometry.json').read_text());f=json.loads((R/'folded_layout_02/layout.json').read_text());m=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text());meta=json.loads((D/'field_400.000000.json').read_text());glass=materials.IdealMaterial(n=meta['medium_index']);ang=np.pi/4;normal=np.array([-np.sin(ang),0,np.cos(ang)]);back=3*normal;cf=np.array([100.,0,0]);cb=cf-3*normal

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
O.mkdir();arms={k:arm(k) for k in ('reflected','transmitted')};fig,axes=plt.subplots(1,2,figsize=(12,6))
for ax,(kind,(model,trace)) in zip(axes,arms.items()):
 model.draw(ax=ax,num_rays=5,projection='XZ',xlim=(-120,220),ylim=(-130,220),title=('Reflected / compensator arm' if kind=='reflected' else 'Transmitted / scan arm'))
 for label,xy,offset in [('P0',(-100,0),(-10,-17)),('P1',(.9575,-100),(5,-16)),('BS 45°',(0,0),(5,9)),('Fixed mirror',(0,200),(6,7)),('Scan mirror',(200,0),(-65,7))]:
  if (kind=='reflected' and label=='Scan mirror') or (kind=='transmitted' and label=='Fixed mirror'):continue
  ax.annotate(label,xy,xytext=offset,textcoords='offset points',fontsize=8,color='black')
 if kind=='reflected':ax.annotate('3mm compensator',(0,100),xytext=(5,6),textcoords='offset points',fontsize=8)
fig.suptitle('Optiland native traces: two sequential arms share the same BS and P1',fontsize=11);fig.tight_layout();fig.savefig(O/'fts_native_2d.png',dpi=180);fig.savefig(O/'fts_native_2d.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,8));o.draw(ax=ax,num_rays=5,projection='YZ',xlim=(-100,2400),ylim=(-130,2150),title='Optiland native trace: final 0.5° folded relay (P1 frame)')
for label,xy,off in [('P1',(0,0),(5,16)),('Spherical mirror R=-4000',(g['mirror_z_from_p1_mm'],0),(-110,12)),('40mm fold mirror',(F[2],F[1]),(9,12)),('Corrector plate',(front[2],front[1]),(12,10)),('Fiber plane',(fiber[2],fiber[1]),(10,-5))]:ax.annotate(label,xy,xytext=off,textcoords='offset points',fontsize=8,arrowprops=dict(arrowstyle='->',lw=.6))
ax.text(.50,.98,'5 cores are shown in separate local inset; ray bundle is illustrative.',transform=ax.transAxes,fontsize=8,va='top',bbox=dict(facecolor='white',alpha=.8,edgecolor='none'));fig.tight_layout();fig.savefig(O/'relay_native_2d.png',dpi=180);fig.savefig(O/'relay_native_2d.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(6,6));cent=np.array(m['fixed_fiber_centers_mm']);
for i,c in enumerate(cent):ax.add_patch(Circle(c,.1,fill=False,lw=1.5));ax.text(c[0],c[1],str(i),ha='center',va='center')
ax.set(xlim=(cent[0,0]-.42,cent[0,0]+.42),ylim=(-.42,.42),xlabel='fiber local x (mm)',ylabel='fiber local y (mm)',title='Fixed cores (overlay; not an Optiland surface trace)');ax.set_aspect('equal');ax.grid(alpha=.25);fig.tight_layout();fig.savefig(O/'fiber_array_overlay.png',dpi=180);fig.savefig(O/'fiber_array_overlay.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(7,6));o.draw(ax=ax,num_rays=5,projection='XY',xlim=(F[0]-60,F[0]+60),ylim=(460,550),title='Optiland native trace: corrector local view');from optiland.visualization.system.surface import Surface2D
for si in (3,4):Surface2D(o.surfaces[si],50.).plot(ax,projection='XY')
ax.annotate('Front / rear: 5.982 mm thick',(front[0],front[1]),xytext=(7,12),textcoords='offset points',fontsize=9,arrowprops=dict(arrowstyle='->',lw=.7));fig.tight_layout();fig.savefig(O/'corrector_native_detail.png',dpi=180);fig.savefig(O/'corrector_native_detail.svg');plt.close(fig)
r={'scope':'Native Optiland 2D optic.draw for two explicit sequential FTS arms and final folded relay; component text and fiber circles are annotations. Relay chief-ray points independently checked against stage1 saved geometry. Illustrative ray bundles and geometric surfaces, not coherent wavefront, housing, ghost, or fiber propagation.','optiland_distribution_version':version('optiland'),'optiland_module_version':getattr(optiland,'__version__','unknown'),'wavelength_nm':400,'p1_fts_mm':[-100,0,.9575412395817],'p1_frame_axes':['FTS +Z','FTS +Y','FTS -X'],'relay_surface_errors_mm':err,'relay_trace':tr,'fts_arm_traces':{k:v[1] for k,v in arms.items()},'files':['fts_native_2d.png','fts_native_2d.svg','relay_native_2d.png','relay_native_2d.svg','corrector_native_detail.png','corrector_native_detail.svg','fiber_array_overlay.png','fiber_array_overlay.svg']};(O/'trace_report.json').write_text(json.dumps(r,indent=2));print(json.dumps({'relay_errors_mm':err,'versions':[version('optiland'),getattr(optiland,'__version__','unknown')]},indent=2))
