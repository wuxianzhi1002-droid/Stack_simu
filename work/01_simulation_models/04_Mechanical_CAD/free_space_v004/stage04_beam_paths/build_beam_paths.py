"""Add named optical-path display solids to the verified v003 assembly.

Run with the CadQuery environment used for v003. Never overwrites a build.
Display cylinders/arrows are not beam envelopes or manufactured components.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from datetime import datetime, timezone
import uuid

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / 'free_space_v003' / 'stage04'
BASE_BUILD = BASE / 'outputs' / '20260922T032941Z_f99f41'
sys.path.insert(0, str(BASE))
import cadquery as cq
from src.assembly import build_assembly
from src.parameters import load_parameters
from src.preview import actor_for

DISPLAY_RADIUS_MM = 0.65
ARROW_RADIUS_MM = 2.0
ARROW_LENGTH_MM = 7.0
COLORS = {'illumination': (0.02, 0.78, 0.20, 1), 'return': (1.0, 0.12, 0.03, 1)}
HIDDEN_PREVIEW_GROUPS = {'base', 'parked_accessories', 'off_table_equipment', 'unresolved_interfaces'}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def render_preview(model, overlays, target):
    import vtk
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(.94, .96, .98)
    for inst in model.instances:
        if inst.group in HIDDEN_PREVIEW_GROUPS or inst.name in ('CHAMBER', 'LID'):
            continue
        renderer.AddActor(actor_for(inst.shape(), inst.part.color))
    for _, shape, color in overlays:
        renderer.AddActor(actor_for(shape, color))
    for text, color, y in [
        ('v004 optical paths | chamber / lid / base hidden', (.10,.15,.20), 75),
        ('GREEN: illumination to wafer    RED: wafer return to field stop', (.10,.15,.20), 45),
        ('Path thickness / arrows are display aids, NOT physical beam envelopes.', (.10,.15,.20), 15),
    ]:
        actor = vtk.vtkTextActor()
        actor.SetInput(text)
        actor.SetDisplayPosition(20, y)
        actor.GetTextProperty().SetFontSize(21)
        actor.GetTextProperty().SetColor(*color)
        renderer.AddActor2D(actor)
    camera = renderer.GetActiveCamera()
    camera.SetPosition(950, -1300, 1050)
    camera.SetFocalPoint(0, 60, 80)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    renderer.ResetCamera()
    renderer.ResetCameraClippingRange()
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.AddRenderer(renderer)
    window.SetSize(1600, 1100)
    window.Render()
    image = vtk.vtkWindowToImageFilter()
    image.SetInput(window)
    image.ReadFrontBufferOff()
    image.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(target))
    writer.SetInputConnection(image.GetOutputPort())
    writer.Write()
    window.Finalize()

def main():
    # Pin source and geometry to the verified delivered assembly, not a later edit.
    hashes = json.loads((BASE_BUILD / 'source_hashes.json').read_text(encoding='utf-8'))
    for relative, expected in hashes.items():
        if digest(BASE / relative) != expected:
            raise RuntimeError(f'Baseline source changed: {relative}; review before extending the assembly')
    original_step_hash = digest(BASE_BUILD / 'assembly.step')
    params = load_parameters(BASE_BUILD / 'parameters_resolved.json')
    model = build_assembly(params)
    prior = json.loads((BASE_BUILD / 'assembly_manifest.json').read_text(encoding='utf-8'))
    assert len(prior) == len(model.instances)
    for record, instance in zip(prior, model.instances):
        assert record['instance'] == instance.name
        assert record['placement'] == json.loads(json.dumps(instance.pose.to_dict()))
        assert abs(instance.part.shape.Volume(1e-9) / record['volume_mm3'] - 1) < 1e-8
    old_paths = json.loads((BASE_BUILD / 'optical_layout.json').read_text(encoding='utf-8'))['paths_mm']
    assert json.loads(json.dumps(model.paths)) == old_paths

    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '_' + uuid.uuid4().hex[:6]
    output = ROOT / 'outputs' / stamp
    output.mkdir(parents=True, exist_ok=False)
    scratch = Path(os.environ['LOCALAPPDATA']) / 'Temp' / '.ansys' / 'cq4' / 'beam_export' / stamp
    scratch.mkdir(parents=True, exist_ok=False)

    overlays = []
    segment_records = []
    paths_assembly = cq.Assembly(name='OPTICAL_PATHS__DISPLAY_ONLY__v004')
    for key, points in model.paths.items():
        branch = cq.Assembly(name=('ILLUMINATION_GREEN' if key == 'illumination' else 'WAFER_RETURN_RED'))
        for index, (start, end) in enumerate(zip(points, points[1:]), 1):
            a, b = cq.Vector(*start), cq.Vector(*end)
            displacement = b - a
            length = displacement.Length
            if length <= 1e-8:
                raise ValueError('Zero-length optical segment')
            axis = displacement.normalized()
            shaft = cq.Solid.makeCylinder(DISPLAY_RADIUS_MM, length, a, axis)
            assert shaft.isValid() and shaft.Volume() > 0
            name = f'{key.upper()}_SEGMENT_{index:02d}__DISPLAY_ONLY'
            branch.add(shaft, name=name, color=cq.Color(*COLORS[key]))
            overlays.append((name, shaft, COLORS[key]))
            segment_records.append({'branch': key, 'segment': index, 'start_mm': start,
                                    'end_mm': end, 'length_mm': length})
            # Do not artificially expand the 100 um cavity or short glass traversals.
            if length > 35:
                arrow = cq.Solid.makeCone(ARROW_RADIUS_MM, 0, ARROW_LENGTH_MM, a + displacement * .60, axis)
                assert arrow.isValid()
                arrow_name = f'{key.upper()}_DIRECTION_{index:02d}__DISPLAY_ONLY'
                branch.add(arrow, name=arrow_name, color=cq.Color(*COLORS[key]))
                overlays.append((arrow_name, arrow, COLORS[key]))
        paths_assembly.add(branch)

    full = cq.Assembly(name='FS_RF_ASM_001__v004_WITH_OPTICAL_PATHS')
    full.add(model.cadquery(), name='MECHANICAL_BASELINE_v003')
    full.add(paths_assembly)
    view = cq.Assembly(name='FS_RF_v004__OPTICAL_CUTAWAY_VIEW')
    for instance in model.instances:
        if instance.group in HIDDEN_PREVIEW_GROUPS or instance.name in ('CHAMBER', 'LID'):
            continue
        view.add(instance.part.shape, name=f'{instance.name}__{instance.part.number}',
                 loc=instance.pose.location(), color=cq.Color(*instance.part.color))
    view.add(paths_assembly)
    results = {}
    for filename, assembly in [('assembly_with_beam_paths.step', full),
                               ('optical_cutaway_with_beam_paths.step', view),
                               ('beam_paths_only.step', paths_assembly)]:
        temp = scratch / filename
        assembly.save(str(temp), exportType='STEP', mode='default')
        loaded = cq.importers.importStep(str(temp)).val()
        assert loaded.isValid()
        solids = len(loaded.Solids())
        expected = len(overlays) + (len(model.instances) if assembly is full else
                    sum(i.group not in HIDDEN_PREVIEW_GROUPS and i.name not in ('CHAMBER','LID') for i in model.instances) if assembly is view else 0)
        assert solids == expected, (filename, solids, expected)
        shutil.copy2(temp, output / filename)
        assert digest(temp) == digest(output / filename)
        results[filename] = {'sha256': digest(temp), 'solid_count': solids, 'step_readback_valid': True}
    render_preview(model, overlays, scratch / 'beam_paths_preview.png')
    shutil.copy2(scratch / 'beam_paths_preview.png', output / 'beam_paths_preview.png')
    assert digest(BASE_BUILD / 'assembly.step') == original_step_hash
    save_json(output / 'beam_path_manifest.json', {
        'baseline': str(BASE_BUILD), 'baseline_step_sha256': original_step_hash,
        'mechanical_instances_preserved': len(model.instances), 'segments': segment_records,
        'display_solids': len(overlays), 'display_radius_mm': DISPLAY_RADIUS_MM,
        'arrow_radius_mm': ARROW_RADIUS_MM, 'arrow_length_mm': ARROW_LENGTH_MM,
        'colors': COLORS, 'files': results,
        'script_sha256': digest(Path(__file__)),
        'scope': 'Unchanged v003 chief-ray geometry. Illumination and wafer-reflected return only.',
        'limitations': [
            'Display tubes and arrows are NOT beam diameter, NA, irradiance, or physical parts.',
            'Counter-propagating paths nearly overlap near RF; no artificial spatial separation.',
            'No separate RF-reflected field, repeated cavity bounces, ghost paths, or BS unused ports.',
            'Optical model remains single-index centreline / paraxial layout, not broadband ray tracing.',
            'Display solids intentionally overlap optics; exclude OPTICAL_PATHS from mechanical collision checks.',
            'Cutaway STEP omits selected bodies for viewing; full STEP preserves every baseline instance.',
        ],
    })
    print(json.dumps({'output': str(output), 'mechanical_instances': len(model.instances),
                      'display_solids': len(overlays), 'exports': results}, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    main()
