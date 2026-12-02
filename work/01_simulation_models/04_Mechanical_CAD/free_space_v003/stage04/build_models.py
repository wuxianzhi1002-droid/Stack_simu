"""Build fresh CAD artifacts. Usage: python build_models.py [--overrides file.json]."""
import argparse,hashlib,json,os,shutil,sys,uuid,subprocess
from dataclasses import asdict
from datetime import datetime,timezone
from importlib.metadata import version,distributions
from pathlib import Path
import cadquery as cq
from src.parameters import load_parameters,REVISION,ASSEMBLY_NUMBER
from src.assembly import build_assembly
from src.validation import validate_model,parameter_regression

ROOT=Path(__file__).resolve().parent
def dump(path,value): path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--overrides',type=Path)
    parser.add_argument('--output',type=Path,help='New or empty directory; never overwrite a previous build')
    parser.add_argument('--registry',type=Path)
    parser.add_argument('--no-preview',action='store_true')
    parser.add_argument('--skip-collision-screen',action='store_true')
    args=parser.parse_args()
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    output=args.output or ROOT/'outputs'/stamp
    if output.exists() and any(output.iterdir()): raise SystemExit('Output is not empty; refusing overwrite')
    output.mkdir(parents=True,exist_ok=True)
    # ASCII scratch avoids OCCT narrow-path limitations with Windows Unicode paths.
    scratch_base=Path(os.environ.get('LOCALAPPDATA',str(ROOT)))/'Temp'/'.ansys'/'cq4'/'export'
    scratch=scratch_base/stamp; scratch.mkdir(parents=True,exist_ok=False)
    p=load_parameters(args.overrides)
    test_run=subprocess.run([sys.executable,'-m','unittest','test_models','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (output/'unit_test_results.txt').write_text(test_run.stdout+test_run.stderr,encoding='utf-8')
    test_run.check_returncode()
    print('Generating parameterized parts...',flush=True)
    model=build_assembly(p,args.registry)
    validation=validate_model(model,p,not args.skip_collision_screen)
    validation['parameter_regression']=parameter_regression(p)
    validation['unit_test_returncode']=test_run.returncode
    dump(output/'validation.json',validation)
    dump(output/'parameters_resolved.json',asdict(p))
    dump(output/'unresolved_interfaces.json',model.warnings)
    manifest=[]; frames={}; part_dir=output/'parts'; part_dir.mkdir()
    for i in model.instances:
        filename=f'{i.name}__{i.part.number}__{i.part.revision}.step'
        temp=scratch/filename
        cq.exporters.export(i.part.shape,str(temp))
        reloaded=cq.importers.importStep(str(temp)).val()
        original_volume=i.part.shape.Volume(1e-9)
        delta=abs(reloaded.Volume(1e-9)-original_volume)/original_volume
        if not reloaded.isValid() or delta>1e-6: raise RuntimeError(f'{i.name}: STEP roundtrip failed {delta}')
        dest=part_dir/filename; shutil.copy2(temp,dest)
        assert digest(temp)==digest(dest)
        manifest.append({'instance':i.name,'part_number':i.part.number,'revision':i.part.revision,'category':i.part.category,
          'group':i.group,'evidence':i.part.evidence,'notes':i.part.notes,'thread_interfaces':i.part.threads,
          'local_step':str(dest.relative_to(output)),'sha256':digest(dest),'volume_mm3':original_volume,
          'solid_count':len(i.part.shape.Solids()),'step_roundtrip_volume_relative_error':delta,'placement':i.pose.to_dict()})
        frames[i.name]={'local':{k:f.to_dict() for k,f in i.part.frames.items()},'world':{k:f.to_dict() for k,f in i.world_frames().items()}}
    print(f'Exporting assembly with {len(manifest)} instances...',flush=True)
    assembly=model.cadquery(); head=model.cadquery({'measurement_head'})
    for name,a in [('assembly',assembly),('measurement_head',head)]:
        file=scratch/(name+'.step'); a.save(str(file),exportType='STEP',mode='default')
        loaded=cq.importers.importStep(str(file)).val()
        if not loaded.isValid(): raise RuntimeError('Assembly STEP invalid')
        shutil.copy2(file,output/file.name)
        validation[name+'_step_solid_count']=len(loaded.Solids())
    try:
        glb=scratch/'assembly.glb'; assembly.save(str(glb),exportType='GLTF',tolerance=.3,angularTolerance=.2)
        shutil.copy2(glb,output/glb.name)
        validation['gltf_exported']=True
    except Exception as exc: validation['gltf_exported']=False; validation['gltf_error']=str(exc)
    if not args.no_preview:
        from src.preview import render
        for name,head_only in [('overview.png',False),('measurement_head.png',True)]:
            render(model,scratch/name,head_only); shutil.copy2(scratch/name,output/name)
    dump(output/'assembly_manifest.json',manifest)
    dump(output/'coordinate_interfaces.json',frames)
    dump(output/'optical_layout.json',{'paths_mm':model.paths,'checks':model.layout_checks})
    dump(output/'validation.json',validation)
    dump(output/'environment.json',{'python':sys.version,'cadquery':version('cadquery'),'ocp':version('cadquery-ocp'),
                                  'executable':sys.executable,'solidworks_used':False})
    locks=sorted({f'{d.metadata["Name"]}=={d.version}' for d in distributions() if d.metadata['Name']})
    (output/'requirements.lock.txt').write_text('\n'.join(locks)+'\n',encoding='utf-8')
    dump(output/'source_hashes.json',{str(f.relative_to(ROOT)):digest(f) for f in sorted(ROOT.rglob('*.py')) if 'outputs' not in f.parts})
    print(json.dumps({'output':str(output),'parts':len(manifest),'interferences':len(validation['interferences']),
      'valid_parts':validation['all_shapes_valid'],'gap_mm':validation['measured_gap_mm']},ensure_ascii=False),flush=True)
    return output

if __name__=='__main__': main()
