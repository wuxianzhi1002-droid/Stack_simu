"""Export frozen Optiland surfaces + stored trajectories. No ray tracing permitted."""
from pathlib import Path
import sys,json,hashlib,importlib.util,importlib.metadata,platform,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties,fontManager
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial.transform import Rotation
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from optiland import optic
from optiland.physical_apertures import RectangularAperture,RadialAperture
from optiland.visualization.system.surface import Surface3D
from optiland.visualization.system.utils import transform

OUT=Path(__file__).resolve().parent;T=OUT.parent.parent;ROOT=T.parents[2]
TASK='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01'
trace_attempts=[]
def no_trace(frame,event,arg):
    if event=='call' and frame.f_globals.get('__name__','').startswith('optiland'):
        name=frame.f_code.co_name
        if name=='trace' or name.startswith('trace_'):
            trace_attempts.append(frame.f_globals['__name__']+'.'+name)
            raise RuntimeError('User forbids simulation: blocked '+trace_attempts[-1])
sys.setprofile(no_trace)
inputs={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def register(p):
    p=Path(p).resolve();inputs[str(p.relative_to(ROOT))]=sha(p);return p
def read(n):return json.loads(register(T/n).read_text(encoding='utf-8-sig'))
def load(name,path):
    sp=importlib.util.spec_from_file_location(name,register(path));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
B2=load('layout_B2_geometry_only',T/'executor/b2/run_b2_upstream_pilot_v5.py')
B3=load('layout_B3_geometry_only',T/'executor/b3b/run_b3b_native_frozen_v1.py')
P=read('executor/b2/stageB_b2_parameters_v1.json');Q=read('review/native_relay_cross_smoke_v1.json')
G=read('dispatch/stage_B3_fixed_routing_candidate_v1.json');read('executor/caf2_source_reference.json')
FR=read('executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json')['fixed_per_arm_camera_frames']
POSE=read('executor/b4c/results/B4c_final_pose_v3.json')
CAT=read('executor/c1b_post/results/C1b_post_case_index_v1.json')['cases']
assert P['task_id']==G['task_id']==POSE['task_id']==TASK
assert POSE['f_mm']==275 and FR['blue']['pixels']==[4096,8192]
# Geometry constructors only. No run_case, sampling, mapping or viewer.view is called.
f=P['fcol_mm'];off=P['parent_oap_offset_mm'];components=[];paths=[];cases=[]
class ExportSurface3D(Surface3D):
    def _compute_sag_3d(self):
        # Surface tessellation only; not optical source/pupil/ray sampling.
        xmin,xmax,ymin,ymax=self.surf.aperture.extent
        x,y=np.meshgrid(np.linspace(xmin,xmax,33),np.linspace(ymin,ymax,33))
        return x,y,self.surf.geometry.sag(x,y)

def add(surf,num,label,color,kind='physical',boundary=None):
    viewer=ExportSurface3D(surf,1000);actor=viewer.get_surface();actor.GetMapper().Update()
    trans=vtk.vtkTransform();trans.SetMatrix(actor.GetMatrix());flt=vtk.vtkTransformFilter();flt.SetTransform(trans);flt.SetInputData(actor.GetMapper().GetInput());flt.Update()
    poly=flt.GetOutput();points=vtk_to_numpy(poly.GetPoints().GetData()).copy();faces=[]
    for j in range(poly.GetNumberOfCells()):
        cell=poly.GetCell(j);ids=[cell.GetPointId(k) for k in range(cell.GetNumberOfPoints())];faces.append(points[ids])
    if boundary is None:
        ap=surf.aperture
        if hasattr(ap,'offset_x'):
            tt=np.linspace(0,2*np.pi,181);x=off+300*np.cos(tt);y=300*np.sin(tt)
        elif type(ap) is RadialAperture:
            tt=np.linspace(0,2*np.pi,181);r=ap.extent[1];x=r*np.cos(tt);y=r*np.sin(tt)
        else:
            xmin,xmax,ymin,ymax=ap.extent;x=np.array([xmin,xmax,xmax,xmin,xmin]);y=np.array([ymin,ymin,ymax,ymax,ymin])
        z=surf.geometry.sag(x,y);boundary=np.column_stack(transform(x,y,z,surf,is_global=False))
    actor.GetProperty().SetColor(matplotlib.colors.to_rgb(color));actor.GetProperty().SetOpacity(.30 if kind=='physical' else .18)
    components.append(dict(number=num,label=label,color=color,kind=kind,surface=surf,actor=actor,faces=faces,boundary=boundary,center=np.mean(boundary[:-1],axis=0)))
    return components[-1]

add(B2.build_parent(),2,'主准直镜（去程与回程共用）','#66798c')
gc=np.array([off,0,off*off/(4*f)+P['echelle_distance_mm']]);es,_=B2.build_echelle(gc,70)
add(es,3,'阶梯光栅','#b77a26')
fc=np.array(Q['fold_center_mm']);fn=B2.unit(Q['fold_normal']);fu=B2.unit(np.array([1.,0,0])-fn*fn[0]);ff=np.column_stack([fu,np.cross(fn,fu),fn])
fold=B2.build_plane(fc,ff,'mirror',RectangularAperture(-180,180,-10,10),'fixed fold')
add(fold,4,'折转镜 / 中间像面','#8e63b6')
relay=B2.build_plane(np.array(Q['relay_vertex_mm']),np.array(Q['relay_frame']),'mirror',B2.OffsetRadialAperture(300,offset_x=off,offset_y=0),'native relay OAP',radius=2*f,conic=-1)
add(relay,5,'反射式瞳中继镜','#66798c')
sp,_,_=B3.build_splitter('blue_reflection');add(sp,6,'理想薄分色面','#328f83','ideal')
for arm in G['arms']:
    name=arm['name'];col='#2978bd' if name=='blue' else '#d35350';n=7 if name=='blue' else 10
    s1,s2,geom,_=B3.build_grism(arm,arm['exit_center_reference_lambda_nm'],-1)
    a=add(s1,n,('蓝臂' if name=='blue' else '红臂')+' CaF2 棱栅入口',col)
    b=add(s2,n,('蓝臂' if name=='blue' else '红臂')+' 棱栅出口 / 光栅面',col)
    # Stored finite solid is defined by corresponding face corners.
    a['solid_links']=np.array([[a['boundary'][i],b['boundary'][i]] for i in range(4)])
    spec=FR[name];axis=np.array(spec['axis_global']);u=np.array([0.,1,0]) if name=='blue' else np.array([1.,0,0]);u=B2.unit(u-u.dot(axis)*axis);frame=np.column_stack([u,np.cross(axis,u),axis])
    lens=B2.build_plane(np.array(spec['lens_center_global_mm']),frame,'air',RadialAperture(spec['lens_radius_mm']),'ideal camera reference aperture')
    add(lens,n+1,('蓝臂' if name=='blue' else '红臂')+' 理想相机参考口径',col,'ideal')

# Choose EXISTING conditions only; require complete saved upstream paths.
def wave(c):return c.get('lambda_nm',c.get('actual_lambda_nm'))
selected=[]
for arm,target in [('blue',210),('blue',276),('blue',345),('red',355),('red',474),('red',590)]:
    candidates=[c for c in CAT if c['arm']==arm and c.get('native_B2_raw')]
    c=min(candidates,key=lambda c:abs(wave(c)-target));selected.append(c)
for c in selected:
    arm=c['arm'];n=9 if arm=='blue' else 12;col='#2978bd' if arm=='blue' else '#d35350'
    files=[register(ROOT/c[k]) for k in ['native_B2_raw','native_B3_raw','mapped_raw']]
    for key,path in zip(['native_B2','native_B3','mapped'],files):
        expected=c.get(key+'_sha256');assert not expected or sha(path)==expected,(key,path)
    with np.load(files[0]) as up,np.load(files[1]) as gr,np.load(files[2]) as cam:
        # Join by stored source identity, never assume row ordering.
        ulookup={int(v):i for i,v in enumerate(up['ray_id'])};glookup={int(v):i for i,v in enumerate(gr['ray_id'])}
        sel=cam['is_geometry_control']&(cam['core_id']==-1)&cam['camera_ccd_inside']
        chosen=[]
        for fid in range(1,6):
            for aid in [-1,0,12,24,36]:
                ii=np.flatnonzero(sel&(cam['fiber_id']==fid)&(cam['angle_id']==aid))
                if len(ii):chosen.append(int(ii[0]))
        for i in chosen:
            rid=int(cam['ray_id'][i]);a=ulookup[rid];b=glookup[rid]
            assert np.array_equal(up['positions'][a,-1],gr['positions'][b,0])
            assert up['valid'][a].all() and gr['valid'][b].all()
            p=np.vstack([up['positions'][a],gr['positions'][b,1:],cam['camera_lens_hit_global_mm'][i],cam['camera_plane_hit_global_mm'][i]])
            paths.append(dict(points=p,color=col,arm=arm,lambda_nm=float(wave(c)),ray_id=rid,fiber=int(cam['fiber_id'][i]),chief=int(cam['angle_id'][i])==-1,case=c['target_case_id']))
        if not any(x['number']==n for x in components):
            u=cam['camera_pixel_u_axis_global'];v=cam['camera_pixel_v_axis_global'];normal=cam['camera_plane_normal_global'];cent=cam['camera_ccd_center_global_mm'];pixels=FR[arm]['pixels'];w,h=np.array(pixels)*.015/2
            surf=B2.build_plane(cent,np.column_stack([u,v,normal]),'air',RectangularAperture(-w,w,-h,h),'saved final CCD plane')
            add(surf,n,('蓝臂' if arm=='blue' else '红臂')+' CCD',col,'detector')
        cases.append(dict(case_id=c['target_case_id'],arm=arm,lambda_nm=float(wave(c)),order=c['order'],saved_rows_plotted=len(chosen),files=[str(p.relative_to(ROOT)) for p in files]))
assert len(paths)==150,(len(paths),'expected 6 conditions x 5 fibers x 5 stored angular controls')
# Pseudo-slit image is a saved source plane; no lens surfaces exist for the ideal entrance relay.
source=np.array([p['points'][0] for p in paths]);source_center=np.mean(source,axis=0)
centers={c['number']:c['center'] for c in components};centers[1]=source_center
for c in components:
    if c['number'] in [7,10]:centers[c['number']]=np.mean([x['center'] for x in components if x['number']==c['number']],axis=0)
# Native VTK mesh assembly: Optiland Surface3D actors, stored polylines, no Optic.draw/trace.
ren=vtk.vtkRenderer();ren.SetBackground(1,1,1)
for c in components:ren.AddActor(c['actor'])
for p in paths:
    pts=vtk.vtkPoints();line=vtk.vtkPolyLine();line.GetPointIds().SetNumberOfIds(len(p['points']))
    for i,xyz in enumerate(p['points']):pts.InsertNextPoint(*xyz);line.GetPointIds().SetId(i,i)
    cells=vtk.vtkCellArray();cells.InsertNextCell(line);poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetLines(cells);mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(poly);a=vtk.vtkActor();a.SetMapper(mapper);a.GetProperty().SetColor(matplotlib.colors.to_rgb(p['color']));a.GetProperty().SetOpacity(.65 if p['chief'] else .15);a.GetProperty().SetLineWidth(1.1 if p['chief'] else .5);ren.AddActor(a)
for num,pos in centers.items():
    a=vtk.vtkBillboardTextActor3D();a.SetInput(str(num));a.SetPosition(*pos);a.GetTextProperty().SetColor(.08,.1,.15);a.GetTextProperty().SetFontSize(22);ren.AddActor(a)
win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(2200,1600);win.AddRenderer(ren)
camera=ren.GetActiveCamera();xyz=np.vstack([c['boundary'] for c in components]);center=(xyz.min(0)+xyz.max(0))/2;camera.SetFocalPoint(*center);camera.SetPosition(*(center+np.array([4500.,-6500.,4500.])));camera.SetViewUp(0,0,1);camera.ParallelProjectionOn();ren.ResetCamera();win.Render()
image=vtk.vtkWindowToImageFilter();image.SetInput(win);image.SetScale(1);image.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(OUT/'optiland_native_3d.png'));writer.SetInputConnection(image.GetOutputPort());writer.Write();win.Finalize()

font=Path('C:/Windows/Fonts/msyh.ttc')
if font.exists():fontManager.addfont(str(font));plt.rcParams['font.family']=FontProperties(fname=str(font)).get_name()
plt.rcParams.update({'axes.unicode_minus':False,'svg.fonttype':'path','font.size':10,'axes.edgecolor':'#aab5c1','axes.labelcolor':'#33465b','xtick.color':'#62748a','ytick.color':'#62748a'})
labels={1:'伪狭缝像面（入口中继为理想模型）',2:'主准直镜：同一面去程 / 回程',3:'阶梯光栅',4:'折转镜 / 中间像面',5:'反射式瞳中继镜',6:'理想薄分色面',7:'蓝臂 CaF2 棱栅',8:'蓝臂理想相机参考口径',9:'蓝臂 CCD',10:'红臂 CaF2 棱栅',11:'红臂理想相机参考口径',12:'红臂 CCD'}

def plot_scene(ax,projection=None,number=True):
    def line(p,**kw):
        if projection is None:ax.plot(*p.T,**kw)
        else:ax.plot(p[:,projection[0]],p[:,projection[1]],**kw)
    for c in components:
        if projection is None:
            collection=Poly3DCollection(c['faces'],facecolor=c['color'],alpha=.10 if c['kind']=='physical' else .04,edgecolor='none',zsort='average');ax.add_collection3d(collection)
        line(c['boundary'],color=c['color'],lw=1.2 if c['kind']!='ideal' else .9,ls='--' if c['kind']=='ideal' else '-')
        for link in c.get('solid_links',[]):line(link,color=c['color'],lw=.8)
    # Envelope rays below chiefs; plotted points are copied byte-for-byte from saved arrays.
    for p in sorted(paths,key=lambda p:p['chief']):line(p['points'],color=p['color'],lw=.85 if p['chief'] else .45,alpha=.58 if p['chief'] else .10)
    if projection is None:ax.scatter(*source.T,color='#1c344d',s=5)
    else:ax.scatter(source[:,projection[0]],source[:,projection[1]],color='#1c344d',s=6)
    if number:
        for n,pos in centers.items():
            if projection is None:ax.text(*pos,str(n),fontsize=10,color='#132b44',bbox=dict(boxstyle='circle,pad=.16',fc='white',ec='#acb9c7',lw=.7,alpha=.96))
            else:
                # Fixed display offsets in points; coordinate anchor remains exact.
                offsets={1:(-28,12),2:(12,8),3:(14,-18),4:(20,-24),5:(12,10),6:(-26,0),7:(0,16),8:(16,12),9:(14,8),10:(18,0),11:(18,-8),12:(18,-6)}
                if projection==(1,2):offsets.update({6:(-42,-25),7:(-20,48),8:(25,65),9:(45,25)})
                if projection==(0,2):offsets.update({1:(50,55),4:(40,-40),5:(-5,55),6:(-60,25),10:(-55,-5),11:(-55,-30),12:(-35,-55)})
                ax.annotate(str(n),pos[list(projection)],xytext=offsets[n],textcoords='offset points',fontsize=10,color='#132b44',bbox=dict(boxstyle='circle,pad=.16',fc='white',ec='#acb9c7',lw=.7),arrowprops=dict(arrowstyle='-',color='#aeb9c6',lw=.7))
allp=np.vstack([xyz]+[p['points'] for p in paths]);mins=allp.min(0);maxs=allp.max(0);span=maxs-mins
fig=plt.figure(figsize=(17,11),facecolor='white');ax=fig.add_axes([.01,.14,.70,.75],projection='3d');plot_scene(ax,number=False);ax.set_box_aspect(span);ax.view_init(elev=27,azim=-51);ax.set_xlabel('X / mm',labelpad=10);ax.set_ylabel('Y / mm',labelpad=12);ax.set_zlabel('Z / mm',labelpad=8)
for pane in [ax.xaxis.pane,ax.yaxis.pane,ax.zaxis.pane]:pane.set_facecolor('#f5f8fb');pane.set_alpha(.3)
ax.set_xlim(mins[0]-80,maxs[0]+80);ax.set_ylim(mins[1]-100,maxs[1]+100);ax.set_zlim(mins[2]-40,maxs[2]+40)
from mpl_toolkits.mplot3d import proj3d
fig.canvas.draw()
for n,pos in centers.items():
    px,py,_=proj3d.proj_transform(*pos,ax.get_proj())
    offsets={1:(-32,16),2:(24,-6),3:(-28,-20),4:(30,20),5:(20,15),6:(-20,8),7:(-16,5),8:(26,15),9:(25,5),10:(-10,20),11:(28,0),12:(-30,-5)}
    ax.annotate(str(n),(px,py),xytext=offsets[n],textcoords='offset points',fontsize=10,color='#132b44',annotation_clip=False,bbox=dict(boxstyle='circle,pad=.16',fc='white',ec='#acb9c7',lw=.7),arrowprops=dict(arrowstyle='-',color='#aeb9c6',lw=.7))
fig.text(.045,.95,'五光纤双臂光谱仪 · 当前结构布局',fontsize=23,weight='bold',color='#19334d');fig.text(.046,.912,'冻结参考模型｜Optiland 原生曲面绘图 + 已存光线｜仅导图，未重新追迹',fontsize=11,color='#61758b')
for i,(n,label) in enumerate(labels.items()):fig.text(.735,.85-i*.043,f'{n:02d}  {label}',fontsize=10.2,color='#243d55')
fig.text(.735,.29,'尺寸说明（mm）',fontsize=11,weight='bold',color='#19334d');fig.text(.735,.255,'主镜 / 中继镜口径：600\n阶梯光栅：500 × 200\n棱栅每面口径：360 × 360\n相机参考口径：蓝 251.1 / 红 362.4\nCCD：蓝 61.44 × 122.88\n          红 61.44 × 92.16',fontsize=10,linespacing=1.6,color='#50677f',va='top')
fig.text(.045,.095,'光路：伪狭缝像 → 主镜 → 阶梯光栅 → 原主镜返回 → 折转镜 → 瞳中继镜 → 分色面 → 双臂棱栅 → 参考相机 → CCD',fontsize=10.4,color='#334e68')
fig.text(.045,.055,'实线边界：已有有限元件曲面；虚线边界：理想分色 / 相机参考面。光线仅展示 6 个已有条件的五纤中心及角度边界。\n入口中继尚无实体镜片处方；相机仍为理想角度成像参考，图中圆面不代表已完成设计的透镜。曲面范围不等于整机机械外壳。',fontsize=9.7,color='#677b90',linespacing=1.55)
for ext in ['png','svg']:fig.savefig(OUT/f'optical_layout_overview.{ext}',dpi=190)
plt.close(fig)
fig=plt.figure(figsize=(18,12),facecolor='white');gs=fig.add_gridspec(2,2,left=.065,right=.80,top=.855,bottom=.15,wspace=.26,hspace=.30)
for cell,proj,title in [(gs[:,0],(0,1),'俯视 · X–Y'),(gs[0,1],(1,2),'侧视 · Y–Z'),(gs[1,1],(0,2),'端视 · X–Z')]:
    ax=fig.add_subplot(cell);plot_scene(ax,proj);ax.set_aspect('equal',adjustable='box');ax.set_xlabel('XYZ'[proj[0]]+' / mm');ax.set_ylabel('XYZ'[proj[1]]+' / mm');ax.set_title(title,loc='left',fontsize=13,color='#19334d',pad=14);ax.grid(alpha=.18)
    ax.margins(.11)
fig.text(.045,.95,'结构布局 · 三个正交视图',fontsize=23,weight='bold',color='#19334d');fig.text(.046,.915,'三视图均使用真实全局坐标；各视图内横纵比例一致。编号对应三维总览。',fontsize=11,color='#61758b')
for i,(n,label) in enumerate(labels.items()):fig.text(.825,.84-i*.036,f'{n:02d}  '+label.replace('（入口中继为理想模型）',''),fontsize=9.1,color='#243d55')
fig.text(.825,.36,'蓝线：蓝臂已有光线\n红线：红臂已有光线\n实线：有限元件边界\n虚线：理想参考面\n\n单位：mm\n仅导出 / 零新增追迹',fontsize=10,linespacing=1.7,color='#50677f',va='top')
fig.text(.045,.048,'曲面由 Optiland Surface3D 生成；路径来自已保存 NPZ，按 ray_id 拼接。入口中继及相机为理想模型，未绘制虚构镜片。\n投影中的光路交叉并不表示三维空间相交；图示元件尺寸与位置不包含镜架、外壳和装调空间。',fontsize=10,color='#677b90',linespacing=1.55)
for ext in ['png','svg']:fig.savefig(OUT/f'optical_layout_orthographic.{ext}',dpi=190)
plt.close(fig)
# Read-only inputs must be unchanged at the end of export.
unchanged=all(sha(ROOT/p)==h for p,h in inputs.items());assert unchanged and not trace_attempts
sys.setprofile(None)
manifest=dict(task_id=TASK,export_date='2026-11-18',script_sha256=sha(Path(__file__)),purpose='geometry-only layout export, no simulation',optiland_version=importlib.metadata.version('optiland'),python_version=platform.python_version(),renderer='Optiland Surface3D.get_surface native actors; VTK offscreen; annotated Matplotlib projections of the same native geometry',trace_guard='sys.setprofile blocks all optiland trace/trace_* calls',trace_calls=0,new_source_sampling=False,new_camera_mapping=False,original_inputs_unchanged=unchanged,inputs_sha256=inputs,cases=cases,plotted_existing_histories=len(paths),unique_numbered_elements=12,component_geometry_records=len(components),surface_coordinate_bbox_mm=[xyz.min(0).tolist(),xyz.max(0).tolist()],scope='Optical-surface coordinates only, not a mechanical enclosure. Ideal entrance relay not prescribed. Ideal angular reference camera and thin splitter are explicitly labelled. Saved trajectory subsampling is for display, not a new optical validation.',outputs={p.name:sha(p) for p in OUT.glob('*') if p.suffix in ['.png','.svg']})
(OUT/'export_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:manifest[k] for k in ['optiland_version','trace_calls','original_inputs_unchanged','plotted_existing_histories','surface_coordinate_bbox_mm']},ensure_ascii=False));print('EXPORTED',str(OUT))
