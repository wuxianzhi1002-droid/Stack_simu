"""Export exactly two STEP assemblies: full mechanism and clean optical version.

CAD + geometric-ray visualization, not the manufacturer's optical prescription.
"""
import hashlib,json,math,os,shutil,sys,uuid,subprocess
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]/'free_space_v003'/'stage04'
BASE_BUILD=BASE/'outputs'/'20260922T032941Z_f99f41'
sys.path.append(str(BASE))
import cadquery as cq
from src.parameters import load_parameters
from src.assembly import build_assembly
from src.preview import actor_for
from parameters import BeamParameters
from external_rays import generate,unit,matrix,world,reflection
from spectrometer_proxy import prescription,spectral_rays,caf2_index
from cad_geometry import cone,ray_envelope,disk,plate,prism,basis,vec

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def serial(v):
    if isinstance(v,np.ndarray): return v.tolist()
    if isinstance(v,np.generic): return v.item()
    raise TypeError(type(v).__name__)
def dump(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=serial)+'\n',encoding='utf-8')

class Parts:
    def __init__(self): self.rows=[]
    def add(self,name,shape,color,group,kind='functional_proxy',local_pose=None):
        if shape is None: return
        if local_pose is not None: shape=shape.moved(local_pose.location())
        if not shape.isValid() or shape.Volume()<=0: raise ValueError('Invalid shape '+name)
        if any(r['name']==name for r in self.rows): raise ValueError('Duplicate name')
        self.rows.append({'name':name,'shape':shape,'color':color,'group':group,'kind':kind})
    def assembly(self,name,rows):
        a=cq.Assembly(name=name); sub={}
        for r in rows:
            if r['group'] not in sub: sub[r['group']]=cq.Assembly(name=r['group'])
            sub[r['group']].add(r['shape'],name=r['name'],color=cq.Color(*r['color']))
        for s in sub.values(): a.add(s)
        return a

def render(rows,target,internal=False,pose=None):
    import vtk
    ren=vtk.vtkRenderer(); ren.SetBackground(.95,.965,.98)
    for row in rows:
        if internal and row['group'] not in ('SPECTROMETER_FUNCTIONAL_PROXY_NOT_FACTORY_CAD','SPECTRAL_RAYS_MODEL','SPEC_F10_ACCEPTANCE_NOT_FILLED'): continue
        if row['kind']=='mechanical' or row['group']=='ENCLOSURE_PROXY': continue
        ren.AddActor(actor_for(row['shape'],row['color']))
    texts=['v005 | clean optics + geometric ray envelopes',
           'GREEN: illumination  RED: specular ROI rays  CYAN: acceptance ONLY',
           'Spectrometer internals: functional proxy; not a factory prescription.']
    if internal: texts=['ARYELLE-family functional topology (not factory dimensions)',
                       'slit > fold > collimator > prism > echelle > prism > camera mirror > CCD',
                       'Coloured rays: 12 sampled wavelengths / orders; no measured spectral image.']
    for j,t in enumerate(texts):
        a=vtk.vtkTextActor(); a.SetInput(t); a.SetDisplayPosition(20,70-25*j)
        a.GetTextProperty().SetFontSize(20); a.GetTextProperty().SetColor(.12,.16,.22); ren.AddActor2D(a)
    camera=ren.GetActiveCamera()
    if internal:
        camera.SetPosition(*world(pose,(650,-580,500))); camera.SetFocalPoint(*world(pose,(0,20,240))); camera.SetViewUp(0,0,1)
    else: camera.SetPosition(950,-1300,1050); camera.SetFocalPoint(0,60,80); camera.SetViewUp(0,0,1)
    camera.ParallelProjectionOn(); ren.ResetCamera(); ren.ResetCameraClippingRange()
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(1650,1150); win.Render()
    filt=vtk.vtkWindowToImageFilter(); filt.SetInput(win); filt.ReadFrontBufferOff(); filt.Update()
    writer=vtk.vtkPNGWriter(); writer.SetFileName(str(target)); writer.SetInputConnection(filt.GetOutputPort()); writer.Write(); win.Finalize()

def main():
    for rel,h in json.loads((BASE_BUILD/'source_hashes.json').read_text()).items():
        if digest(BASE/rel)!=h: raise ValueError('v003 baseline source changed: '+rel)
    old_hash=digest(BASE_BUILD/'assembly.step')
    p=load_parameters(BASE_BUILD/'parameters_resolved.json'); b=BeamParameters(); m=build_assembly(p)
    print('Tracing specular rays on baseline surfaces...',flush=True)
    rays,failures=generate(m,p,b)
    if failures: raise ValueError(f'Unexpected ray tracing failures: {failures}')
    accepted=[r for r in rays if r['family']=='ROI_source_contour' and r['check']['passes_field_stop'] and r['check']['passes_receive_pupil']]
    if not accepted: raise ValueError('No rays transmitted through existing field stop')
    stop=m.get('FIELD_STOP').pose; axes=matrix(stop)
    angular=np.array([axes.T@r['output_direction'] for r in accepted])
    # Semi-angles around the central ray; not an energy-weighted NA or full plasma support.
    nas=np.sqrt(angular[:,0]**2+angular[:,1]**2)
    actual_radius=max(nas)*b.spec_focal_length_mm
    q=prescription(b); spectra=spectral_rays(q,b)
    if not all(s['inside_active_area'] for s in spectra): raise ValueError('Proxy spectral sample outside CCD')
    parts=Parts()
    clean_optics={'RF','WAFER','M1','M2','M3','BS','VIEWPORT_GLASS'}
    # Original large filled boxes do not reveal optics: replace only source/spectrometer
    # enclosures with named shell proxies in the full version; clean version omits them.
    for inst in m.instances:
        if inst.name in ('SPECTROMETER','SOURCE','CCD_RESERVATION'): continue
        kind='optical' if inst.name in clean_optics else 'mechanical'
        parts.add(inst.name+'__v003',inst.shape(),inst.part.color,'BASELINE_OPTICS' if kind=='optical' else 'BASELINE_MECHANICS',kind)
    for instname in ('SOURCE','SPECTROMETER'):
        inst=m.get(instname); bb=inst.part.shape.BoundingBox(); wall=2.
        inner=cq.Solid.makeBox(bb.xlen-2*wall,bb.ylen-2*wall,bb.zlen-2*wall,cq.Vector(bb.xmin+wall,bb.ymin+wall,bb.zmin+wall))
        shell=inst.part.shape.cut(inner)
        port=cq.Solid.makeCylinder(8,bb.zlen+4,cq.Vector(0,0,bb.zmin-2),cq.Vector(0,0,1))
        shell=shell.cut(port)
        parts.add(instname+'_HOLLOW_ENVELOPE_PROXY__v005',shell,(.7,.72,.76,.10),'ENCLOSURE_PROXY','mechanical',inst.pose)
    # Optical stops remain, commercial retaining barrels do not appear in clean version.
    for name,diam in [('ILLUM_AP',p.illumination_diameter_mm),('RECEIVE_AP',p.receive_pupil_mm),('FIELD_STOP',p.field_stop_diameter_mm),('SHUTTER',p.shutter_aperture_mm)]:
        outside=max(8.,diam+3); t=.05
        annulus=cq.Solid.makeCylinder(outside/2,t,(0,0,-t/2)).cut(cq.Solid.makeCylinder(diam/2,t+2,(0,0,-1-t/2)))
        label='COMMON_FIELD_STOP_AND_SPEC_ENTRANCE__CONDITIONAL' if name=='FIELD_STOP' else name+'_OPTICAL_APERTURE'
        parts.add(label,annulus,(.18,.21,.24,1),'CLEAN_OPTICAL_STOPS','clean_only',m.get(name).pose)
    source_pose=m.get('SOURCE').pose
    # The exact source dimensions are metadata; enlarge NO directions for this marker.
    source=cq.Solid.makeSphere(.05).scale(1)
    parts.add('PLASMA_CENTRE_MARKER__NOT_DISTRIBUTION',source,(1,.78,.10,1),'SOURCE_OPTICAL_DATUM','optical',source_pose)

    on_axis=[r for r in rays if r['family']=='illumination_boundary']
    central=next(r for r in rays if r['family']=='ROI_source_contour' and r['source_offset_mm']==(0,0) and r['wafer_target_mm']==(0,0))
    for family,records,pathkey,col in [('ILLUMINATION',on_axis,'illumination',(.08,.82,.25,b.illumination_opacity)),
                                       ('SPECULAR_ROI',accepted,'return',(1,.25,.06,.55))]:
        centres=central[pathkey]
        for j,(a,z) in enumerate(zip(centres,centres[1:])):
            body=ray_envelope(a,z,[r[pathkey][j] for r in records],[r[pathkey][j+1] for r in records])
            parts.add(f'{family}_ENVELOPE_{j:02d}__PROJECTED_RAY_HULL',body,col,'EXTERNAL_GEOMETRIC_BEAMS','beam')
    # Four true ray tracks give visible direction/shape even if STEP transparency is ignored.
    for k,r in enumerate([central]+accepted[::max(1,len(accepted)//4)][:4]):
        for j,(a,z) in enumerate(zip(r['return'],r['return'][1:])):
            parts.add(f'SPECULAR_RAY_{k:02d}_{j:02d}__DISPLAY_WIDTH',cone(a,z,b.line_radius_mm,b.line_radius_mm),(1,.12,.02,1),'EXTERNAL_GEOMETRIC_BEAMS','beam')

    # Acceptance is a different observable: a cone from ONE object point, not wafer scattering.
    ret=m.paths['return']; reduced=0.; media=(1,p.layout_fused_silica_index,1,p.layout_fused_silica_index,1,p.layout_fused_silica_index,1)
    radii=[.001]
    for j in range(7):
        reduced+=np.linalg.norm(np.asarray(ret[j+1])-ret[j])/media[j]
        radii.append(reduced*p.receive_object_na)
    radii += [p.receive_pupil_mm/2,.001]
    for j,(a,z) in enumerate(zip(ret,ret[1:])):
        parts.add(f'RECEIVE_ACCEPTANCE_{j:02d}__NOT_ACTUAL_LIGHT',cone(a,z,radii[j],radii[j+1]),(.02,.7,.95,b.acceptance_opacity),'RECEIVE_ACCEPTANCE_NOT_FILLED','beam')

    spec_group='SPECTROMETER_FUNCTIONAL_PROXY_NOT_FACTORY_CAD'
    def sp(name,shape,color=(.64,.71,.82,1),group=spec_group,kind='functional_proxy'):
        parts.add(name+'__v005_PROXY',shape,color,group,kind,stop)
    sf=q['fold']; sc=q['collimator']; sd=q['detector_mirror']
    fold_n=unit(unit(sf-q['slit'])-unit(sc-sf))
    sp('SPEC_FOLD_MIRROR',plate(sf,fold_n,basis(fold_n)[0],75,28,3))
    cn=unit(unit(sc-sf)-q['prism_axis'])
    # Spherical sag solids identify powered mirrors; radius is a paraxial proxy, not a factory surface.
    for name,centre,norm in [('SPEC_COLLIMATOR_F400',sc,cn),('SPEC_CAMERA_MIRROR_F400',sd,q['camera_normal'])]:
        r=b.spec_mirror_diameter_mm/2
        blank=cq.Solid.makeCylinder(r,6,vec(centre-unit(norm)*5),vec(norm))
        sphere=cq.Solid.makeSphere(2*b.spec_focal_length_mm,vec(centre+unit(norm)*2*b.spec_focal_length_mm))
        shape=blank.cut(sphere)
        sp(name,shape)
    sp('SPEC_CAF2_CROSS_DISPERSER_DOUBLE_PASS',prism(q,b),(.2,.85,.95,.25))
    sp('SPEC_ECHELLE_GRATING_31p6_LPM_ASSUMED',plate(q['grating'],-q['grating_normal'],q['grating_tangent'],b.spec_grating_width_mm,b.spec_grating_height_mm,5),(.80,.65,.23,1))
    # Sparse groove indicator lines, explicitly NOT actual groove pitch or blaze facets.
    for j in range(-5,6):
        origin=q['grating']+q['grating_tangent']*j*8+q['grating_normal']*.06
        sp(f'GRATING_GROOVE_DIRECTION_MARKER_{j+5:02d}',cone(origin-q['grating_groove']*22,origin+q['grating_groove']*22,.07,.07),(.27,.22,.08,1))
    sp('CCD_ACTIVE_27p6x27p6_2048x2048_NO_CAMERA_MODEL',plate(q['detector_center'],q['camera_axis'],q['detector_x'],b.ccd_active_width_mm,b.ccd_active_height_mm,b.ccd_proxy_thickness_mm),(.11,.17,.24,1))
    # Actual sampled input angular support; pupil does NOT automatically grow to f/10.
    slit=q['slit']; spec_pupil=b.spec_focal_length_mm/(2*b.spec_f_number)
    chain=[slit,sf,sc]
    actual_r=[.025,.025+actual_radius*b.spec_fold_z_mm/b.spec_focal_length_mm,.025+actual_radius]
    accept_r=[.025,b.spec_fold_z_mm/(2*b.spec_f_number),spec_pupil]
    for j,(a,z) in enumerate(zip(chain,chain[1:])):
        sp(f'SPEC_ACTUAL_INPUT_SUPPORT_{j}',cone(a,z,actual_r[j],actual_r[j+1]),(1,.32,.10,.6),'SPECTRAL_RAYS_MODEL','beam')
        sp(f'SPEC_F10_ACCEPTANCE_{j}_NOT_FILLED',cone(a,z,accept_r[j],accept_r[j+1]),(.03,.68,.95,.10),'SPEC_F10_ACCEPTANCE_NOT_FILLED','beam')
    center=q['central_path']['points']+[q['detector_mirror'],q['detector_center']]
    for j,(a,z) in enumerate(zip(center,center[1:])):
        rr=spec_pupil if j<len(center)-2 else .025
        sp(f'SPEC_F10_ACCEPTANCE_OUT_{j}',cone(a,z,spec_pupil,rr),(.03,.68,.95,.07),'SPEC_F10_ACCEPTANCE_NOT_FILLED','beam')
    palette={95:(1,.42,.04,.75),140:(.56,.2,.95,.75),200:(.10,.4,1,.75),240:(.02,.8,.8,.75)}
    for k,r in enumerate(spectra):
        pts=r['points']; col=palette[r['order']]
        for j,(a,z) in enumerate(zip(pts,pts[1:])):
            # Show full small real-input angular support for the middle wavelength of each order.
            radius=actual_radius if r['fraction']==0 else .08
            end_radius=.025 if j==len(pts)-2 else radius
            sp(f'ORDER_{r["order"]}_LAMBDA_{r["wavelength_nm"]:.3f}nm_{j}',cone(a,z,radius,end_radius),col,'SPECTRAL_RAYS_MODEL','beam')
        marker=q['detector_center']+q['detector_x']*r['detector_xy_mm'][0]+q['detector_y']*r['detector_xy_mm'][1]-q['camera_axis']*.08
        sp(f'CCD_ORDER_{r["order"]}_SPOT_{k:02d}_MARKER_NOT_PSF',disk(marker,-q['camera_axis'],.35,.10),(*col[:3],1),'SPECTRAL_RAYS_MODEL','beam')

    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    output=ROOT/'outputs'/stamp; output.mkdir(parents=True,exist_ok=False)
    scratch=Path(os.environ['LOCALAPPDATA'])/'Temp'/'.ansys'/'cq4'/'v005'/stamp; scratch.mkdir(parents=True,exist_ok=False)
    run=subprocess.run([sys.executable,'-m','unittest','test_models','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (output/'unit_test_results.txt').write_text(run.stdout+run.stderr,encoding='utf-8'); run.check_returncode()
    prism_shape=prism(q,b)
    prism_checks=[]
    for ray in spectra:
        for first,last in [(1,2),(4,5)]:
            midpoint=(ray['points'][first]+ray['points'][last])/2
            prism_checks.append(prism_shape.isInside(vec(midpoint),1e-6))
    assert all(prism_checks), 'Prism BRep and forward/reverse refraction geometry disagree'
    full_rows=[r for r in parts.rows if r['kind']!='clean_only']
    clean_rows=[r for r in parts.rows if r['kind']!='mechanical']
    outputs={}
    print(f'Exporting {len(full_rows)} full / {len(clean_rows)} clean instances...',flush=True)
    for name,rows in [('full_system_beam_states.step',full_rows),('clean_optics_beam_states.step',clean_rows)]:
        assembly=parts.assembly(name[:-5]+'__v005',rows); temp=scratch/name
        assembly.save(str(temp),exportType='STEP',mode='default')
        check=cq.importers.importStep(str(temp)).val()
        expected=sum(len(r['shape'].Solids()) for r in rows)
        assert check.isValid() and len(check.Solids())==expected
        shutil.copy2(temp,output/name)
        outputs[name]={'instances':len(rows),'solids':expected,'valid_readback':True,'sha256':digest(output/name)}
    for name,internal in [('clean_optics_preview.png',False),('spectrometer_internal_preview.png',True)]:
        render(clean_rows,scratch/name,internal,stop); shutil.copy2(scratch/name,output/name)
    test={
        'baseline_step_unchanged':digest(BASE_BUILD/'assembly.step')==old_hash,
        'ray_count':len(rays),'ray_failures':failures,'accepted_ROI_contour_samples':len(accepted),
        'note_acceptance_fraction':'Deterministic boundary samples, NOT throughput probability',
        'ROI_pupil_radius_max_mm':max(r['check']['pupil_radius_mm'] for r in rays if r['family']=='ROI_source_contour'),
        'sampled_image_side_na_max':float(max(nas)),'sampled_spec_pupil_diameter_mm':2*actual_radius,
        'rated_spec_pupil_diameter_mm':2*spec_pupil,'focal_length_folded_input_mm':float(np.linalg.norm(sf-slit)+np.linalg.norm(sc-sf)),
        'spectral_sample_count':len(spectra),'all_spectral_samples_on_CCD':all(r['inside_active_area'] for r in spectra),
        'grating_equation_max_residual':max(abs(r['grating_equation_residual']) for r in spectra),
        'double_pass_prism_midpoints_inside_BRep':all(prism_checks),
        'unit_test_returncode':run.returncode,
        'no_mechanical_parts_in_clean':all(r['kind']!='mechanical' for r in clean_rows),
        'files':outputs,'mechanical_collision_certified':False,'factory_prescription_reconstructed':False,
        'broadband_200_600_certified':False,
    }
    assert test['baseline_step_unchanged'] and test['no_mechanical_parts_in_clean']
    dump(output/'validation.json',test); dump(output/'beam_parameters.json',asdict(b)); dump(output/'external_specular_rays.json',rays)
    dump(output/'spectrometer_prescription_PROXY.json',q); dump(output/'spectral_rays_PROXY.json',spectra)
    dump(output/'component_manifest.json',[{k:v for k,v in r.items() if k!='shape'} for r in parts.rows])
    dump(output/'source_hashes.json',{f.name:digest(f) for f in ROOT.glob('*.py')})
    dump(output/'unresolved_parameters.json',{'factory_internal_prescription':'NOT_PUBLIC',
        'ccd_manufacturer_model_package':'NOT_CONFIRMED; only Setup 3 pixel count and active area public',
        'grating':'31.6 grooves/mm and R2 incidence are our illustrative values, not LTB specifications',
        'prism':'Topology and historical CaF2 supported; apex, dimensions, melt, current configuration unconfirmed',
        'mirrors':'400mm nominal effective optics; positions and spherical proxy shapes NOT factory prescriptions',
        'entrance':'Field stop conditionally co-located with instrument slit. Factory SMA/free-space adapter remains unresolved',
        '200_to_230_nm':'No CaF2 extrapolation: internal sample rays limited to material-model supported wavelengths',
        'mechanical':'New internal functional optics and shells are not manufacturing or collision released'})
    print(json.dumps({'output':str(output),'validation':test},ensure_ascii=False),flush=True)

if __name__=='__main__': main()
