from pathlib import Path
import importlib.util,sys,json
import numpy as np
import plotly.graph_objects as go
from scipy.spatial import ConvexHull
ROOT=Path.cwd();B=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor';F=B/'figures'
sp=importlib.util.spec_from_file_location('route_c_engine_v15',B/'route_c_engine_v15.py');E=importlib.util.module_from_spec(sp);sys.modules[sp.name]=E;sp.loader.exec_module(E);ctx=E.context(200.,camera_fold=True);fig=go.Figure()
def quad(c,u,v,hu,hv):
 c=np.asarray(c);u=np.asarray(u);v=np.asarray(v);return np.array([c-hu*u-hv*v,c+hu*u-hv*v,c+hu*u+hv*v,c-hu*u+hv*v])
def draw(name,q,color,opacity=.35):
 fig.add_trace(go.Mesh3d(x=q[:,0],y=q[:,1],z=q[:,2],i=[0,0],j=[1,2],k=[2,3],color=color,opacity=opacity,name=name,hovertemplate=name+'<extra></extra>'))
def surf(name,X,Y,Z,color,opacity=.3):
 fig.add_trace(go.Surface(x=X,y=Y,z=Z,showscale=False,opacity=opacity,colorscale=[[0,color],[1,color]],name=name,showlegend=True,hovertemplate=name+'<extra></extra>'))
# Entrance paraboloid patch.
xx,yy=np.meshgrid(np.linspace(ctx['off']-12.5,ctx['off']+12.5,16),np.linspace(-12.5,12.5,16));zz=(xx**2+yy**2)/(4*ctx['f']);xyz=ctx['vertex'][None,None,:]+xx[:,:,None]*ctx['B'][:,0]+yy[:,:,None]*ctx['B'][:,1]+zz[:,:,None]*ctx['B'][:,2];mask=(xx-ctx['off'])**2+yy**2<=12.5**2
surf('Entrance OAP segment',np.where(mask,xyz[:,:,0],np.nan),np.where(mask,xyz[:,:,1],np.nan),np.where(mask,xyz[:,:,2],np.nan),'#4c78a8',.3)
# Echelle.
RG=ctx['H'].T@ctx['F']['R'];draw('Echelle 50×40 mm',quad([0,0,0],RG[:,0],RG[:,1],25,20),'#f2cf5b',.35)
# CaF2 prism two face hull.
verts=[]
for n,c,_ in ctx['faces']:
 u,v,_,_=E.PR.face_frame(E.unit(n),ctx['F']['main'],ctx['H'])
 for a in (-25.,25.):
  for b in (-20.,20.):verts.append(np.asarray(c)+a*u+b*v)
verts=np.asarray(verts);h=ConvexHull(verts)
fig.add_trace(go.Mesh3d(x=verts[:,0],y=verts[:,1],z=verts[:,2],i=h.simplices[:,0],j=h.simplices[:,1],k=h.simplices[:,2],color='#72b7b2',opacity=.14,name='CaF2 prism body hull',showlegend=True))
for n,c,_ in ctx['faces']:
 u,v,_,_=E.PR.face_frame(E.unit(n),ctx['F']['main'],ctx['H']);q=quad(c,u,v,25,20);q=np.vstack([q,q[0]])
 fig.add_trace(go.Scatter3d(x=q[:,0],y=q[:,1],z=q[:,2],mode='lines',line=dict(color='#177e89',width=4),name='Prism 50×40 face',showlegend=False))
# Camera OAP paraboloid segment, local conic sag.
cam=ctx['camera'];x,y=np.meshgrid(np.linspace(16,84,18),np.linspace(-34,34,16));z=-(x*x+y*y)/1800;vtx=np.asarray(cam['vertex_design_mm']);xyz=vtx[None,None,:]+x[:,:,None]*np.asarray(cam['ex'])+y[:,:,None]*np.asarray(cam['ey'])+z[:,:,None]*np.asarray(cam['axis']);surf('Camera OAP Ø68 segment',xyz[:,:,0],xyz[:,:,1],xyz[:,:,2],'#e45756',.3)
# Fold mirror front; exact frame used by ray engine.
fd=ctx['camera_fold'];n=E.unit(fd['normal_design']);r=np.array([1.,0.,0.]) if abs(n[0])<.8 else np.array([0.,1.,0.]);u0=E.unit(np.cross(r,n));v0=E.unit(np.cross(n,u0));a=np.deg2rad(fd['aperture_rotation_deg']);fu=np.cos(a)*u0+np.sin(a)*v0;fv=-np.sin(a)*u0+np.cos(a)*v0;draw('Fold mirror front 150×150 mm; blocker',quad(fd['center_design_mm'],fu,fv,75,75),'#e45756',.55)
D=ctx['detector'];draw('CCD 24.192×80.001 mm',quad(D['center_design_mm'],D['main_axis_design'],D['cross_axis_design'],12.096,40.0005),'#54a6b8',.28)
# Exact witness: m44 node0 fiber1 ray0.
raw=B/'raw/fullband_camera_fold_v2/route_c_routec_fullband_camera_fold_v2_m044_588.241733770nm_v2.npz';overlay=B/'raw/fold_occlusion_overlay_v2/fold_overlay_m044_node00_v2.npz'
with np.load(raw,allow_pickle=False) as z:
 p=z['position_design_mm'][0];source=z['source_position_output_design_mm'][0]
with np.load(overlay,allow_pickle=False) as z:
 t=float(z['thin_surface_t_by_segment'][0,3]);uv=z['thin_surface_uv_by_segment'][0,3]
hit=p[3]+t*(p[4]-p[3]);actual=np.vstack([source,p[0],p[1],p[2],p[3],hit]);counter=np.vstack([hit,p[4],p[5],p[6]])
fig.add_trace(go.Scatter3d(x=actual[:,0],y=actual[:,1],z=actual[:,2],mode='lines+markers',line=dict(color='#b2182b',width=7),marker=dict(size=3,color='#b2182b'),name='Ray to first mirror hit'))
fig.add_trace(go.Scatter3d(x=counter[:,0],y=counter[:,1],z=counter[:,2],mode='lines',line=dict(color='#444',width=4,dash='dash'),name='Counterfactual continuation (blocked)'))
fig.add_trace(go.Scatter3d(x=[hit[0]],y=[hit[1]],z=[hit[2]],mode='markers+text',marker=dict(size=8,color='#ff7f0e',symbol='x'),text=[f'Front hit: u={uv[0]:.3f}, v={uv[1]:.3f} mm'],textposition='top center',name='Blocking witness'))
fig.update_layout(title='Route C native candidate: 150 mm fold mirror intercepts prism-exit → camera-OAP path',scene=dict(xaxis_title='Design X (mm)',yaxis_title='Design Y (mm)',zaxis_title='Design Z (mm)',aspectmode='data'),width=1100,height=850,margin=dict(l=0,r=0,b=0,t=65),legend=dict(itemsizing='constant'))
fig.write_html(F/'route_c_camera_fold_obstruction_3d_v1.html',include_plotlyjs=True,full_html=True)
print('html created')
