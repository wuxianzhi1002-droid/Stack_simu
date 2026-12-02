import json
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a'
M=json.loads((BASE/'models/double40_order090_model_v2.json').read_text()); A=np.load(BASE/'raw/double40_m066_native_v2.npz')
H=np.array(json.loads((ROOT/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/model_coordinate_mapping.json').read_text())['optiland_to_design_rotation'])
S=M['surface_group']['surfaces']; O=Path(__file__).resolve().parent; F=go.Figure()
def g(i): return S[i]['geometry']
def pt(i,x,y,z=0):
 c=g(i)['cs']; R=Rotation.from_euler('xyz',[c['rx'],c['ry'],c['rz']]).as_matrix(); return np.array([x,y,z])@R.T+np.array([c['x'],c['y'],c['z']])
def rect(i,x0,x1,y0,y1,col,name,op):
 P=[pt(i,x0,y0),pt(i,x1,y0),pt(i,x1,y1),pt(i,x0,y1)]; F.add_trace(go.Mesh3d(x=[p[0] for p in P],y=[p[1] for p in P],z=[p[2] for p in P],i=[0,0],j=[1,2],k=[2,3],color=col,opacity=op,name=name))
rect(1,-25,25,-20,20,'#c99a3b','Echelle grating',.55)
for a,b,name,col in [(2,3,'Prism 1 CaF2 apex 55 deg','#56b8db'),(4,5,'Prism 2 CaF2 apex 40 deg','#82c875')]:
 uv=[(-25,-20),(25,-20),(25,20),(-25,20)]; P=[pt(a,x,y) for x,y in uv]+[pt(b,x,y) for x,y in uv]; I=[];J=[];K=[]
 for q in [0,4]: I += [q,q]; J += [q+1,q+2]; K += [q+2,q+3]
 for q in range(4): r=(q+1)%4; I += [q,q]; J += [r,r+4]; K += [r+4,q+4]
 F.add_trace(go.Mesh3d(x=[p[0] for p in P],y=[p[1] for p in P],z=[p[2] for p in P],i=I,j=J,k=K,color=col,opacity=.38,name=name))
# OAP approximate clear-aperture patch
q=g(6); u=np.linspace(1,69,40); v=np.linspace(-34,34,40); U,V=np.meshgrid(u,v); mask=(U-35)**2+V**2<=34**2; R=q['radius']; K=q['conic']; rr=U**2+V**2; Z=rr/(R*(1+np.sqrt(np.maximum(1-(1+K)*rr/R**2,0)))); c=q['cs']; Rot=Rotation.from_euler('xyz',[c['rx'],c['ry'],c['rz']]).as_matrix(); P=np.stack((U,V,Z),axis=-1)@Rot.T+np.array([c['x'],c['y'],c['z']]); F.add_trace(go.Surface(x=np.where(mask,P[:,:,0],np.nan),y=np.where(mask,P[:,:,1],np.nan),z=np.where(mask,P[:,:,2],np.nan),colorscale=[[0,'#aab5c0'],[1,'#e7edf2']],opacity=.8,showscale=False,name='OAP camera mirror'))
rect(7,-27.648,27.648,-27.648,27.648,'#e66b62','CCD 4096x4096 13.5um',.28)
ix=int(np.flatnonzero(A['ray_id']==99046)[0]); P=A['stage_position_design_mm'][ix]@H; ok=A['stage_alive'][ix]; P=P[ok]; wave=float(A['ray_wavelength_nm'][ix]); F.add_trace(go.Scatter3d(x=P[:,0],y=P[:,1],z=P[:,2],mode='lines+markers',line=dict(color='#ff1744',width=7),marker=dict(size=3),name=f'Saved central-fiber sample {wave:.3f} nm, order 66'))
z=np.linspace(-520,-20,60)
for x,y in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]: F.add_trace(go.Scatter3d(x=np.full_like(z,x),y=np.full_like(z,y),z=z,mode='lines',line=dict(color='#2595e8',width=3),name='Schematic collimated input' if (x,y)==(0,0) else None,showlegend=(x,y)==(0,0)))
F.add_trace(go.Scatter3d(x=[0],y=[0],z=[-520],mode='markers+text',marker=dict(size=7,color='blue'),text=['Single center fiber (schematic)'],textposition='top center',name='Fiber input'))
F.add_trace(go.Scatter3d(x=[-18,18,18,-18,-18],y=[-18,-18,18,18,-18],z=[-300]*5,mode='lines',line=dict(color='blue',width=5),name='Collimator (schematic)'))
F.update_layout(title='Optiland double-prism candidate | interactive 3D',scene=dict(xaxis_title='Local X mm',yaxis_title='Local Y mm',zaxis_title='Local Z mm',aspectmode='data'),annotations=[dict(text='Saved Optiland geometry and one saved ray. Fiber and collimator are schematic. Structural view only; not full-band qualification.',xref='paper',yref='paper',x=.01,y=.01,showarrow=False,bgcolor='white')])
F.write_html(O/'optiland_double_prism_structure_interactive.html',include_plotlyjs=True,full_html=True)
(O/'REPRODUCE.md').write_text('''Run from repository root:\n\n    & work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_double_prism_structure_20261112_v1/executor/draw_optiland_structure_v1.py\n\nRenders the saved double40 Optiland model JSON and saved m=66 ray NPZ using the coordinate mapping JSON. No ray tracing is rerun. Fiber/collimator are schematic additions; red line is one saved center-fiber sampled ray. This candidate is distinct from Stage4 frozen model, which has one CaF2 prism body.\n''',encoding='utf-8')
print('interactive HTML written')