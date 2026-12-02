"""Rebuild two corrected, high-contrast STEP assemblies without native CAD apps.

Pinned v003 mechanical baseline + read-only v005 external geometric tracer.
Internal layout is a new verifiable functional design, NOT an LTB prescription.
"""
import hashlib,json,math,os,shutil,sys,subprocess,uuid
from dataclasses import asdict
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
from spectrometer_model import prescription,spectral_rays,optical_solids,check_obstructions,check_surface_contacts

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

def render(rows,target,pose,q,internal=False):
    import vtk
    ren=vtk.vtkRenderer(); ren.SetBackground(.96,.97,.985)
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
        camera.SetPosition(*world(pose,(600,900,-320)))
        camera.SetFocalPoint(*world(pose,(0,25,215)))
        camera.SetViewUp(*(matrix(pose)@np.array((0.,0.,1.))))
    else:
        camera.SetPosition(950,-1300,1050); camera.SetFocalPoint(0,60,80); camera.SetViewUp(0,0,1)
    camera.ParallelProjectionOn(); ren.ResetCamera(); camera.Zoom(.90); ren.ResetCameraClippingRange()
    text=vtk.vtkTextActor()
    text.SetInput('v006 | ACTUAL SURFACE INTERSECTIONS | not a factory prescription' if internal else 'v006 | HIGH-CONTRAST CLEAN OPTICS | green illumination / red return')
    text.SetDisplayPosition(24,20); text.GetTextProperty().SetFontSize(21); text.GetTextProperty().SetColor(.12,.15,.19)
    ren.AddActor2D(text)
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(1750,1250); win.Render()
    if internal:
        labels=[('ENTRANCE','slit',(20,-30)),('FOLD','fold',(50,-20)),
                ('COLLIMATOR','collimator',(-225,10)),('CaF2 PRISM','prism_center',(-230,50)),
                ('ECHELLE','grating',(-165,-35)),('CAMERA MIRROR','detector_mirror',(65,15)),
                ('CCD','detector_center',(55,30))]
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
    fig,axs=plt.subplots(1,2,figsize=(14,8),constrained_layout=True)
    for ax,axis,label in zip(axs,(0,1),('local X (mm)','local Y (mm)')):
        for r in spectra:
            if r['pupil_sample']!=0: continue
            pts=np.array(r['points']); ax.plot(pts[:,axis],pts[:,2],color=PALETTE[r['order']][:3],lw=.9,alpha=.9)
        for name,key in [('Slit','slit'),('Fold','fold'),('Collimator','collimator'),('Prism (2 passes)','prism_center'),('Echelle','grating'),('Camera','detector_mirror'),('CCD','detector_center')]:
            p=q[key]; ax.scatter(p[axis],p[2],s=45,color='#273646',zorder=5)
            ax.annotate(name,(p[axis],p[2]),xytext=(8,8),textcoords='offset points',fontsize=10)
        ax.set_xlabel(label); ax.set_ylabel('local Z (mm)'); ax.grid(alpha=.2); ax.set_aspect('equal','datalim')
    fig.suptitle('v006 - two orthogonal projections of computed rays\n3D projections can overlap; solid-intersection checks are performed in 3D',fontsize=15)
    fig.savefig(target,dpi=170); plt.close(fig)

def main():
    for rel,h in json.loads((BASE_BUILD/'source_hashes.json').read_text()).items():
        assert digest(BASE/rel)==h,'Baseline source drift: '+rel
    prior_build=PREVIOUS/'outputs'/'20260922T100225Z_03e240'
    for rel,h in json.loads((prior_build/'source_hashes.json').read_text()).items():
        assert digest(PREVIOUS/rel)==h,'v005 dependency drift: '+rel
    old_step_hash=digest(BASE_BUILD/'assembly.step')
    prior_hashes={f.name:digest(f) for f in PREVIOUS.glob('*.py')}
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    out=ROOT/'outputs'/stamp; out.mkdir(parents=True,exist_ok=False)
    scratch=Path(os.environ['LOCALAPPDATA'])/'Temp'/'.ansys'/'cq4'/'v006'/stamp
    scratch.mkdir(parents=True,exist_ok=False)
    p=load_parameters(BASE_BUILD/'parameters_resolved.json'); b=BeamParameters(); m=build_assembly(p)
    rays,failures=generate(m,p,b); assert not failures,failures
    accepted=[r for r in rays if r['family']=='ROI_source_contour' and r['check']['passes_field_stop'] and r['check']['passes_receive_pupil']]
    accepted.sort(key=lambda r:sum(v*v for v in r['source_offset_mm'])+sum(v*v for v in r['wafer_target_mm']))
    pose=m.get('FIELD_STOP').pose
    states=[dict(origin=local(pose,r['return'][-1]),direction=matrix(pose).T@r['output_direction']) for r in accepted]
    q=prescription(b); spectra=spectral_rays(q,b,input_states=states); solids=optical_solids(q,b)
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

    parts=Parts(); optics={'RF','WAFER','M1','M2','M3','BS','VIEWPORT_GLASS'}
    for inst in m.instances:
        if inst.name in ('SOURCE','SPECTROMETER','CCD_RESERVATION'): continue
        kind='optical' if inst.name in optics else 'mechanical'
        color=(*inst.part.color[:3],1.)
        if inst.name in ('M1','M2','M3'): color=(.24,.39,.57,1.)
        if inst.name in ('RF','BS','VIEWPORT_GLASS'): color=(.22,.62,.70,.85)
        if inst.name=='WAFER': color=(.15,.19,.25,1.)
        parts.add(inst.name+'__v003_GEOMETRY_v006_STYLE',inst.shape(),color,'BASELINE_OPTICS' if kind=='optical' else 'BASELINE_MECHANICS',kind)
    # Source enclosure: opaque open cutaway, NOT a transparent filled block.
    source=m.get('SOURCE'); bb=source.part.shape.BoundingBox(); wall=2.
    inner=cq.Solid.makeBox(bb.xlen-2*wall,bb.ylen-2*wall,bb.zlen-2*wall,cq.Vector(bb.xmin+wall,bb.ymin+wall,bb.zmin+wall))
    shell=source.part.shape.cut(inner)
    opening=cq.Solid.makeBox(bb.xlen+2,bb.ylen+2,bb.zlen/2+2,cq.Vector(bb.xmin-1,bb.ymin-1,(bb.zmin+bb.zmax)/2))
    shell=shell.cut(opening)
    port=cq.Solid.makeCylinder(8,bb.zlen+4,cq.Vector(0,0,bb.zmin-2),cq.Vector(0,0,1))
    parts.add('SOURCE_OPAQUE_CUTAWAY_PROXY',shell.cut(port),(.30,.34,.40,1.),'CUTAWAY_ENCLOSURES','mechanical',source.pose)
    # No claim to fit a factory instrument body. A simple open design tray is
    # sized from the corrected optics; no screw patterns or fabricated mounts.
    all_optics=cq.Compound.makeCompound(list(solids.values())); bb=all_optics.BoundingBox()
    xmin,xmax=bb.xmin-12,bb.xmax+12; ymin=bb.ymin-12; zmin,zmax=-12,bb.zmax+12
    tray=cq.Solid.makeBox(xmax-xmin,3,zmax-zmin,cq.Vector(xmin,ymin-3,zmin))
    parts.add('SPECTROMETER_OPEN_DESIGN_TRAY_NOT_FACTORY_BODY',tray,(.30,.34,.40,1.),'CUTAWAY_ENCLOSURES','mechanical',pose)
    for name,diam in [('ILLUM_AP',p.illumination_diameter_mm),('RECEIVE_AP',p.receive_pupil_mm),('FIELD_STOP',p.field_stop_diameter_mm),('SHUTTER',p.shutter_aperture_mm)]:
        ring=cq.Solid.makeCylinder(max(8.,diam+3)/2,.05,(0,0,-.025)).cut(cq.Solid.makeCylinder(diam/2,2.05,(0,0,-1.025)))
        parts.add(name+'_OPTICAL_STOP_CONDITIONAL_INTERFACE',ring,(.10,.13,.16,1.),'CLEAN_STOPS','clean_only',m.get(name).pose)
    # Non-opaque volumes would hide overlaps. Use true sampled boundary tracks
    # and centre rays instead; all tube diameters below are display-only.
    illumination=[r for r in rays if r['family']=='illumination_boundary'][::4]
    illumination.insert(0,accepted[0])
    for family,records,key,color in [('ILLUMINATION',illumination,'illumination',(.03,.59,.15,1.)),('RETURN',accepted[::max(1,len(accepted)//5)],'return',(.93,.08,.02,1.))]:
        for k,r in enumerate(records):
            for j,(a,z) in enumerate(zip(r[key],r[key][1:])):
                parts.add(f'{family}_SAMPLE_{k:02d}_SEG_{j:02d}__DISPLAY_WIDTH',cone(a,z,.13,.13),color,'EXTERNAL_RAY_BOUNDARIES','ray')
    colors={'FOLD':(.27,.43,.65,1.),'COLLIMATOR':(.27,.43,.65,1.),'CAMERA':(.27,.43,.65,1.),
            'PRISM':(.08,.65,.69,.85),'GRATING':(.86,.62,.12,1.),'CCD':(.08,.11,.16,1.)}
    for name,s in solids.items(): parts.add('SPEC_'+name+'__v006_FUNCTIONAL_PROXY',s,colors[name],'SPEC_OPTICS_NOT_FACTORY_CAD','optical',pose)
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
            radius=.13 if r['pupil_sample']==0 else .07
            color=PALETTE[r['order']] if j>=4 else (.93,.08,.02,1.)
            parts.add(f'SPEC_M{r["order"]}_L{r["wavelength_nm"]:.3f}_P{r["pupil_sample"]}_S{j}__DISPLAY_WIDTH',cone(a,z,radius,radius),color,'SPEC_TRACED_RAYS','ray',pose)
    # CCD spot markers kept small and named display-only. Do not draw pretend PSFs.
    for r in spectra:
        if r['pupil_sample']!=0: continue
        center=r['points'][-1]-q['camera_axis']*.12
        parts.add(f'CCD_MARKER_M{r["order"]}_L{r["wavelength_nm"]:.3f}__NOT_PSF',cq.Solid.makeSphere(.25,vec(center),angleDegrees1=-90,angleDegrees2=90),PALETTE[r['order']],'SPEC_TRACED_RAYS','marker',pose)

    test=subprocess.run([sys.executable,'-m','unittest','test_models','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (out/'unit_test_results.txt').write_text(test.stdout+test.stderr,encoding='utf-8'); test.check_returncode()
    full=[r for r in parts.rows if r['kind']!='clean_only']; clean=[r for r in parts.rows if r['kind']!='mechanical']
    files={}
    for name,rows in [('full_system_corrected_high_contrast.step',full),('clean_optics_corrected_high_contrast.step',clean)]:
        print('Exporting and reading back '+name,flush=True)
        path=scratch/name; parts.assembly(name[:-5]+'__v006',rows).save(str(path),exportType='STEP',mode='default')
        shape=cq.importers.importStep(str(path)).val(); expected=sum(len(r['shape'].Solids()) for r in rows)
        assert shape.isValid() and len(shape.Solids())==expected
        shutil.copy2(path,out/name)
        files[name]=dict(instances=len(rows),solids=expected,valid_readback=True,bytes=(out/name).stat().st_size,sha256=digest(out/name))
    print('Rendering high-contrast views...',flush=True)
    for name,internal in [('clean_optics_preview.png',False),('spectrometer_internal_preview.png',True)]:
        render(clean,scratch/name,pose,q,internal); shutil.copy2(scratch/name,out/name)
    ray_diagram(spectra,q,scratch/'spectrometer_ray_projections.png'); shutil.copy2(scratch/'spectrometer_ray_projections.png',out/'spectrometer_ray_projections.png')
    point_probe=spectral_rays(q,b,pupil_radius_mm=max(np.linalg.norm(s['direction'][:2]) for s in states)*b.spec_focal_length_mm)
    spot=[]
    for order in b.spectral_orders:
        for fraction in b.fractional_order_samples:
            coords=np.array([r['detector_xy_mm'] for r in spectra if r['order']==order and r['fraction']==fraction])
            spot.append(dict(order=order,fraction=fraction,centroid_mm=coords.mean(axis=0),full_span_xy_mm=np.ptp(coords,axis=0)))
    validation=dict(baseline_v003_step_unchanged=digest(BASE_BUILD/'assembly.step')==old_step_hash,
        v005_sources_unchanged=prior_hashes=={f.name:digest(f) for f in PREVIOUS.glob('*.py')},
        continuous_external_input_states=len(states),spectral_ray_count=len(spectra),wavelength_samples=12,
        all_samples_on_CCD=all(r['inside_active_area'] for r in spectra),
        wavelength_range_nm=[min(r['wavelength_nm'] for r in spectra),max(r['wavelength_nm'] for r in spectra)],
        clearance=clearance,surface_contacts=contacts,internal_optical_solid_clashes=clashes,
        camera_reflection_max_vector_error=max(r['camera_reflection_residual'] for r in spectra),
        fold_reflection_max_vector_error=max(r['fold_reflection_residual'] for r in spectra),
        grating_equation_max_residual=max(r['grating_equation_residual'] for r in spectra),
        point_slit_probe_max_collimation_deviation_urad=max(r['collimation_deviation_rad'] for r in point_probe)*1e6,
        display_alpha_min=min(r['color'][3] for r in parts.rows),acceptance_cone_solids_exported=0,
        no_mechanical_parts_in_clean=all(r['kind']!='mechanical' for r in clean),unit_tests_passed=10,
        files=files,full_system_mechanical_collision_release=False,factory_prescription_reconstructed=False,
        broadband_200_600_certified=False,spectral_resolution_or_psf_certified=False)
    assert validation['baseline_v003_step_unchanged'] and validation['v005_sources_unchanged']
    dump(out/'validation.json',validation); dump(out/'beam_parameters.json',asdict(b))
    dump(out/'spectrometer_prescription_PROXY.json',q); dump(out/'spectral_rays_continuous.json',spectra)
    dump(out/'external_specular_rays.json',rays); dump(out/'sampled_spot_spans_NOT_PSF.json',spot)
    dump(out/'component_manifest.json',[{k:v for k,v in r.items() if k!='shape'} for r in parts.rows])
    dump(out/'source_hashes.json',{f.name:digest(f) for f in ROOT.glob('*.py')})
    dump(out/'dependency_hashes.json',dict(v005=prior_hashes,v003=json.loads((BASE_BUILD/'source_hashes.json').read_text()),baseline_step=old_step_hash))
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
