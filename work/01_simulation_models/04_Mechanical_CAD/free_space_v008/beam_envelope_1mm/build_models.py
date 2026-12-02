"""Rebuild two corrected, high-contrast STEP assemblies without native CAD apps.

Pinned v003 mechanical baseline + read-only v005 external geometric tracer.
Internal layout is a new verifiable functional design, NOT an LTB prescription.
"""
import hashlib,json,math,os,shutil,sys,subprocess,uuid
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from parameters import BeamParameters,PREVIOUS

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]/'free_space_v003'/'stage04'
BASE_BUILD=BASE/'outputs'/'20260922T032941Z_f99f41'
sys.path.append(str(BASE))
import cadquery as cq
from src.parameters import load_parameters
from src.assembly import build_assembly
from src.preview import actor_for
from external_rays import generate,unit,matrix,world,local
from cad_geometry import cone,vec,basis
from bundle_geometry import ray_envelope
from spectrometer_model import prescription,spectral_rays,optical_solids,check_obstructions,check_surface_contacts
from component_labels import CATALOG,step_name,labels as make_component_labels

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def serial(v):
    if isinstance(v,np.ndarray): return v.tolist()
    if isinstance(v,np.generic): return v.item()
    raise TypeError(type(v).__name__)
def dump(path,value): path.write_text(json.dumps(value,ensure_ascii=False,indent=2,default=serial)+'\n',encoding='utf-8')

class Parts:
    def __init__(self): self.rows=[]
    def add(self,name,shape,color,group,kind='optical',pose=None):
        if shape is None: return
        if pose is not None: shape=shape.moved(pose.location())
        assert shape.isValid() and shape.Volume()>0,name
        assert name not in [r['name'] for r in self.rows]
        self.rows.append(dict(name=name,shape=shape,color=color,group=group,kind=kind))
    def assembly(self,name,rows):
        root=cq.Assembly(name=name); groups={}
        for row in rows:
            key=row['group']
            if key not in groups: groups[key]=cq.Assembly(name=key)
            groups[key].add(row['shape'],name=row['name'],color=cq.Color(*row['color']))
        for group in groups.values(): root.add(group)
        return root

PALETTE={95:(.95,.23,.015,1.),140:(.65,.06,.76,1.),200:(.02,.20,.94,1.),240:(0.,.49,.40,1.)}

def render(rows,target,pose,q,internal=False,component_labels=None):
    import vtk
    ren=vtk.vtkRenderer(); ren.SetBackground(.96,.97,.985)
    if component_labels is not None: ren.SetViewport(0,0,.73,1.)
    for row in rows:
        if row['kind']=='mechanical': continue
        if internal and not row['group'].startswith('SPEC_'): continue
        actor=actor_for(row['shape'],row['color'])
        prop=actor.GetProperty()
        if row['kind']=='ray':
            prop.SetAmbient(.75); prop.SetDiffuse(.25)
        else:
            # Mesh triangle edges are not CAD edges; displaying them makes
            # spherical mirrors look damaged or incorrectly faceted.
            prop.EdgeVisibilityOff()
        ren.AddActor(actor)
    camera=ren.GetActiveCamera()
    if internal:
        # Look from the prism-facing side of both concave mirrors. All geometry
        # remains in the same real frame; this is only a view transform.
        camera.SetPosition(*world(pose,(-380,750,-500)))
        camera.SetFocalPoint(*world(pose,(150,30,35)))
        camera.SetViewUp(*(matrix(pose)@np.array((0.,0.,1.))))
    else:
        camera.SetPosition(950,-1300,1050); camera.SetFocalPoint(0,60,80); camera.SetViewUp(0,0,1)
    camera.ParallelProjectionOn(); ren.ResetCamera(); camera.Zoom(.90); ren.ResetCameraClippingRange()
    text=vtk.vtkTextActor()
    text.SetInput('v008 | ACTUAL SURFACE INTERSECTIONS | not a factory prescription' if internal else 'v008 | HIGH-CONTRAST CLEAN OPTICS | green illumination / red return')
    text.SetDisplayPosition(24,20); text.GetTextProperty().SetFontSize(21); text.GetTextProperty().SetColor(.12,.15,.19)
    ren.AddActor2D(text)
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(2000 if component_labels is not None else 1750,1250); win.Render()
    if component_labels is not None:
        font='C:/Windows/Fonts/msyh.ttc'
        legend=vtk.vtkRenderer(); legend.SetViewport(.73,0,1.,1.); legend.SetBackground(.985,.987,.99); win.AddRenderer(legend)
        title=vtk.vtkTextActor(); title.SetInput('v008 光学元件编号'); title.SetDisplayPosition(1478,1180)
        tp=title.GetTextProperty(); tp.SetFontFamily(vtk.VTK_FONT_FILE); tp.SetFontFile(font); tp.SetFontSize(23); tp.SetColor(.08,.12,.16); legend.AddActor2D(title)
        # Callouts occupy fixed, separated left/right columns; leaders tie the
        # numbers to actual projected CAD anchors rather than a conceptual map.
        numbered=sorted(component_labels,key=lambda item:item['id'])
        anchor_rows=[]
        for item in numbered:
            ren.SetWorldPoint(*item['world_anchor_mm'],1.); ren.WorldToDisplay()
            anchor_rows.append((item,np.asarray(ren.GetDisplayPoint())[:2]))
        for side,items in enumerate((anchor_rows[:12],anchor_rows[12:])):
            items=sorted(items,key=lambda t:-t[1][1])
            ys=np.linspace(1040,200,len(items))
            for (item,point),yy in zip(items,ys):
                xx=45 if side==0 else 1310
                actor=vtk.vtkTextActor(); actor.SetInput(item['id']); actor.SetDisplayPosition(xx,int(yy))
                prop=actor.GetTextProperty(); prop.SetFontSize(22); prop.SetBold(True); prop.SetColor(.05,.21,.35)
                prop.SetBackgroundColor(1,1,1); prop.SetBackgroundOpacity(.92); ren.AddActor2D(actor)
                pts=vtk.vtkPoints(); pts.InsertNextPoint(xx+(55 if side==0 else 0),yy+11,0); pts.InsertNextPoint(float(point[0]),float(point[1]),0)
                line=vtk.vtkLine(); line.GetPointIds().SetId(0,0); line.GetPointIds().SetId(1,1)
                cells=vtk.vtkCellArray(); cells.InsertNextCell(line); pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetLines(cells)
                mapper=vtk.vtkPolyDataMapper2D(); mapper.SetInputData(pd); leader=vtk.vtkActor2D(); leader.SetMapper(mapper); leader.GetProperty().SetColor(.43,.51,.58); ren.AddActor2D(leader)
        for i,item in enumerate(numbered):
            actor=vtk.vtkTextActor(); actor.SetInput(item['id']+'  '+item['chinese']); actor.SetDisplayPosition(1478,1115-i*52)
            tp=actor.GetTextProperty(); tp.SetFontFamily(vtk.VTK_FONT_FILE); tp.SetFontFile(font); tp.SetFontSize(18); tp.SetColor(.12,.16,.21); legend.AddActor2D(actor)
        win.Render()
    if internal:
        labels=[('ENTRANCE','slit',(-120,-25)),('45 deg FOLD','fold',(20,25)),
                ('COLLIMATOR','collimator',(20,30)),('CaF2 PRISM','prism_center',(-100,60)),
                ('ECHELLE','grating',(-130,-30)),('CAMERA MIRROR','detector_mirror',(20,-45)),
                ('CCD','detector_center',(-70,-40))]
        for title,key,offset in labels:
            pos=world(pose,q[key]); ren.SetWorldPoint(*pos,1.); ren.WorldToDisplay(); screen=ren.GetDisplayPoint()
            label=vtk.vtkTextActor(); label.SetInput(title)
            label.SetDisplayPosition(int(screen[0]+offset[0]),int(screen[1]+offset[1]))
            tp=label.GetTextProperty(); tp.SetFontSize(20); tp.SetColor(.10,.12,.16)
            tp.SetBackgroundColor(.96,.97,.985); tp.SetBackgroundOpacity(.95)
            ren.AddActor2D(label)
        win.Render()
    image=vtk.vtkWindowToImageFilter(); image.SetInput(win); image.ReadFrontBufferOff(); image.Update()
    writer=vtk.vtkPNGWriter(); writer.SetFileName(str(target)); writer.SetInputConnection(image.GetOutputPort()); writer.Write(); win.Finalize()

def ray_diagram(spectra,q,target):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axs=plt.subplots(2,1,figsize=(14,8),constrained_layout=True)
    for ax,axis,label in zip(axs,(2,1),('local Z (mm)','local Y (mm)')):
        for r in spectra:
            if r['pupil_sample']!=0: continue
            pts=np.array(r['points']); ax.plot(pts[:,0],pts[:,axis],color=PALETTE[r['order']][:3],lw=.9,alpha=.9)
        for name,key in [('Slit','slit'),('Fold','fold'),('Collimator','collimator'),('Prism (2 passes)','prism_center'),('Echelle','grating'),('Camera','detector_mirror'),('CCD','detector_center')]:
            p=q[key]; ax.scatter(p[0],p[axis],s=45,color='#273646',zorder=5)
            offsets={'slit':(-10,-30),'fold':(-65,20),'collimator':(-70,25),'prism_center':(10,25),
                     'grating':(-75,-25),'detector_mirror':(-100,-35),'detector_center':(-30,-35)}
            if axis==2: offsets.update(fold=(-65,-20),grating=(10,25),detector_center=(-45,50))
            ax.annotate(name,(p[0],p[axis]),xytext=offsets[key],textcoords='offset points',fontsize=10,
                        arrowprops=dict(arrowstyle='-',color='.5',lw=.7))
        ax.set_xlabel('local X (mm)'); ax.set_ylabel(label); ax.grid(alpha=.2); ax.set_aspect('equal','datalim'); ax.margins(.25,.55)
    fig.suptitle('v008 - 45 deg entrance mirror / 90 deg fold\nTwo true-scale projections; 3D clearance is tested separately',fontsize=15)
    fig.savefig(target,dpi=170); plt.close(fig)

def fold_detail(q,b,target):
    """True-scale XZ section through the CAD fold, not a perspective drawing."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon,Arc
    fig,ax=plt.subplots(figsize=(9,7),constrained_layout=True)
    c=q['fold']; n=q['fold_normal']; tangent=basis(n)[0]
    a=c-tangent*b.spec_fold_width_mm/2; z=c+tangent*b.spec_fold_width_mm/2
    corners=np.array([a,z,z-n*b.spec_fold_thickness_mm,a-n*b.spec_fold_thickness_mm])
    ax.add_patch(Polygon(corners[:,[0,2]],facecolor='#31587f',edgecolor='#12304d',linewidth=1.8))
    ax.plot([a[0],z[0]],[a[2],z[2]],color='#00a4c9',lw=3,label='Reflecting face')
    for p,r in [(q['slit'],c),(c,c+np.array((70.,0.,0.)))]:
        ax.annotate('',xy=(r[0],r[2]),xytext=(p[0],p[2]),arrowprops=dict(arrowstyle='->',lw=2.7,color='#d62c18'))
    tip=c+n*33
    ax.plot([c[0],tip[0]],[c[2],tip[2]],ls='--',lw=1.5,color='#555')
    ax.text(tip[0]+2,tip[2],'Surface normal',fontsize=11)
    ax.add_patch(Arc((c[0],c[2]),36,36,theta1=-90,theta2=-45,color='#222',lw=1.5))
    ax.text(7,35,'45 deg',fontsize=13)
    ax.text(30,65,'To collimator (+X)',fontsize=12,color='#b22212')
    ax.text(-6,13,'Input (+Z)',rotation=90,ha='right',fontsize=12,color='#b22212')
    ax.text(-21,83,'Flat fold mirror',fontsize=12,color='#244b70')
    ax.set_xlim(-30,85); ax.set_ylim(-5,100); ax.set_aspect('equal'); ax.grid(alpha=.15)
    ax.set_xlabel('Local X (mm)'); ax.set_ylabel('Local Z (mm)')
    ax.set_title('v008 entrance fold: 45 deg incidence, 90 deg beam turn\nTrue CAD section; ray thickness is for display only',fontsize=14)
    fig.savefig(target,dpi=170); plt.close(fig)

def bundle_sections_figure(full_bundle,accepted,m,p,target):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Circle,Polygon
    from cad_geometry import hull
    font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc',size=11)
    chief=accepted[0]
    stop=m.get('FIELD_STOP').pose; ap=m.get('ILLUM_AP').pose
    nominal=[r for r in full_bundle if r['family']=='illumination_boundary']
    ap_cloud=np.array([local(ap,r['illumination'][2])[:2] for r in full_bundle])
    wafer_origin=chief['illumination'][-1][:2]
    wafer=np.array([r['illumination'][-1][:2]-wafer_origin for r in full_bundle])
    wafer_nominal=np.array([r['illumination'][-1][:2]-wafer_origin for r in nominal])
    roi=np.array([r['illumination'][-1][:2]-wafer_origin for r in accepted])
    entry=np.array([local(stop,r['return'][-1])[:2] for r in accepted])*1000
    fig,axs=plt.subplots(2,2,figsize=(11,9),constrained_layout=True)
    for ax,title,cloud,radius,limit,unit_label,color in [
        (axs[0,0],'O03 照明光阑：名义直径 1 mm',ap_cloud,.5,.68,'mm','#21a347'),
        (axs[0,1],'硅片：有限发光区域的采样包络',wafer,.5,.78,'mm','#21a347'),
        (axs[1,0],'测量 ROI：仍为直径 0.2 mm',roi,p.roi_diameter_mm/2,.14,'mm','#df4826'),
        (axs[1,1],'O12 谱仪入口：仍为直径 50 μm',entry,p.field_stop_diameter_mm*500,34.,'μm','#df4826')]:
        boundary=np.array(hull(cloud))
        ax.add_patch(Polygon(boundary,facecolor=color,alpha=.23,edgecolor=color,lw=1.5))
        ax.scatter(cloud[:,0],cloud[:,1],s=10,color=color)
        ax.add_patch(Circle((0,0),radius,fill=False,linestyle='--',edgecolor='#555',lw=1))
        ax.set(xlim=(-limit,limit),ylim=(-limit,limit),xlabel='X ('+unit_label+')',ylabel='Y ('+unit_label+')')
        ax.set_aspect('equal'); ax.grid(alpha=.18); ax.set_title(title,fontproperties=font)
    axs[0,1].plot(*np.vstack([wafer_nominal,wafer_nominal[0]]).T,color='#14552b',lw=1,label='点光源名义边界')
    axs[0,1].legend(prop=font,loc='lower left',fontsize=9)
    span=np.ptp(wafer,axis=0)
    axs[0,1].text(-.73,.65,f'{span[0]:.3f} × {span[1]:.3f} mm',fontproperties=font)
    fig.suptitle('光束横截面：画的是光线分布区域，不是单条光线粗细\n几何采样包络；不代表光强分布或硬边界',fontproperties=font,fontsize=15)
    fig.savefig(target,dpi=170); plt.close(fig)

def main():
    for rel,h in json.loads((BASE_BUILD/'source_hashes.json').read_text()).items():
        assert digest(BASE/rel)==h,'Baseline source drift: '+rel
    prior_build=PREVIOUS/'outputs'/'20260922T100225Z_03e240'
    for rel,h in json.loads((prior_build/'source_hashes.json').read_text()).items():
        assert digest(PREVIOUS/rel)==h,'v005 dependency drift: '+rel
    old_step_hash=digest(BASE_BUILD/'assembly.step')
    prior_hashes={f.name:digest(f) for f in PREVIOUS.glob('*.py')}
    v006=ROOT.parents[1]/'free_space_v006'/'corrected_optics'
    v006_hashes={f.name:digest(f) for f in v006.glob('*.py')}
    for rel,h in json.loads((v006/'outputs'/'20260922T123159Z_c851ea'/'source_hashes.json').read_text()).items():
        assert digest(v006/rel)==h,'v006 baseline changed: '+rel
    v007=ROOT.parents[1]/'free_space_v007'/'fold45_layout'
    v007_hashes={f.name:digest(f) for f in v007.glob('*.py')}
    for rel,h in json.loads((v007/'outputs'/'20260922T152209Z_242940'/'source_hashes.json').read_text()).items():
        assert digest(v007/rel)==h,'v007 baseline changed: '+rel
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    out=ROOT/'outputs'/stamp; out.mkdir(parents=True,exist_ok=False)
    scratch=Path(os.environ['LOCALAPPDATA'])/'Temp'/'.ansys'/'cq4'/'v008'/stamp
    scratch.mkdir(parents=True,exist_ok=False)
    b=BeamParameters()
    p=replace(load_parameters(BASE_BUILD/'parameters_resolved.json'),illumination_diameter_mm=2*b.illumination_radius_mm)
    p.validate(); m=build_assembly(p)
    rays,failures=generate(m,p,b); assert not failures,failures
    accepted=[r for r in rays if r['family']=='ROI_source_contour' and r['check']['passes_field_stop'] and r['check']['passes_receive_pupil']]
    accepted.sort(key=lambda r:sum(v*v for v in r['source_offset_mm'])+sum(v*v for v in r['wafer_target_mm']))
    pose=m.get('FIELD_STOP').pose
    states=[dict(origin=local(pose,r['return'][-1]),direction=matrix(pose).T@r['output_direction']) for r in accepted]
    q=prescription(b); spectra=spectral_rays(q,b,input_states=states); solids=optical_solids(q,b)
    # The inherited external tracer clips at an ideal field-stop plane. Check
    # the actual finite-thickness aperture before accepting rays into the new
    # instrument. Only physical aperture clipping may reject an input state;
    # other obstructions remain hard errors below.
    plane_accepted_count=len(states)
    entry_paths=[dict(points=[world(pose,p) for p in r['points'][:2]]) for r in spectra[:len(states)]]
    stop_check=check_obstructions(entry_paths,{'FIELD_STOP':m.get('FIELD_STOP').shape()},b.cad_clearance_trim_mm)
    rejected=sorted({f['ray'] for f in stop_check['failures']})
    audit=dict(plane_accepted_count=plane_accepted_count,finite_stop_rejected_indices=rejected,
               rejected_states=[dict(index=i,state=states[i],source_offset_mm=accepted[i]['source_offset_mm'],wafer_target_mm=accepted[i]['wafer_target_mm']) for i in rejected],
               aperture_check=stop_check,note='Deterministic contour rays, not throughput statistics. No optics moved to hide clipping.')
    accepted=[r for i,r in enumerate(accepted) if i not in rejected]
    states=[s for i,s in enumerate(states) if i not in rejected]
    assert states,'All input states blocked by the finite stop'
    audit['finite_stop_accepted_count']=len(states)
    dump(out/'input_acceptance_audit.json',audit)
    spectra=spectral_rays(q,b,input_states=states)
    assert all(r['inside_active_area'] for r in spectra),'Actual ray outside CCD'
    print(f'Checking {len(spectra)} continuous external-to-CCD rays against finite CAD...',flush=True)
    clearance=check_obstructions(spectra,solids,b.cad_clearance_trim_mm)
    contacts=check_surface_contacts(spectra,solids)
    dump(out/'clearance_checks.json',clearance); dump(out/'surface_contact_checks.json',contacts)
    assert not clearance['failures'],clearance['failures'][:10]
    assert not contacts['failures'],contacts['failures'][:10]
    for row in spectra:
        pts=row['points']
        for j,key in [(2,'collimator_normal'),(8,'camera_normal')]:
            assert np.dot(unit(pts[j]-pts[j-1]),row[key])<0
        for j in (3,6): assert solids['PRISM'].isInside(vec((pts[j]+pts[j+1])/2),1e-6)
    clashes=[]
    for i,(name,s) in enumerate(solids.items()):
        for other,t in list(solids.items())[i+1:]:
            v=s.intersect(t).Volume()
            if v>1e-7: clashes.append(dict(first=name,second=other,volume_mm3=v))
    dump(out/'internal_optical_solid_clashes.json',clashes)
    assert not clashes,clashes

    # Check relocated optics against retained assembly geometry in world space.
    world_clashes=[]; world_pairs=0
    for name,shape in solids.items():
        shape=shape.moved(pose.location()); box=shape.BoundingBox()
        for inst in m.instances:
            if inst.name in ('SOURCE','SPECTROMETER','CCD_RESERVATION'): continue
            other=inst.shape(); bb=other.BoundingBox(); world_pairs+=1
            if box.xmax<bb.xmin or box.xmin>bb.xmax or box.ymax<bb.ymin or box.ymin>bb.ymax or box.zmax<bb.zmin or box.zmin>bb.zmax: continue
            volume=shape.intersect(other).Volume()
            if volume>1e-7: world_clashes.append(dict(optic=name,baseline_part=inst.name,volume_mm3=volume))
    dump(out/'relocated_optics_vs_baseline.json',dict(pairs=world_pairs,clashes=world_clashes))
    assert not world_clashes,world_clashes
    baseline_solids={inst.name:inst.shape() for inst in m.instances if inst.name not in ('SOURCE','SPECTROMETER','CCD_RESERVATION')}
    world_rays=[dict(points=[world(pose,p) for p in row['points']]) for row in spectra]
    baseline_ray_checks=check_obstructions(world_rays,baseline_solids,b.cad_clearance_trim_mm)
    dump(out/'spectral_paths_vs_baseline.json',baseline_ray_checks)
    assert not baseline_ray_checks['failures'],baseline_ray_checks['failures'][:10]
    moved_solids={'RELOCATED_'+name:shape.moved(pose.location()) for name,shape in solids.items()}
    external_paths=[dict(points=row[key]) for row in rays for key in ('illumination','return')]
    external_ray_checks=check_obstructions(external_paths,moved_solids,b.cad_clearance_trim_mm)
    dump(out/'external_paths_vs_relocated_optics.json',external_ray_checks)
    assert not external_ray_checks['failures'],external_ray_checks['failures'][:10]

    parts=Parts(); optics={'RF','WAFER','M1','M2','M3','BS','VIEWPORT_GLASS'}
    for inst in m.instances:
        if inst.name in ('SOURCE','SPECTROMETER','CCD_RESERVATION'): continue
        kind='optical' if inst.name in optics else 'mechanical'
        color=(*inst.part.color[:3],1.)
        if inst.name in ('M1','M2','M3'): color=(.24,.39,.57,1.)
        if inst.name in ('RF','BS','VIEWPORT_GLASS'): color=(.22,.62,.70,.85)
        if inst.name=='WAFER': color=(.15,.19,.25,1.)
        revision='__v008_APERTURE_1MM' if inst.name=='ILLUM_AP' else '__v003_GEOMETRY_v008_STYLE'
        name=step_name(inst.name) if inst.name in CATALOG else 'MECH__'+inst.name
        parts.add(name+revision,inst.shape(),color,'BASELINE_OPTICS' if kind=='optical' else 'BASELINE_MECHANICS',kind)
    # Source enclosure: opaque open cutaway, NOT a transparent filled block.
    source=m.get('SOURCE'); bb=source.part.shape.BoundingBox(); wall=2.
    inner=cq.Solid.makeBox(bb.xlen-2*wall,bb.ylen-2*wall,bb.zlen-2*wall,cq.Vector(bb.xmin+wall,bb.ymin+wall,bb.zmin+wall))
    shell=source.part.shape.cut(inner)
    opening=cq.Solid.makeBox(bb.xlen+2,bb.ylen+2,bb.zlen/2+2,cq.Vector(bb.xmin-1,bb.ymin-1,(bb.zmin+bb.zmax)/2))
    shell=shell.cut(opening)
    port=cq.Solid.makeCylinder(8,bb.zlen+4,cq.Vector(0,0,bb.zmin-2),cq.Vector(0,0,1))
    parts.add(step_name('SOURCE')+'__BODY_CUTAWAY_PROXY',shell.cut(port),(.32,.39,.47,1.),'OPTICAL_SOURCE_EQ99X','optical_source',source.pose)
    # Explicit display datum, not a claim that this sphere is the physical plasma.
    emitter=accepted[0]['illumination'][0]
    parts.add('EQ99X_EMISSION_DATUM__DISPLAY_MARKER_NOT_PLASMA_SIZE',cq.Solid.makeSphere(.25,vec(emitter),angleDegrees1=-90,angleDegrees2=90),(1.,.66,.04,1.),'OPTICAL_SOURCE_EQ99X','marker')
    # No claim to fit a factory instrument body. A simple open design tray is
    # sized from the corrected optics; no screw patterns or fabricated mounts.
    all_optics=cq.Compound.makeCompound(list(solids.values())); bb=all_optics.BoundingBox()
    xmin,xmax=bb.xmin-12,bb.xmax+12; ymin=bb.ymin-12; zmin,zmax=min(-12,bb.zmin-12),bb.zmax+12
    tray=cq.Solid.makeBox(xmax-xmin,3,zmax-zmin,cq.Vector(xmin,ymin-3,zmin))
    parts.add('SPECTROMETER_OPEN_DESIGN_TRAY_NOT_FACTORY_BODY',tray,(.30,.34,.40,1.),'CUTAWAY_ENCLOSURES','mechanical',pose)
    for name,diam in [('ILLUM_AP',p.illumination_diameter_mm),('RECEIVE_AP',p.receive_pupil_mm),('FIELD_STOP',p.field_stop_diameter_mm),('SHUTTER',p.shutter_aperture_mm)]:
        ring=cq.Solid.makeCylinder(max(8.,diam+3)/2,.05,(0,0,-.025)).cut(cq.Solid.makeCylinder(diam/2,2.05,(0,0,-1.025)))
        parts.add(step_name(name)+'__OPTICAL_STOP_CONDITIONAL_INTERFACE',ring,(.10,.13,.16,1.),'CLEAN_STOPS','clean_only',m.get(name).pose)
    # Non-opaque volumes would hide overlaps. Use true sampled boundary tracks
    # and centre rays instead; all tube diameters below are display-only.
    illumination=[r for r in rays if r['family']=='illumination_boundary'][::3]
    illumination.insert(0,accepted[0])
    for family,records,key,color in [('ILLUMINATION',illumination,'illumination',(.03,.59,.15,1.)),('RETURN',accepted[::max(1,len(accepted)//5)],'return',(.93,.08,.02,1.))]:
        for k,r in enumerate(records):
            for j,(a,z) in enumerate(zip(r[key],r[key][1:])):
                stroke=b.chief_ray_display_radius_mm if k==0 else b.marginal_ray_display_radius_mm
                parts.add(f'{family}_SAMPLE_{k:02d}_SEG_{j:02d}__DISPLAY_WIDTH',cone(a,z,stroke,stroke),color,'EXTERNAL_RAY_BOUNDARIES','ray')
    # Bundle solids are built from ray distributions, NEVER by fattening a ray.
    # 1 mm is the nominal ILLUM_AP clear diameter; finite-source and focusing
    # variations downstream are retained at true scale.
    full_bundle=[r for r in rays if r['family'] in ('illumination_boundary','illumination_source_boundary')]
    chief=accepted[0]
    for family,records,key,color in [
        ('ILLUMINATION_1MM_AT_APERTURE',full_bundle,'illumination',(.03,.64,.19,b.envelope_opacity)),
        ('FULL_RETURN_BEFORE_FIELD_STOP_NOT_ALL_TRANSMITTED',full_bundle,'return',(.92,.49,.035,.70)),
        ('ACCEPTED_ROI_RETURN',accepted,'return',(.92,.07,.015,.85))]:
        centres=chief[key]
        for j,(a,z) in enumerate(zip(centres,centres[1:])):
            body=ray_envelope(a,z,[r[key][j] for r in records],[r[key][j+1] for r in records])
            parts.add(f'{family}_BUNDLE_{j:02d}__SAMPLED_HULL',body,color,'EXTERNAL_ACTUAL_BUNDLE_ENVELOPES','bundle')
    colors={'FOLD':(.27,.43,.65,1.),'COLLIMATOR':(.27,.43,.65,1.),'CAMERA':(.27,.43,.65,1.),
            'PRISM':(.08,.65,.69,.85),'GRATING':(.86,.62,.12,1.),'CCD':(.08,.11,.16,1.)}
    for name,s in solids.items(): parts.add(step_name(name)+'__v008_FUNCTIONAL_PROXY',s,colors[name],'SPEC_OPTICS_NOT_FACTORY_CAD','optical',pose)
    # Groove direction only, not actual 31.6/mm groove geometry.
    for j in range(-4,5):
        a=q['grating']+q['grating_tangent']*j*10+q['grating_normal']*.04
        parts.add(f'ECHELLE_GROOVE_DIRECTION_{j+4}__NOT_REAL_PITCH',cone(a-q['grating_groove']*22,a+q['grating_groove']*22,.08,.08),(.32,.23,.03,1.),'SPEC_DIRECTION_MARKERS','marker',pose)
    selected=[]
    # Show each wavelength chief and four actual accepted rays for the central
    # wavelength of each order. They are continuous from the external field stop.
    boundary_indices=set(np.linspace(1,len(accepted)-1,4,dtype=int).tolist())
    seen=set()
    for r in spectra:
        if not (r['pupil_sample']==0 or (r['fraction']==0 and r['pupil_sample'] in boundary_indices)): continue
        selected.append(r)
        for j,(a,z) in enumerate(zip(r['points'],r['points'][1:])):
            # Shared pre-disperser trajectories need only one displayed solid.
            key=tuple(np.round(np.r_[a,z],7))
            if key in seen: continue
            seen.add(key)
            radius=b.chief_ray_display_radius_mm if r['pupil_sample']==0 else b.marginal_ray_display_radius_mm
            color=PALETTE[r['order']] if j>=4 else (.93,.08,.02,1.)
            parts.add(f'SPEC_M{r["order"]}_L{r["wavelength_nm"]:.3f}_P{r["pupil_sample"]}_S{j}__DISPLAY_WIDTH',cone(a,z,radius,radius),color,'SPEC_TRACED_RAYS','ray',pose)
    # Actual accepted input envelope, followed by four separately traced central
    # order bundles. Spectral spreading and CCD focusing are not forced to 1 mm.
    central_rows=[r for r in spectra if r['order']==b.spectral_orders[0] and r['fraction']==0]
    centre=central_rows[0]['points']
    for j in (0,1):
        parts.add(f'SPEC_ACCEPTED_INPUT_BUNDLE_{j}__SAMPLED_HULL',ray_envelope(centre[j],centre[j+1],[r['points'][j] for r in central_rows],[r['points'][j+1] for r in central_rows]),(.93,.10,.02,.85),'SPEC_BUNDLE_ENVELOPES','bundle',pose)
    for order in b.spectral_orders:
        rows=[r for r in spectra if r['order']==order and r['fraction']==0]
        centre=rows[0]['points']
        for j in range(2,len(centre)-1):
            parts.add(f'SPEC_M{order}_BUNDLE_{j}__SAMPLED_HULL',ray_envelope(centre[j],centre[j+1],[r['points'][j] for r in rows],[r['points'][j+1] for r in rows]),(*PALETTE[order][:3],b.envelope_opacity),'SPEC_BUNDLE_ENVELOPES','bundle',pose)
    # CCD spot markers kept small and named display-only. Do not draw pretend PSFs.
    for r in spectra:
        if r['pupil_sample']!=0: continue
        center=r['points'][-1]-q['camera_axis']*.12
        parts.add(f'CCD_MARKER_M{r["order"]}_L{r["wavelength_nm"]:.3f}__NOT_PSF',cq.Solid.makeSphere(.25,vec(center),angleDegrees1=-90,angleDegrees2=90),PALETTE[r['order']],'SPEC_TRACED_RAYS','marker',pose)

    test=subprocess.run([sys.executable,'-m','unittest','test_models','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (out/'unit_test_results.txt').write_text(test.stdout+test.stderr,encoding='utf-8'); test.check_returncode()
    full=[r for r in parts.rows if r['kind']!='clean_only']; clean=[r for r in parts.rows if r['kind']!='mechanical']
    files={}
    assert any(r['kind']=='optical_source' for r in clean)
    assert all(any(r['name'].startswith(code+'__') for r in clean) for code,_,_ in CATALOG.values())
    for name,rows in [('full_system_1mm_bundle.step',full),('clean_optics_1mm_bundle_with_source.step',clean)]:
        print('Exporting and reading back '+name,flush=True)
        path=scratch/name; parts.assembly(name[:-5]+'__v008',rows).save(str(path),exportType='STEP',mode='default')
        shape=cq.importers.importStep(str(path)).val(); expected=sum(len(r['shape'].Solids()) for r in rows)
        assert shape.isValid() and len(shape.Solids())==expected
        shutil.copy2(path,out/name)
        files[name]=dict(instances=len(rows),solids=expected,valid_readback=True,bytes=(out/name).stat().st_size,sha256=digest(out/name))
    print('Rendering high-contrast views...',flush=True)
    for name,internal in [('clean_optics_preview.png',False),('spectrometer_internal_preview.png',True)]:
        render(clean,scratch/name,pose,q,internal); shutil.copy2(scratch/name,out/name)
    component_labels=make_component_labels(m,q,pose)
    render(clean,scratch/'named_components_overview.png',pose,q,component_labels=component_labels)
    shutil.copy2(scratch/'named_components_overview.png',out/'named_components_overview.png')
    dump(out/'optical_component_names.json',component_labels)
    ray_diagram(spectra,q,scratch/'spectrometer_ray_projections.png'); shutil.copy2(scratch/'spectrometer_ray_projections.png',out/'spectrometer_ray_projections.png')
    fold_detail(q,b,scratch/'entrance_fold_detail.png'); shutil.copy2(scratch/'entrance_fold_detail.png',out/'entrance_fold_detail.png')
    bundle_sections_figure(full_bundle,accepted,m,p,scratch/'bundle_cross_sections.png')
    shutil.copy2(scratch/'bundle_cross_sections.png',out/'bundle_cross_sections.png')
    # Persist transverse support measurements, not line-width or power estimates.
    def section_width(cloud,origin,axis):
        x,y=basis(axis); offsets=np.asarray(cloud)-origin
        return dict(span_xy_mm=[float(np.ptp(offsets@x)),float(np.ptp(offsets@y))],
                    max_pairwise_diameter_mm=float(np.max(np.linalg.norm((offsets[:,None,:]-offsets[None,:,:])-np.einsum('ijk,k->ij',offsets[:,None,:]-offsets[None,:,:],axis)[:,:,None]*axis,axis=2))))
    bundle_sections=[]
    section_names=['SOURCE_DATUM','M1','ILLUM_AP','BS','WINDOW_TOP','WINDOW_BOTTOM','RF_TOP','RF_BOTTOM','WAFER']
    for j,name in enumerate(section_names):
        origin=chief['illumination'][j]
        axis=unit(chief['illumination'][min(j+1,8)]-origin) if j<8 else unit(origin-chief['illumination'][j-1])
        if name=='ILLUM_AP': axis=np.asarray(m.get('ILLUM_AP').pose.z)
        if name=='WAFER': axis=np.array((0.,0.,1.))
        onaxis=[r for r in full_bundle if r['family']=='illumination_boundary']
        bundle_sections.append(dict(section=name,nominal_on_axis=section_width([r['illumination'][j] for r in onaxis],origin,axis),
            finite_source_contour=section_width([r['illumination'][j] for r in full_bundle],origin,axis)))
    dump(out/'bundle_cross_sections.json',dict(nominal_aperture_diameter_mm=p.illumination_diameter_mm,
        definition='Geometric sample support; source FWHM contour samples are not a hard optical edge or an irradiance distribution.',
        roi_diameter_mm=p.roi_diameter_mm,field_stop_diameter_mm=p.field_stop_diameter_mm,illumination_sections=bundle_sections))
    point_probe=spectral_rays(q,b,pupil_radius_mm=max(np.linalg.norm(s['direction'][:2]) for s in states)*b.spec_focal_length_mm)
    spot=[]
    for order in b.spectral_orders:
        for fraction in b.fractional_order_samples:
            coords=np.array([r['detector_xy_mm'] for r in spectra if r['order']==order and r['fraction']==fraction])
            spot.append(dict(order=order,fraction=fraction,centroid_mm=coords.mean(axis=0),full_span_xy_mm=np.ptp(coords,axis=0)))
    fold_angles=[float(np.degrees(np.arccos(abs(np.dot(unit(np.asarray(r['points'][1])-r['points'][0]),q['fold_normal']))))) for r in spectra]
    assert max(abs(a-45.) for a in fold_angles)<.2
    validation=dict(baseline_v003_step_unchanged=digest(BASE_BUILD/'assembly.step')==old_step_hash,
        v005_sources_unchanged=prior_hashes=={f.name:digest(f) for f in PREVIOUS.glob('*.py')},
        v006_sources_unchanged=v006_hashes=={f.name:digest(f) for f in v006.glob('*.py')},
        v007_sources_unchanged=v007_hashes=={f.name:digest(f) for f in v007.glob('*.py')},
        nominal_illumination_diameter_mm=p.illumination_diameter_mm,
        source_body_in_clean=any(r['kind']=='optical_source' for r in clean),
        named_optical_components=len(CATALOG),all_optical_ids_present_in_clean=True,
        bundle_solid_count=sum(r['kind']=='bundle' for r in clean),
        display_chief_ray_diameter_mm=2*b.chief_ray_display_radius_mm,
        fold_nominal_incidence_deg=q['fold_incidence_deg'],fold_deflection_deg=q['fold_deflection_deg'],
        fold_sample_incidence_range_deg=[min(fold_angles),max(fold_angles)],
        fold_nominal_footprint_projection_factor=1/math.cos(math.radians(q['fold_incidence_deg'])),
        folded_input_path_mm=q['folded_input_path_mm'],
        relocated_optics_vs_baseline=dict(pairs=world_pairs,clashes=world_clashes),
        spectral_paths_vs_baseline=baseline_ray_checks,external_paths_vs_relocated_optics=external_ray_checks,
        continuous_external_input_states=len(states),spectral_ray_count=len(spectra),wavelength_samples=12,
        plane_accepted_input_states=plane_accepted_count,finite_stop_rejected_input_states=len(rejected),
        all_samples_on_CCD=all(r['inside_active_area'] for r in spectra),
        wavelength_range_nm=[min(r['wavelength_nm'] for r in spectra),max(r['wavelength_nm'] for r in spectra)],
        clearance=clearance,surface_contacts=contacts,internal_optical_solid_clashes=clashes,
        camera_reflection_max_vector_error=max(r['camera_reflection_residual'] for r in spectra),
        fold_reflection_max_vector_error=max(r['fold_reflection_residual'] for r in spectra),
        grating_equation_max_residual=max(r['grating_equation_residual'] for r in spectra),
        point_slit_probe_max_collimation_deviation_urad=max(r['collimation_deviation_rad'] for r in point_probe)*1e6,
        display_alpha_min=min(r['color'][3] for r in parts.rows),acceptance_cone_solids_exported=0,
        no_mechanical_parts_in_clean=all(r['kind']!='mechanical' for r in clean),unit_tests_passed=15,
        files=files,full_system_mechanical_collision_release=False,factory_prescription_reconstructed=False,
        broadband_200_600_certified=False,spectral_resolution_or_psf_certified=False)
    assert validation['baseline_v003_step_unchanged'] and validation['v005_sources_unchanged'] and validation['v006_sources_unchanged'] and validation['v007_sources_unchanged']
    dump(out/'validation.json',validation); dump(out/'beam_parameters.json',asdict(b))
    dump(out/'mechanical_parameters_resolved.json',asdict(p))
    dump(out/'spectrometer_prescription_PROXY.json',q); dump(out/'spectral_rays_continuous.json',spectra)
    interface_keys={'FOLD':('fold','fold_normal'),'COLLIMATOR':('collimator','collimator_normal'),
                    'PRISM_FRONT':('prism_front','prism_axis'),'PRISM_BACK':('prism_back','prism_back_normal'),
                    'GRATING':('grating','grating_normal'),'CAMERA':('detector_mirror','camera_normal'),
                    'CCD':('detector_center','camera_axis')}
    dump(out/'optical_interfaces.json',dict(units='mm',global_datum='Unchanged v003 RF lower-surface centre',
        local_datum='Existing field-stop centre; incoming chief +Z, folded chief +X; right handed',
        interfaces={name:dict(local_point=q[pos],local_normal=q[normal],world_point=world(pose,q[pos]),world_normal=matrix(pose)@q[normal]) for name,(pos,normal) in interface_keys.items()}))
    dump(out/'external_specular_rays.json',rays); dump(out/'sampled_spot_spans_NOT_PSF.json',spot)
    dump(out/'component_manifest.json',[{k:v for k,v in r.items() if k!='shape'} for r in parts.rows])
    dump(out/'source_hashes.json',{f.name:digest(f) for f in ROOT.glob('*.py')})
    dump(out/'dependency_hashes.json',dict(v007=v007_hashes,v006=v006_hashes,v005=prior_hashes,v003=json.loads((BASE_BUILD/'source_hashes.json').read_text()),baseline_step=old_step_hash))
    dump(out/'unresolved_parameters.json',dict(factory='Internal geometry is our corrected functional design, not official factory STEP or prescription.',
        entrance='External field stop and spectrometer entrance are conditionally coincident; actual manufacturer adapter unknown.',
        detector='27.6 mm active square used; camera model, package and mounting interfaces remain unconfirmed.',
        dispersers='Prism dimensions/apex and echelle groove parameters remain design assumptions.',
        mirrors='R=800 mm spherical proxy: real surface trace, not aberration-corrected production design.',
        mechanics='Open spectrometer tray is a visualization/design placeholder, not factory housing or manufacturing release.',
        scope='Finite deterministic rays; no full phase-space throughput, coherent diffraction, PSF/ILS or 200-230 nm certification.',
        external='External v003 surfaces and fixed-index geometrical model preserved; this does not certify all external mechanical clearances.'))
    print(json.dumps({'output':str(out),'validation':validation},ensure_ascii=False),flush=True)

if __name__=='__main__': main()
