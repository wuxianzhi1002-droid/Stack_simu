from __future__ import annotations
import hashlib,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[5]
TASK=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'
OUT=TASK/'mother/executor'
SNAP=TASK/'dispatch/baseline_snapshot'
manifest=json.loads((TASK/'dispatch/input_manifest_v1.json').read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Validate the new task's immutable input manifest against both original source and snapshot copies.
for row in manifest['inputs']:
    src=ROOT/row['source']; snap=ROOT/row['snapshot']
    assert src.is_file() and snap.is_file()
    assert src.stat().st_size==row['bytes'] and sha(src)==row['sha256'],row['source']
    assert snap.stat().st_size==row['bytes'] and sha(snap)==row['sha256'],row['snapshot']
for name in ('raw','logs','checkpoints','figures','models','inputs','upstream','source_snapshot'):
    (OUT/name).mkdir(parents=True,exist_ok=True)
# Preserve all frozen task snapshot files locally without altering dispatch.
for p in SNAP.iterdir():
    if p.is_file(): shutil.copy2(p,OUT/'source_snapshot'/p.name)
# Add local runtime inputs that are dependencies of the copied camera/prism modules.
extra={
 'upstream/prism/build_prism_model.py':ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py',
 'upstream/prism/ray_traces_all_conditions.csv':ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/ray_traces_all_conditions.csv',
 'upstream/paper/results_v3/system_parameters_v3.json':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json',
 'upstream/paper/results_v3/order_intervals_v3.csv':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv',
 'upstream/paper/material_caf2_2014.json':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json',
 'upstream/paper/design_model_v3.py':ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py',
 'upstream/step1/model_coordinate_mapping.json':ROOT/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/model_coordinate_mapping.json',
 'upstream/step1/project_grating_interaction.py':ROOT/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py',
 'upstream/build_camera_model.py':SNAP/'build_camera_model.py',
 'upstream/camera_focus_source_v5.py':SNAP/'run_camera_focus_screen_v5.py',
}
extra_rows=[]
for rel,src in extra.items():
    assert src.is_file(),str(src)
    dst=OUT/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    extra_rows.append({'path':rel,'source':str(src.relative_to(ROOT)),'bytes':dst.stat().st_size,'sha256':sha(dst)})
# Copy frozen runtime inputs into a self-contained local tree.
(OUT/'inputs/dispatch').mkdir(parents=True,exist_ok=True)
(OUT/'inputs/review').mkdir(parents=True,exist_ok=True)
shutil.copy2(SNAP/'candidate_entrance75_v1.json',OUT/'inputs/dispatch/candidate_entrance75_v1.json')
old=ROOT/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1'
shutil.copy2(old/'review/entrance_preflight_v1.json',OUT/'inputs/review/entrance_preflight_v1.json')
shutil.copy2(old/'dispatch/frozen_inputs_v1.json',OUT/'inputs/entrance40_frozen_inputs_v1.json')
shutil.copy2(old/'executor/results_fullNA_acceptance_v2.json',OUT/'inputs/reused_fullNA_acceptance_v2.json')
shutil.copy2(old/'executor/results_fullNA_acceptance_v2.json',OUT/'inputs/reused_fullNA_acceptance_v2.json')
# Write local input manifest after all runtime inputs are in place, but exclude the manifest itself.
local=[]
for p in sorted(x for x in (OUT/'inputs').rglob('*') if x.is_file()):
    local.append({'path':'inputs/'+p.name,'bytes':p.stat().st_size,'sha256':sha(p)})
for p in sorted(x for x in (OUT/'upstream').rglob('*') if x.is_file() and x.suffix.lower() not in {'.py','.pyc'} and '__pycache__' not in x.parts):
    rel=p.relative_to(OUT).as_posix();local.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p)})
local_manifest={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','copied_dispatch_manifest_sha256':sha(TASK/'dispatch/input_manifest_v1.json'),'frozen_snapshot_files':[{'name':x.name,'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted((OUT/'source_snapshot').iterdir()) if x.is_file()],'local_runtime_inputs':local,'additional_dependency_copies':extra_rows,'rule':'All baseline runtime reads from mother/executor. Original source files are read-only and are not imported or used as runtime output paths.'}
(OUT/'input_manifest_mother_v1.json').write_text(json.dumps(local_manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Create isolated native entrance module from frozen source and rebind all I/O/import paths.
s=(SNAP/'build_entrance_native_v1.py').read_text(encoding='utf-8')
s=s.replace("ROOT=Path(__file__).resolve().parents[4]","ROOT=Path(__file__).resolve().parents[5]")
s=s.replace("OUT=Path(__file__).resolve().parent","OUT=Path(__file__).resolve().parent\nHERE=OUT")
s=s.replace("TASK=ROOT/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1'","TASK=HERE/'inputs'")
s=s.replace("CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'","CAMERA=HERE/'upstream'")
s=s.replace("PREV=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor'\nspec=importlib.util.spec_from_file_location('entrance_screen',PREV/'run_camera_focus_screen_v5.py')\nscreen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)","PREV=HERE/'upstream'\nimport camera_screen_native_v1 as screen")
start=s.index('def verify_inputs():')
end=s.index('def make_context():')
verify='''def verify_inputs():\n candidate=json.loads((DISPATCH/'candidate_entrance75_v1.json').read_text(encoding='utf-8')); fi=json.loads((HERE/'input_manifest_mother_v1.json').read_text(encoding='utf-8'))\n for row in fi['local_runtime_inputs']:\n  p=HERE/row['path']\n  if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']: raise RuntimeError('local input mismatch '+str(p))\n pre=json.loads((TASK/'review'/'entrance_preflight_v1.json').read_text(encoding='utf-8'))\n return candidate,fi,pre\n'''
s=s[:start]+verify+s[end:]
# Force serial, single-threaded computational libraries.
s=s.replace('threadpool_limits(limits=4)','threadpool_limits(limits=1)')
s=s.replace("TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01","TASK_OPTILAND_THREE_ROUTES_20261114_01")
(OUT/'build_entrance_native_isolated_v1.py').write_text(s,encoding='utf-8')
# Rebind the unchanged coarse native kernel; a separate driver supplies the 17-point grid and per-wavelength checkpoints.
s=(SNAP/'run_spectral_coarse_v1.py').read_text(encoding='utf-8')
s=s.replace('ROOT=Path(__file__).resolve().parents[4]','ROOT=Path(__file__).resolve().parents[5]')
s=s.replace('import build_entrance_native_v1 as N','import build_entrance_native_isolated_v1 as N')
s=s.replace("TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01","TASK_OPTILAND_THREE_ROUTES_20261114_01")
s=s.replace('threadpool_limits(limits=4)','threadpool_limits(limits=1)')
(OUT/'baseline_coarse_native_v1.py').write_text(s,encoding='utf-8')
# Rebind the selected-condition refinement runner to the local baseline; kept for subsequent worst-region checks.
s=(SNAP/'run_spectral_refinement_v2.py').read_text(encoding='utf-8')
s=s.replace('ROOT=Path(__file__).resolve().parents[4]','ROOT=Path(__file__).resolve().parents[5]')
s=s.replace('import build_entrance_native_v1 as N','import build_entrance_native_isolated_v1 as N')
s=s.replace("TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01","TASK_OPTILAND_THREE_ROUTES_20261114_01")
s=s.replace('threadpool_limits(limits=4)','threadpool_limits(limits=1)')
(OUT/'baseline_refinement_native_v1.py').write_text(s,encoding='utf-8')
# Patch camera/prism modules only for local relative input paths; retain optical equations and Optiland surfaces.
cam=(SNAP/'build_camera_model.py').read_text(encoding='utf-8')
cam=cam.replace('ROOT=OUT.parents[2]','ROOT=OUT.parents[5]')
cam=cam.replace("PRISM=ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'","PRISM=OUT/'prism'")
cam=cam.replace("PAPER=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'","PAPER=OUT/'paper'")
cam=cam.replace("STEP1=ROOT/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1'","STEP1=OUT/'step1'")
(OUT/'upstream/build_camera_model.py').write_text(cam,encoding='utf-8')
pr=extra['upstream/prism/build_prism_model.py'].read_text(encoding='utf-8')
pr=pr.replace('ROOT=OUT.parents[2]','ROOT=OUT.parents[6]')
pr=pr.replace('PAPER=ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1"','PAPER=OUT.parent/"paper"')
pr=pr.replace('STEP1=ROOT/"work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1"','STEP1=OUT.parent/"step1"')
(OUT/'upstream/prism/build_prism_model.py').write_text(pr,encoding='utf-8')
shutil.copy2(extra['upstream/step1/project_grating_interaction.py'],OUT/'upstream/step1/project_grating_interaction.py')
# Small local optical-construction adapter: same frozen build_system, CaF2 faces, real OAP camera and fixed CCD as the source module.
adapter='''from __future__ import annotations\nimport numpy as np\nfrom scipy.spatial.transform import Rotation\nimport build_camera_model as cm\n\ndef unit(x):\n a=np.asarray(x,float); return a/np.linalg.norm(a,axis=-1,keepdims=True)\n\ndef build_model(P,F,mat,m,faces,cam,D):\n model=cm.upstream.build_system(P,F,mat,int(m),'no_prism',np.zeros(3),np.zeros(3),1.)\n glass=cm.upstream.CaF2Sellmeier(mat['A'],mat['B_um2'])\n for h,c,entry in faces:\n  _,_,_,e=cm.upstream.face_frame(h,F['main'],F['H']); p=F['H'].T@c\n  model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=cm.upstream.RectangularAperture(-25,25,-20,20),material=glass if entry else 'air')\n H=np.asarray(F['H']); Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]); p=H.T@cam['vertex_design_mm']; e=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')\n model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=cam['radius_mm'],conic=-1,material='mirror',aperture=cm.OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0.0))\n return model\n\ndef add_detector(model,F,D):\n H=np.asarray(F['H']); center=np.asarray(D['center_design_mm'],float); normal=unit(D['normal_design']); main=unit(D['main_axis_design']); cross=unit(D['cross_axis_design'])\n if np.linalg.det(np.column_stack([main,cross,normal]))<0: cross=-cross\n e=Rotation.from_matrix(H.T@np.column_stack([main,cross,normal])).as_euler('xyz'); c=H.T@center\n hx=float(D['pixels'][0])*float(D['pixel_um'])/2000.; hy=float(D['pixels'][1])*float(D['pixel_um'])/2000.\n model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(c[0]),y=float(c[1]),z=float(c[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=cm.upstream.RectangularAperture(-hx,hx,-hy,hy),comment=f\"Physical rectangular CCD {D['pixels'][0]}x{D['pixels'][1]} at {D['pixel_um']} um\")\n return model\n'''
(OUT/'upstream/camera_screen_native_v1.py').write_text(adapter,encoding='utf-8')
# Make local copy of project grating model available beside patched prism package.
shutil.copy2(OUT/'upstream/step1/project_grating_interaction.py',OUT/'upstream/prism/project_grating_interaction.py')
# Hash manifest includes every local file except itself and prep script's execution log (created later).
local_manifest['additional_runtime_code']=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(x for x in OUT.rglob('*') if x.is_file() and x.name!='input_manifest_mother_v1.json')]
(OUT/'input_manifest_mother_v1.json').write_text(json.dumps(local_manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'task_id':manifest['task_id'],'verified_dispatch_sources':len(manifest['inputs']),'local_runtime_inputs':len(local),'copied_runtime_code':len(local_manifest['additional_runtime_code']),'mother_executor':str(OUT)},ensure_ascii=False))