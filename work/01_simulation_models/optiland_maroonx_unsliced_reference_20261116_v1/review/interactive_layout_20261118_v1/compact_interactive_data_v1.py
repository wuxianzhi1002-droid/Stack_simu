from pathlib import Path
import json,numpy as np,hashlib
O=Path(__file__).resolve().parent
p=O/'geometry_and_saved_rays.json';d=json.loads(p.read_text(encoding='utf-8'))
for c in d['components']:
 if c['id'] in [8,11]:
  # The ideal camera aperture is exactly planar. Reuse saved boundary vertices;
  # fan tessellation eliminates the native rotational display mesh redundancy.
  b=np.array(c['b']);v=np.vstack([b[:-1].mean(0),b[:-1]])
  c['v']=np.round(v,4).tolist();n=len(b)-1;c['f']=[[0,i+1,(i+1)%n+1] for i in range(n)]
T=O.parent.parent
P=json.loads((T/'executor/b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))
Q=json.loads((T/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'))
off=P['parent_oap_offset_mm'];f=P['fcol_mm'];patch=np.array([off,0,off*off/(4*f)])
d['centers']['2']=np.round(patch,4).tolist()
d['centers']['5']=np.round(np.array(Q['relay_vertex_mm'])+np.array(Q['relay_frame'])@patch,4).tolist()
d['label_center_definition']='OAP aperture-center surface points; planar-face geometric centers; source centroid; grism face-pair center.'
d['mesh_compaction']='Ideal planar camera disks tessellated using same native boundary vertices. Stored paths unchanged.'
p2=O/'compact_geometry_and_saved_rays.json';p2.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
assert len(d['rays'])==150
print('compact_bytes',p2.stat().st_size)
