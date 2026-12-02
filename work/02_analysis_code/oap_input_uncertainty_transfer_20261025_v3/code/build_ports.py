"""Mechanical saved ports plus explicit physical-direction/frame corrections.

Only location/imports, initial physical -Y chief direction and mirror source
geometry change. Frozen TMM, receiver, power, detector and inverse calls remain.
"""
import ast,json,shutil
from common import *
def emit(name,text):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    if name.endswith('.py'):ast.parse(text)
if __name__=='__main__':
    old=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v2'
    model=(PRIOR/'model.py').read_text(encoding='utf-8');assert "d[:,1]=1." in model
    emit('model.py',model.replace("d[:,1]=1.","d[:,1]=-1."))
    geometry=(old/'geometry.py').read_text(encoding='utf-8')
    first=geometry.index("    center=np.asarray(planes['5']");last=geometry.index('    reflected=',first)
    geometry=geometry[:first]+"    center=np.asarray(planes['3']['origin_mm'])\n    src=center+np.array([source_xy_mm[0],source_xy_mm[1],-203.2])\n    di=unit(center-src);normal=unit(np.asarray(planes['3']['normal']))\n    if np.dot(di,normal)<0:normal=-normal\n    ci=float(np.dot(di,normal))\n"+geometry[last:]
    emit('geometry.py',geometry)
    reader=ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1/zbf_reader.py'
    shutil.copy2(reader,HERE/'native_zbf_reader.py')
    mapping=(ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/rf_map.py').read_text(encoding='utf-8')
    mapping=mapping.replace('from zbf_stop import read_zbf',"from native_zbf_reader import read_zbf as native_read_zbf\n\ndef read_zbf(path):\n    f=native_read_zbf(path)\n    # Native signed-index +z frame -> right-handed physical forward beam frame.\n    f['Ex']=-f['Ex'][:,::-1].copy();f['Ey']=f['Ey'][:,::-1].copy()\n    f['x_m']=-f['x_m'][::-1].copy()\n    return f")
    emit('field_map.py',mapping)
    for name in ('cloud_runtime.py','cloud_finalize.py'):
        text=(PRIOR/name).read_text(encoding='utf-8')
        emit(name,text)
    deps=ROOT/'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/frozen_dependencies_01'
    target=OUT/'bundle';target.mkdir();records={}
    for p in (deps/'frozen_snapshot').rglob('*.py'):
        relative=p.relative_to(deps);dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
        records[str(relative).replace('\\','/')]=sha(dest)
    source=ROOT/'work/02_analysis_code/system_realism_stage2_ports_20261019_v1'
    for name in ('receiver_port.py','power_contract.py'):
        # Exact bytes already used by the old cloud deployment, not current mutable modules.
        inventory=json.loads((ROOT/'work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/deployment_cloud_v5_01.json').read_text(encoding='utf-8'))['files']
        original=Path(inventory['code/'+name]['local']);assert sha(original)==inventory['code/'+name]['sha256']
        shutil.copy2(original,HERE/name)
    instrument=ROOT/'work/04_results_and_datasets/commercial_optical_train_cloud_20261020_v5/immutable_nodes_1718321_v2/data'
    data=OUT/'data';data.mkdir()
    for name in ('instrument.json','instrument.npz'):shutil.copy2(instrument/name,data/name)
    inverse=ROOT/'work/02_analysis_code/commercial_spectrum_inverse_20261021_v1'
    for name in ('inverse_backend_v2.py','qualification_v2.py','run_inverse_v2.py','source_bridge.py'):shutil.copy2(inverse/name,HERE/name)
    frozen=target/'frozen';frozen.mkdir()
    oldfrozen=ROOT/'work/04_results_and_datasets/commercial_spectrum_inverse_20261021_v1/frozen'
    for name in ('seven_backend.py','invert_blind.py','interfaces.py','array_namespace.py','cloud_runtime.py'):
        shutil.copy2(oldfrozen/name,frozen/name)
    shutil.copy2(HERE/'model.py',frozen/'commercial_model.py')
    save(OUT/'port_audit.json',{'time':now(),'geometry':'Native actual mirror center/normal and physical -Y direction',
        'frame':'B=R_native diag(-1,1,-1); beam x/Ex reversed, row center/direction transformed, native time conjugated by retained mapper',
        'native_frame_full_sampling_qualified':False,'engineering_gate_relaxed_only':True,
        'frozen_forward_dependencies':records,'old_caches_not_reused':True,'inverse_calls_unchanged':True,
        'source_field_NO_spectral_interpolation':True})
