import itertools,math
from dataclasses import replace
from .core import vec,unit
from .parts import rf_cell
from .vendor_models.optics import reference_flat
from .layout import layout,reflect

def validate_model(model,p,collision_check=True):
    shapes={i.name:i.shape() for i in model.instances}
    invalid=[name for name,s in shapes.items() if not s.isValid() or not s.Solids() or s.Volume()<=0]
    if invalid: raise ValueError(f'Invalid or empty parts: {invalid}')
    frame_failures=[]
    for i in model.instances:
        for key,f in i.world_frames().items():
            x,z=vec(f.x),vec(f.z)
            if abs(x.Length-1)>1e-7 or abs(z.Length-1)>1e-7 or abs(x.dot(z))>1e-7:
                frame_failures.append((i.name,key))
    if frame_failures: raise ValueError(f'Non-orthonormal frames: {frame_failures}')
    gap=shapes['RF'].BoundingBox().zmin-shapes['WAFER'].BoundingBox().zmax
    assert abs(gap-p.gap_mm)<1e-7,(gap,p.gap_mm)
    assert shapes['RF_CELL'].BoundingBox().zmin>0
    for j in (1,2,3):
        assert shapes[f'RF_PAD_{j}'].BoundingBox().zmin>0
        lower=model.get(f'RF_HANGER_{j}').world_frames()['lower'].origin
        mount=model.get('RF_CELL').world_frames()[f'hanger_{j}'].origin
        assert (vec(lower)-vec(mount)).Length<1e-7
    for name in ('M1','M2','M3'):
        a=model.get(name).world_frames(); b=model.get(name+'_UPA').world_frames()
        for j in (1,2,3): assert (vec(a[f'mount_{j}'].origin)-vec(b[f'mount_{j}'].origin)).Length<1e-7
    # OAP optical law at centre, including reverse use on M3.
    optical=[]
    for name in ('M1','M2','M3'):
        pose=model.get(name).pose
        normal=pose.direction(unit((-1,0,1)))
        incoming=pose.direction((1,0,0)) if name!='M3' else pose.direction((0,0,-1))
        outgoing=pose.direction((0,0,1)) if name!='M3' else pose.direction((-1,0,0))
        error=(reflect(incoming,normal)-outgoing).Length
        assert error<1e-10
        optical.append({'mirror':name,'reflection_vector_error':error})
    collisions=[]; errors=[]; candidates=0
    if collision_check:
        boxes={n:s.BoundingBox() for n,s in shapes.items()}
        for a,b in itertools.combinations(model.instances,2):
            aa,bb=boxes[a.name],boxes[b.name]
            if any(min(getattr(aa,c+'max'),getattr(bb,c+'max'))-max(getattr(aa,c+'min'),getattr(bb,c+'min'))<=1e-6 for c in 'xyz'): continue
            candidates+=1
            try:
                v=abs(shapes[a.name].intersect(shapes[b.name]).Volume())
                if v>p.collision_volume_tolerance_mm3:
                    collisions.append({'a':a.name,'b':b.name,'overlap_mm3':v,'classification':'unresolved_nominal_interference'})
            except Exception as exc: errors.append({'a':a.name,'b':b.name,'error':str(exc)})
    return {'valid_parts':len(shapes),'all_shapes_valid':not invalid,'all_frames_orthonormal':not frame_failures,
      'measured_gap_mm':gap,'rf_holder_below_reference_plane':False,'oap_mount_pairs_aligned':True,
      'oap_central_reflection_checks':optical,'collision_screen_performed':collision_check,
      'collision_candidate_pairs':candidates,'interferences':collisions,'collision_errors':errors,
      'manufacturing_release':False,'pressure_vessel_certified':False,'broadband_raytrace_certified':False}

def parameter_regression(p):
    checks=[]
    base_rf=reference_flat(p); base_cell=rf_cell.build(p)
    changed=replace(p,rf_diameter_mm=p.rf_diameter_mm+1,rf_cell_inner_diameter_mm=p.rf_cell_inner_diameter_mm+1,
                    gap_mm=.15,rf_wedge_deg=.3,field_stop_diameter_mm=.04)
    changed.validate(); r=reference_flat(changed); c=rf_cell.build(changed)
    assert set(base_rf.frames)==set(r.frames)
    assert set(base_cell.frames)==set(c.frames)
    assert r.shape.isValid() and c.shape.isValid()
    assert abs(r.shape.BoundingBox().xlen-changed.rf_diameter_mm)<1e-6
    assert abs(changed.roi_diameter_mm-.16)<1e-9
    poses,paths,_=layout(changed)
    assert abs(paths['return'][0][2]+.15)<1e-9
    checks.append('RF diameter/wedge + cell bore + gap + field stop changed; BReps and named frames retained')
    try: replace(p,rf_cell_bottom_z_mm=-.1).validate()
    except ValueError: checks.append('negative RF-holder clearance rejected')
    else: raise AssertionError('invalid clearance accepted')
    try: replace(p,chamber_inner_diameter_mm=250).validate()
    except ValueError: checks.append('undersized chamber rejected')
    else: raise AssertionError('invalid chamber accepted')
    return checks
