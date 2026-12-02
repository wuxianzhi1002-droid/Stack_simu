"""Scientific ray-path visualization from saved intersection coordinates.

No CAD import, no invented ray splines, no claim of whole-system coherent
field propagation. Existing v008 geometric prescription is read-only.
"""
import hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from run_validation import ROOT,save

SOURCE=ROOT/'work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm/outputs/20260922T155327Z_5c8d73'
OUT=ROOT/'work/04_results_and_datasets/open_optics_ray_diagram_20261002'
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,'font.size':10})
BLUE='#1863b5';GREEN='#008065';DARK='#20364c'

def read(name):return json.loads((SOURCE/name).read_text(encoding='utf-8'))
def unit(a):return np.asarray(a)/np.linalg.norm(a)
def line(ax,p,color,width=.65,alpha=.5):
    p=np.asarray(p);ax.plot(*p.T,c=color,lw=width,alpha=alpha)
def arrows(ax,p,color,segments,length):
    p=np.asarray(p)
    for j in segments:
        delta=p[j+1]-p[j]
        if np.linalg.norm(delta)<1e-10:continue
        mid=(p[j]+p[j+1])/2;d=unit(delta)
        ax.quiver(*mid,*d,length=length,color=color,linewidth=1,arrow_length_ratio=.35)
def setup(ax,title,limits,elev=25,azim=-60):
    ax.set_title(title,loc='left',pad=15,fontweight='bold',color=DARK)
    for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:
        axis.pane.fill=False;axis._axinfo['grid']['color']=(.75,.8,.85,.35)
    ax.set(xlim=limits[0],ylim=limits[1],zlim=limits[2],xlabel='X / mm',ylabel='Y / mm',zlabel='Z / mm')
    ax.set_box_aspect([np.ptp(v) for v in limits]);ax.view_init(elev=elev,azim=azim)
    ax.tick_params(labelsize=8,pad=0)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    ext=read('external_specular_rays.json');spec=read('spectral_rays_continuous.json')
    interfaces=read('optical_interfaces.json')['interfaces']
    local=np.array([v['local_point'] for v in interfaces.values()]);world=np.array([v['world_point'] for v in interfaces.values()])
    trans=np.linalg.lstsq(np.c_[local,np.ones(len(local))],world,rcond=None)[0]
    R=trans[:3].T
    assert np.max(abs(R.T@R-np.eye(3)))<1e-10 and np.linalg.det(R)>0
    convert=lambda points:np.c_[np.asarray(points),np.ones(len(points))]@trans
    match_errors=[];direction_errors=[];matches=[]
    for ray in spec:
        pts=convert(ray['points']);ray['world_points']=pts
        distances=np.array([np.linalg.norm(np.asarray(e['return'][-1])-pts[0]) for e in ext])
        choices=np.where(distances<1e-7)[0]
        assert len(choices)>0
        dr=unit(pts[1]-pts[0]);m=min(choices,key=lambda i:np.linalg.norm(np.asarray(ext[i]['output_direction'])-dr))
        matches.append(int(m));match_errors.append(distances[m]);direction_errors.append(np.linalg.norm(np.asarray(ext[m]['output_direction'])-dr))
    assert max(direction_errors)<1e-8
    chief=next(e for e in ext if e['family']=='ROI_source_contour' and np.linalg.norm(e['wafer_target_mm'])==0 and np.linalg.norm(e['source_offset_mm'])==0)
    inc=np.array(chief['illumination']);ret=np.array(chief['return'])
    cmap=plt.get_cmap('turbo');color=lambda w:cmap((w-230)/370)
    marks=[('S',inc[0]),('M1',inc[1]),('AP',inc[2]),('BS',inc[3]),('W',inc[5]),('RF',inc[7]),
           ('Wafer',inc[8]),('M2',ret[7]),('P',ret[8]),('M3',ret[9]),('FS',ret[10])]
    marks += [(k,np.array(interfaces[k]['world_point'])) for k in ['FOLD','COLLIMATOR','GRATING','CAMERA','CCD']]
    marks += [('PRISM',.5*(np.array(interfaces['PRISM_FRONT']['world_point'])+np.array(interfaces['PRISM_BACK']['world_point'])))]
    fig=plt.figure(figsize=(17,10),facecolor='white')
    ax=fig.add_axes([.01,.13,.75,.78],projection='3d')
    setup(ax,'',[(-240,660),(-220,240),(-20,335)],24,-64)
    for e in ext:
        if e['family']=='illumination_source_boundary':continue
        line(ax,e['illumination'],BLUE,.6,.35)
        line(ax,e['return'],GREEN,.6,.3)
    for ray in spec:line(ax,ray['world_points'],color(ray['wavelength_nm']),.55,.38)
    line(ax,inc,BLUE,1.4,.95);line(ax,ret,GREEN,1.4,.95)
    arrows(ax,inc,BLUE,[0,1,2,3],14);arrows(ax,ret,GREEN,[4,6,7,9],14)
    sr=next(v for v in spec if v['order']==140 and v['fraction']==0 and v['pupil_sample']==0)
    arrows(ax,sr['world_points'],color(sr['wavelength_nm']),[0,1,2,6,7,8],12)
    for name,point in marks:
        ax.scatter(*point,s=18,c=DARK,depthshade=False)
        if name=='RF':offset=np.array([0,0,15])
        elif name=='Wafer':offset=np.array([0,0,-16])
        else:offset=np.array([0,0,7])
        ax.text(*(point+offset),name,fontsize=9,color=DARK)
    text='光学节点（非机械装配体）\n\nS   EQ-99X 等效发光点\nM1   照明 OAP／准直\nAP   1 mm 照明孔径\nBS   入射／返回分离\nW   真空窗口\nRF   参考平面下表面\nWafer   顶表面反射点\nM2   接收 OAP\nP   接收 pupil\nM3   ROI 成像 OAP\nFS   50 μm 像面光阑\n\nFOLD   入口折转镜\nCOLLIMATOR   谱仪准直镜\nPRISM   双程棱镜\nGRATING   反射光栅\nCAMERA   聚焦反射镜\nCCD   探测面\n\n蓝色：照明光束\n绿色：wafer 首次返回\n彩色：谱仪各采样波长\n（UV 颜色为数值编码）'
    fig.text(.765,.85,text,va='top',fontsize=10.2,linespacing=1.5,color=DARK)
    fig.text(.04,.94,'三维光路传播示意 · 由逐面交点绘制',fontsize=22,fontweight='bold',color=DARK)
    fig.text(.04,.90,'几何追迹结果：光源 → wafer → CCD；不是机械三维模型，也不是整机相干强度图。',fontsize=11,color=DARK)
    fig.text(.04,.07,'处方：v008 几何代理；23 个连续入射状态 → 276 条谱仪光线；12 个采样波长，234.34–595.08 nm。',fontsize=10,color=DARK)
    fig.text(.04,.035,'不含：RF 参考回波与所有多次往返的整机相干叠加、真实光强权重、全波段 PSF／ILS。线宽仅用于显示。',fontsize=10,color='#a13e25')
    fig.savefig(OUT/'traced_system_3d.png',dpi=170,facecolor='white');fig.savefig(OUT/'traced_system_3d.svg');plt.close(fig)
    # Enlarged three-dimensional ray views: never multiply the physical ray width.
    fig=plt.figure(figsize=(17,7),facecolor='white')
    ax=fig.add_subplot(121,projection='3d')
    setup(ax,'测量腔局部 · 1 mm 光束／100 μm gap',[(-.57,.57),(-.57,.57),(-.13,.03)],23,-50)
    ax.set_zticks([-.1,-.05,0])
    for e in ext:
        if e['family']=='illumination_source_boundary':continue
        line(ax,e['illumination'][-2:],BLUE,.7,.6);line(ax,e['return'][:2],GREEN,.7,.6)
    t=np.linspace(0,2*np.pi,200)
    for z,label in [(0,'RF 下表面'),(-.1,'Wafer 顶表面')]:
        ax.plot(.5*np.cos(t),.5*np.sin(t),np.full_like(t,z),color='#718396',lw=1)
        ax.text(-.52,.32,z,label,fontsize=10,color=DARK)
    ax.plot(.1*np.cos(t),.1*np.sin(t),np.full_like(t,-.1),color='#c63d26',lw=2)
    ax.text(.13,0,-.11,'200 μm ROI',color='#c63d26',fontsize=9)
    ax=fig.add_subplot(122,projection='3d')
    setup(ax,'谱仪内部 · 折转 → 准直 → 色散 → 成像',[(-90,385),(-110,45),(0,175)],24,-62)
    for ray in spec:line(ax,ray['points'],color(ray['wavelength_nm']),.6,.5)
    arrows(ax,sr['points'],color(sr['wavelength_nm']),list(range(9)),8)
    for k in ['FOLD','COLLIMATOR','GRATING','CAMERA','CCD']:
        p=np.array(interfaces[k]['local_point']);ax.scatter(*p,c=DARK,s=17);ax.text(*(p+[0,0,5]),k,fontsize=9)
    p=np.array(interfaces['PRISM_FRONT']['local_point']);ax.text(*(p+[0,0,8]),'PRISM ×2',fontsize=9)
    fig.suptitle('局部放大：光线保持真实交点，未人为加粗成 1 mm 实体',fontsize=18,color=DARK)
    fig.text(.035,.03,'左图仅显示 wafer 首次反射，未画出相干多程；右图使用谱仪局部右手坐标，与整机坐标间为刚体变换。',fontsize=10,color='#a13e25')
    fig.subplots_adjust(left=.02,right=.98,top=.88,bottom=.12,wspace=.06)
    fig.savefig(OUT/'traced_system_details.png',dpi=170,facecolor='white');fig.savefig(OUT/'traced_system_details.svg');plt.close(fig)
    save(OUT/'diagram_audit.json',{'source_directory':str(SOURCE.relative_to(ROOT)),
       'mode':'visualization of saved physical geometric intersections; NOT a fresh full-system wave simulation',
       'external_rays':len(ext),'spectral_rays':len(spec),'connected_input_states':len(set(matches)),
       'max_join_position_error_mm':max(match_errors),'max_join_direction_error':max(direction_errors),
       'rigid_transform_fit_max_mm':float(np.max(abs(convert(local)-world))),
       'rotation_determinant':float(np.linalg.det(R)),
       'global_scale_true':True,'beam_width_not_artificially_expanded':True,
       'source_hashes':{n:hashlib.sha256((SOURCE/n).read_bytes()).hexdigest() for n in ['external_specular_rays.json','spectral_rays_continuous.json','optical_interfaces.json']}})
    print(OUT,flush=True)

if __name__=='__main__':main()
