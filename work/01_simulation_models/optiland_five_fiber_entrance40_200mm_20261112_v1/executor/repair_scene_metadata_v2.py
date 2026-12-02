from pathlib import Path
import json,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
specs=[('32x48',4,8,2,24),('32x1024',4,8,16,64),('32x4096',4,8,32,128),('96x96',3,32,4,24)]
for level,cnr,cna,mnr,mna in specs:
 src=HERE/'raw'/f'scene_{level}_v1.npz'
 with np.load(src) as z:d={k:z[k] for k in z.files}
 core=np.asarray([(.1*np.sqrt((i+.5)/cnr)*np.cos(2*np.pi*j/cna),.1*np.sqrt((i+.5)/cnr)*np.sin(2*np.pi*j/cna)) for i in range(cnr) for j in range(cna)])
 mirror=np.asarray([(12.5*np.sqrt((i+.5)/mnr)*np.cos(2*np.pi*j/mna)+25,12.5*np.sqrt((i+.5)/mnr)*np.sin(2*np.pi*j/mna)) for i in range(mnr) for j in range(mna)])
 d['core_uv_mm']=core[d['core_id'].astype(int)];d['mirror_xy_projected_mm']=mirror[d['mirror_id'].astype(int)]
 dst=HERE/'raw'/f'scene_{level}_v2.npz';np.savez_compressed(dst,**d)
summary=json.loads((HERE/'results_refinement_v1.json').read_text(encoding='utf-8'))
for level,meta in summary['levels'].items():
 p=HERE/'raw'/f'scene_{level}_v2.npz';meta['scene']['scene_file']=p.name;meta['scene']['scene_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();meta['scene']['mirror_xy_shape']=[meta['scene']['ray_count'],2];meta['scene']['source_snapshot']='trace data unchanged; v2 repairs only auxiliary projected mirror xy field'
(HERE/'results_refinement_v2.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
