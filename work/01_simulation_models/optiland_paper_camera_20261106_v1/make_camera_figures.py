from __future__ import annotations
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
font_path=Path('C:/Windows/Fonts/msyh.ttc')
if font_path.is_file():
    font_manager.fontManager.addfont(str(font_path));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(font_path)).get_name()
import plotly.graph_objects as go
from plotly.subplots import make_subplots
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.path.insert(0,str(OUT));import build_camera_model as base
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'));import build_prism_model as upstream

def convex_hull(points):
    from scipy.spatial import ConvexHull
    p=np.asarray(points,float);return p[ConvexHull(p).vertices]
def swept_cross_interval(clouds,order,xcoord):
    ys=[]
    for j in range(16):
        poly=convex_hull(np.vstack([clouds[(order,j)],clouds[(order,j+1)]]))
        for a,b in zip(poly,np.roll(poly,-1,axis=0)):
            dx=b[0]-a[0]
            if abs(dx)<1e-14:
                if abs(xcoord-a[0])<1e-9:ys.extend([a[1],b[1]])
                continue
            t=(xcoord-a[0])/dx
            if -1e-10<=t<=1+1e-10:ys.append(a[1]+t*(b[1]-a[1]))
    if not ys:return None
    return float(min(ys)),float(max(ys))

def main():
    P,Dp,material,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,Dp);c1,c2,n400,_=upstream.prism_pose(P,F,material);D=base.candidate_detector();cam=base.camera_design(Dp,F,c2,D);z=np.load(OUT/'raw_native_face_traces_v2.npz',allow_pickle=False);pos=z['positions_optiland_global'];meta=z['order_wavelength_metadata'];H=z['optiland_to_design_rotation'];center=np.asarray(D['center_design_mm']);ma=base.unit(D['main_axis_design']);cr=base.unit(D['cross_axis_design'])
    clouds={};md={}
    for i,(m,j,lam) in enumerate(meta):
        design=(H@pos[i,:,-1,:].T).T;delta=design-center;xy=np.column_stack([delta@ma,delta@cr]);clouds[(int(m),int(j))]=xy;md[(int(m),int(j))]=float(lam)
    # Actual sequence surfaces and representative native ray paths.
    fig=make_subplots(rows=1,cols=2,specs=[[{'type':'scene'},{'type':'xy'}]],column_widths=[.57,.43],horizontal_spacing=.06,subplot_titles=['原生 Optiland 三维光路与元件','固定 CCD 面上的全带离散谱轨迹'])
    # Grating local rectangle in the checked input frame.
    H=np.asarray(F['H']);R=np.asarray(F['R']);grlocal=np.array([[-25,-20,0],[25,-20,0],[25,20,0],[-25,20,0]],float);gr=(H@R@grlocal.T).T
    fig.add_trace(go.Mesh3d(x=gr[:,0],y=gr[:,1],z=gr[:,2],i=[0,0],j=[1,2],k=[2,3],color='#73777d',opacity=.45,name='反射阶梯光栅 50×40 mm'),row=1,col=1)
    for label,norm,c,color in [('CaF₂ 入射面',F['h1'],c1,'#42a889'),('CaF₂ 出射面',F['h2'],c2,'#8d79b8')]:
        u,v,_,_=upstream.face_frame(norm,F['main'],H);poly=np.array([c-25*u-20*v,c+25*u-20*v,c+25*u+20*v,c-25*u+20*v]);fig.add_trace(go.Mesh3d(x=poly[:,0],y=poly[:,1],z=poly[:,2],i=[0,0],j=[1,2],k=[2,3],color=color,opacity=.22,name=label+'（50×40 mm）'),row=1,col=1)
    # OAP clear segment follows the actual parent conic sag, not a flat illustration.
    Q=np.column_stack([cam['ex'],cam['ey'],cam['axis']]);ang=np.linspace(0,2*np.pi,65);rad=np.linspace(0,34,12);verts=[]
    for r in rad:
        for a in ang:
            x=35+r*np.cos(a);y=r*np.sin(a);zz=(x*x+y*y)/(2*cam['radius_mm']);verts.append(cam['vertex_design_mm']+Q@np.array([x,y,zz]))
    verts=np.asarray(verts);ii=[];jj=[];kk=[]
    for ri in range(len(rad)-1):
        for ai in range(len(ang)-1):
            a=ri*len(ang)+ai;b=a+1;c=a+len(ang);d=c+1;ii.extend([a,a]);jj.extend([b,c]);kk.extend([d,d])
    fig.add_trace(go.Mesh3d(x=verts[:,0],y=verts[:,1],z=verts[:,2],i=ii,j=jj,k=kk,color='#90989f',opacity=.48,name='离轴抛物面镜 k=−1，Ø68 mm'),row=1,col=1)
    # Physical CCD plane outline.
    h=D['active_side_mm']/2;corners=np.array([center-h*ma-h*cr,center+h*ma-h*cr,center+h*ma+h*cr,center-h*ma+h*cr]);fig.add_trace(go.Mesh3d(x=corners[:,0],y=corners[:,1],z=corners[:,2],i=[0,0],j=[1,2],k=[2,3],color='#84b6d9',opacity=.22,name='固定 CCD 2048²，13.5 µm'),row=1,col=1)
    # Representative paths include every native sequential surface: source, grating, both prism faces, mirror, CCD.
    colors={44:'#1368a8',45:'#e37424'}
    for order in (44,45):
        case=next(i for i,(m,j,lam) in enumerate(meta) if int(m)==order and int(j)==0);rays=pos[case]
        for rid in (0,1,4,8,16,24,31,49,74,99,124):
            xyz=(H@rays[rid].T).T
            fig.add_trace(go.Scatter3d(x=xyz[:,0],y=xyz[:,1],z=xyz[:,2],mode='lines+markers',line=dict(color=colors[order],width=3),marker=dict(size=1.5),name=f'm={order}，λ={md[(order,0)]:.3f} nm',legendgroup=f'path{order}',showlegend=rid==0,hovertemplate=f'm={order}<br>λ={md[(order,0)]:.3f} nm<br>X=%{{x:.2f}} Y=%{{y:.2f}} Z=%{{z:.2f}} mm<extra></extra>'),row=1,col=1)
    # Full 200-600 nm 2D sampled spectral spots, color-coded by assigned echelle order.
    allx=[];ally=[];allm=[];alllam=[]
    for order in range(44,132):
        for j in range(17):
            xy=clouds[(order,j)];allx.extend(xy[:,0]);ally.extend(xy[:,1]);allm.extend([order]*len(xy));alllam.extend([md[(order,j)]]*len(xy))
    fig.add_trace(go.Scattergl(x=allx,y=ally,mode='markers',marker=dict(size=2,color=allm,colorscale='Turbo',cmin=44,cmax=131,colorbar=dict(title='级次 m',x=1.02),opacity=.45),customdata=np.column_stack([allm,alllam]),name='17 波长节点 × 有限狭缝/瞳光线',hovertemplate='级次 m=%{customdata[0]}<br>波长=%{customdata[1]:.4f} nm<br>X=%{x:.4f} mm<br>Y=%{y:.4f} mm<extra></extra>'),row=1,col=2)
    # Active detector outline in detector coordinates.
    side=D['active_side_mm']/2;fig.add_trace(go.Scatter(x=[-side,side,side,-side,-side],y=[-side,-side,side,side,-side],mode='lines',line=dict(color='black',width=1.5),name='CCD 有效面 27.648 mm'),row=1,col=2)
    fig.update_xaxes(title_text='CCD 主色散方向 (mm)',row=1,col=2);fig.update_yaxes(title_text='CCD 交叉色散方向 (mm)',row=1,col=2,scaleanchor='x',scaleratio=1)
    fig.update_layout(title='阶梯光栅 + CaF₂ 交叉色散棱镜 + 离轴抛物面镜 + 固定 CCD',height=850,scene=dict(xaxis_title='Design X (mm)',yaxis_title='Design Y (mm)',zaxis_title='Design Z (mm)',aspectmode='data'),margin=dict(l=5,r=80,t=80,b=15),legend=dict(itemsizing='constant'))
    fig.write_html(OUT/'camera_stage_interactive_final.html',include_plotlyjs=True,full_html=True,auto_open=False,config={'responsive':True,'displaylogo':False,'scrollZoom':True})
    # Local adjacent order 44/45 detail with the actual common-column swept-envelope section.
    xworst=float(json.loads((OUT/'camera_local_sweep_final.json').read_text(encoding='utf-8'))['worst_pair']['worst_main_mm'])
    iy44=swept_cross_interval(clouds,44,xworst);iy45=swept_cross_interval(clouds,45,xworst)
    if iy44 is None or iy45 is None:raise RuntimeError('No local swept-envelope section at the worst CCD column')
    figz=go.Figure()
    for order,color in [(44,'#1368a8'),(45,'#e37424')]:
        for j in range(17):
            xy=clouds[(order,j)];figz.add_trace(go.Scattergl(x=xy[:,0],y=xy[:,1],mode='markers',marker=dict(size=3,color=color,opacity=.38),name=f'm={order}, λ={md[(order,j)]:.3f} nm',legendgroup=str(order),showlegend=j==8,customdata=np.full((len(xy),1),md[(order,j)]),hovertemplate=f'm={order}<br>λ=%{{customdata[0]:.4f}} nm<br>X=%{{x:.5f}} mm<br>Y=%{{y:.5f}} mm<extra></extra>'))
    figz.add_trace(go.Scatter(x=[xworst,xworst],y=[iy45[1],iy44[0]],mode='lines+markers',line=dict(color='black',width=3),marker=dict(size=6),name='共同 CCD 列的间隙截面',hovertemplate=f'X={xworst:.5f} mm<br>几何净距约 {1000*(iy44[0]-iy45[1]):.1f} µm<extra></extra>'))
    figz.add_shape(type='line',x0=xworst,x1=xworst,y0=11.42,y1=11.9,line=dict(color='black',dash='dash',width=1))
    figz.add_shape(type='rect',x0=4.51,x1=4.5235,y0=11.44,y1=11.4535,line=dict(color='#7b3294',width=2),fillcolor='rgba(123,50,148,0.25)')
    figz.add_annotation(x=4.51675,y=11.46,text='13.5 µm × 13.5 µm 像元',showarrow=False,font=dict(color='#7b3294',size=11))
    figz.add_annotation(x=xworst+.015,y=(iy45[1]+iy44[0])/2,text=f'净距 ≈ {1000*(iy44[0]-iy45[1]):.1f} µm',showarrow=False,font=dict(color='black',size=11))
    figz.update_layout(title='最不利谱级局部：m=44/45（17 λ 节点/级，25 瞳点，20×30 µm 狭缝）',xaxis_title='CCD 主色散坐标 (mm)',yaxis_title='CCD 交叉色散坐标 (mm)',xaxis=dict(range=[3.95,4.65]),yaxis=dict(range=[11.42,11.9],scaleanchor='x',scaleratio=1),height=700,legend=dict(title='级次与包络截面'))
    figz.write_html(OUT/'camera_worst_pair_zoom_interactive.html',include_plotlyjs=True,full_html=True,auto_open=False,config={'responsive':True,'displaylogo':False,'scrollZoom':True})
    # Static PNGs for quick review.
    colors_np=plt.cm.turbo(np.linspace(0,1,88));fig,ax=plt.subplots(figsize=(9,8))
    for idx,order in enumerate(range(44,132)):
        x=[];y=[]
        for j in range(17):
            xy=clouds[(order,j)];x.append(np.mean(xy[:,0]));y.append(np.mean(xy[:,1]))
        ax.plot(x,y,color=colors_np[idx],lw=.7,alpha=.8)
    ax.add_patch(plt.Rectangle((-13.824,-13.824),27.648,27.648,fill=False,color='black',lw=1.2));ax.set(xlim=(-14,14),ylim=(-14,14),xlabel='主色散 X (mm)',ylabel='交叉色散 Y (mm)',title='CCD 全谱带中心轨迹（88 级，200–600 nm）');ax.set_aspect('equal');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'full_band_detector_map.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,6))
    for order,color,label in [(44,'#1368a8','m=44'),(45,'#e37424','m=45')]:
        for j in range(17):
            xy=clouds[(order,j)];ax.scatter(xy[:,0],xy[:,1],s=3,color=color,alpha=.27,label=label if j==8 else None)
        for j in range(16):
            poly=convex_hull(np.vstack([clouds[(order,j)],clouds[(order,j+1)]]));ax.fill(poly[:,0],poly[:,1],color=color,alpha=.055)
    ax.axvline(xworst,color='black',ls='--',lw=1,label=f'共同 CCD 列 X={xworst:.4f} mm')
    ax.vlines(xworst,iy45[1],iy44[0],color='black',lw=3,label=f'几何净距≈{1000*(iy44[0]-iy45[1]):.1f} µm（25瞳点）')
    from matplotlib.patches import Rectangle
    pix=0.0135;ax.add_patch(Rectangle((4.51,11.44),pix,pix,fill=True,facecolor='#7b3294',alpha=.22,edgecolor='#7b3294',lw=1.5,label='13.5 µm 像元方形'))
    ax.text(4.514,11.458,'像元',fontsize=8,color='#7b3294')
    ax.set(xlim=(3.95,4.65),ylim=(11.42,11.9),xlabel='CCD 主色散坐标 X (mm)',ylabel='CCD 交叉色散坐标 Y (mm)',title='m=44/45 局部扫掠包络（17 λ 节点/级，25 瞳点）');ax.set_aspect('equal');ax.grid(alpha=.25);ax.legend(fontsize=8,loc='best');fig.tight_layout();fig.savefig(OUT/'worst_pair_44_45_zoom.png',dpi=180);plt.close(fig)
    for name in ['camera_stage_interactive_final.html','camera_worst_pair_zoom_interactive.html']:
        html=(OUT/name).read_text(encoding='utf-8');external='src="http' in html.lower() or 'src=\'http' in html.lower()
        if 'Plotly.newPlot' not in html or external:raise RuntimeError(f'HTML static/offline check failed: {name}')
    checks=[]
    for name in ['camera_stage_interactive_final.html','camera_worst_pair_zoom_interactive.html']:
        html=(OUT/name).read_text(encoding='utf-8');import re
        urls=re.findall(r'<script[^>]+src=[\"\']([^\"\']+)',html,re.I)
        checks.append({'file':name,'bytes':len(html.encode('utf-8')),'plotly_inline':'Plotly.newPlot' in html,'has_3d_mesh':'mesh3d' in html.lower() if 'stage_interactive_final' in name else False,'has_scattergl':'scattergl' in html.lower(),'external_script_urls':urls,'offline':not urls})
    (OUT/'html_static_check_final.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
    if not all(x['offline'] and x['plotly_inline'] for x in checks):raise RuntimeError('Final HTML static check failed')
    print('Saved final 3D/2D offline interactive pages, static figures and checks.')
if __name__=='__main__':main()
