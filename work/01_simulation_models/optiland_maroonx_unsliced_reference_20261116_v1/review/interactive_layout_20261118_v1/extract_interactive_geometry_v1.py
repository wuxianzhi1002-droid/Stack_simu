"""Extract frozen Optiland display meshes and SAVED rays; never trace or remap."""
from pathlib import Path
import json,sys,hashlib,importlib.metadata
import numpy as np
OUT=Path(__file__).resolve().parent
T=OUT.parent.parent;ROOT=T.parents[2]
source=T/'review/layout_export_20261118_v1/export_layout_no_trace_v1.py'
old_manifest=json.loads(source.with_name('export_manifest.json').read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(source)==old_manifest['script_sha256']
# Reuse the reviewed constructor/data-reading prefix, STOP BEFORE old rendering/writes.
marker='# Native VTK mesh assembly:'
code=source.read_text(encoding='utf-8').split(marker)[0]
assert marker in source.read_text(encoding='utf-8')
# Lower the display tessellation only; physical surfaces and stored ray arrays stay identical.
code=code.replace('np.linspace(xmin,xmax,33)','np.linspace(xmin,xmax,17)').replace('np.linspace(ymin,ymax,33)','np.linspace(ymin,ymax,17)')
env={'__file__':str(source),'__name__':'geometry_display_prefix_only'}
exec(compile(code,str(source), 'exec'),env)
assert not env['trace_attempts']
components=[]
for c in env['components']:
    allv=np.vstack(c['faces']);v,inv=np.unique(np.round(allv,4),axis=0,return_inverse=True)
    faces=[];offset=0
    for face in c['faces']:
        n=len(face);faces.append(inv[offset:offset+n].tolist());offset+=n
    components.append(dict(id=c['number'],name=c['label'],kind=c['kind'],v=v.tolist(),f=faces,b=np.round(c['boundary'],4).tolist(),links=np.round(c.get('solid_links',[]),4).tolist()))
paths=[]
for p in env['paths']:
    paths.append(dict(p=np.round(p['points'],4).tolist(),arm=p['arm'],fiber=p['fiber'],chief=p['chief'],lambda_nm=p['lambda_nm'],ray_id=p['ray_id'],case=p['case']))
centers={str(k):np.round(v,4).tolist() for k,v in env['centers'].items()}
data=dict(task_id=env['TASK'],components=components,rays=paths,centers=centers,cases=env['cases'],coordinates='global mm',rounding_mm=.0001,source_display_mesh_resolution=17,original_display_mesh_resolution=33,trace_calls=0)
assert all(sha(ROOT/p)==h for p,h in env['inputs'].items())
assert all(sha(ROOT/p)==h for p,h in old_manifest['inputs_sha256'].items())
sys.setprofile(None)
dest=OUT/'geometry_and_saved_rays.json';dest.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
manifest=dict(task_id=env['TASK'],source_export_sha256=sha(source),export_script_sha256=sha(__file__),inputs_sha256=env['inputs'],data_sha256=sha(dest),trace_calls=0,new_source_sampling=False,new_camera_mapping=False,original_inputs_unchanged=True,saved_histories=len(paths),display_only=True,scope='Interactive view only; no new collision or optical validation. Surfaces only, no mechanical enclosure. Entrance relay/camera/splitter ideal assumptions retained.')
(OUT/'export_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(bytes=dest.stat().st_size,components=len(components),stored_rays=len(paths),trace_calls=0,original_inputs_unchanged=True)))
