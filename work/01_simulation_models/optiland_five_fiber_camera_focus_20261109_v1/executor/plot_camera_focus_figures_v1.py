from pathlib import Path
import json,sys,importlib.util,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor';CP=OUT/'checkpoints';RAW=OUT/'raw'
spec=importlib.util.spec_from_file_location('screen',OUT/'run_camera_focus_screen_v5.py');screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
P,Dp,mat,F,intervals,cfg,faces=screen.build_inputs();D=json.loads((OUT/'actual_config_oap_tilt_m1_v2.json').read_text(encoding='utf8'))['detector'];cam=json.loads((OUT/'actual_config_oap_tilt_m1_v2.json').read_text(encoding='utf8'))['camera'];z=np.load(RAW/'oap_tilt_m1_fullband_centered_ccd_reprojected_v1.npz');m=z['order'];li=z['lambda_index'];fid=z['fiber_id'];uv=z['ccd_uv_mm'];
# 2D 88-order sampled ray-track figure.
fig,ax=plt.subplots(figsize=(12,9),dpi=180);cmap=plt.get_cmap('turbo');norm=plt.Normalize(44,131)
for order in np.unique(m):
 q=m==order;ax.scatter(uv[q,0],uv[q,1],s=.35,c=np.full(q.sum(),order),cmap=cmap,norm=norm,alpha=.22,rasterized=True)
 # sampled track center label at mean of this order's point cloud
 center=np.mean(uv[q],axis=0);ax.text(center[0],center[1],str(int(order)),fontsize=5,color='black',alpha=.65)
pix=D['pixel_um']/1000;nx,ny=D['pixels'];ax.add_patch(plt.Rectangle((-nx*pix/2,-ny*pix/2),nx*pix,ny*pix,fill=False,edgecolor='black',linewidth=1.4,label=f"physical CCD {nx}×{ny}"));ax.set_aspect('equal');ax.set_xlim(-nx*pix/2,nx*pix/2);ax.set_ylim(-ny*pix/2,ny*pix/2);ax.set_xlabel('CCD main coordinate (mm)');ax.set_ylabel('CCD cross coordinate (mm)');ax.set_title('450 mm OAP, 50 mm off axis, 350 mm prism spacing, OAP rotated −1°\n88 orders × 3 wavelengths/order × 5 fiber centers × 96 pupil samples');cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,pad=.02);cb.set_label('Echelle order');ax.grid(alpha=.18);fig.tight_layout();fig.savefig(OUT/'figures'/'camera_focal_plane_88order_sparse_v1.png');plt.close(fig)
# 3D native surface-hit paths and finite component planes.
raw=np.load(RAW/'oap_tilt_-1deg_fullband_native_ccd_v2.npz');pos=raw['position_design_mm'];direction=raw['direction_design'];orders=raw['order'];lidx=raw['lambda_index'];fib=raw['fiber_id'];puid=raw['pupil_id'];
fig=plt.figure(figsize=(12,9),dpi=170);ax=fig.add_subplot(111,projection='3d');colors={44:'#2563eb',66:'#dc2626',131:'#059669'}
for order in colors:
 q=np.where((orders==order)&(lidx==1)&(fib==3)&(puid==0))[0][0];pts=pos[q].copy();p=pts[-2];d=direction[q,-2];n=np.asarray(D['normal_design']);t=np.dot(np.asarray(D['center_design_mm'])-p,n)/np.dot(d,n);pts[-1]=p+t*d;ax.plot(pts[:,0],pts[:,1],pts[:,2],'-o',lw=2,ms=3,color=colors[order],label=f'm={order}, λ={raw["wavelength_nm"][q]:.3f} nm')
# CaF2 finite clear-aperture planes
for i,(h,c,entry) in enumerate(faces):
 fu,fv,_,_=screen.cm.upstream.face_frame(screen.unit(h),F['main'],F['H']);poly=np.array([c-25*fu-20*fv,c+25*fu-20*fv,c+25*fu+20*fv,c-25*fu+20*fv]);ax.add_collection3d(Poly3DCollection([poly],facecolors='#60a5fa',edgecolors='#1d4ed8',alpha=.22,label='CaF2 prism faces' if i==0 else None))
# OAP offset circular aperture mesh.
axis=screen.unit(cam['axis']);ex=screen.unit(cam['ex']);ey=screen.unit(cam['ey']);vertex=np.asarray(cam['vertex_design_mm']);R=float(cam['radius_mm']);rr=np.linspace(0,34,12);aa=np.linspace(0,2*np.pi,48);RR,AA=np.meshgrid(rr,aa);xx=cam['offset_mm']+RR*np.cos(AA);yy=RR*np.sin(AA);zz=(xx**2+yy**2)/(2*R);XYZ=vertex[None,None,:]+xx[:,:,None]*ex+yy[:,:,None]*ey+zz[:,:,None]*axis;ax.plot_surface(XYZ[:,:,0],XYZ[:,:,1],XYZ[:,:,2],color='#9ca3af',alpha=.38,linewidth=0)
# Finite rectangular CCD surface.
center=np.asarray(D['center_design_mm']);u=screen.unit(D['main_axis_design']);v=screen.unit(D['cross_axis_design']);hx=nx*pix/2;hy=ny*pix/2;corn=np.array([center-hx*u-hy*v,center+hx*u-hy*v,center+hx*u+hy*v,center-hx*u+hy*v]);ax.add_collection3d(Poly3DCollection([corn],facecolors='#fbbf24',edgecolors='#b45309',alpha=.17,label=f'CCD {nx}×{ny}'))
# Echelle/grating sample intersections.
for order in colors:
 q=np.where((orders==order)&(lidx==1)&(fib==3)&(puid==0))[0][0];g=pos[q,1];ax.scatter(*g,color=colors[order],s=20,marker='s')
ax.set_xlabel('Design X (mm)');ax.set_ylabel('Design Y (mm)');ax.set_zlabel('Design Z (mm)');ax.set_title('Native ray paths: echelle → CaF₂ prism → tilted OAP → centered rectangular CCD');ax.legend(loc='upper left',fontsize=8);ax.set_box_aspect((1,1,1));fig.tight_layout();fig.savefig(OUT/'figures'/'native_camera_3d_paths_v1.png');plt.close(fig)
print('saved',OUT/'figures'/'camera_focal_plane_88order_sparse_v1.png',OUT/'figures'/'native_camera_3d_paths_v1.png')
