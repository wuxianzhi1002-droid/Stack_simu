from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent
out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','scope':'same m44 wl04 / m45 wl00 positive detector rays across density candidates; geometry only, one witness pair, not global A1 pass'}
for density in (25,50):
 files=[root/'raw'/f'routeA_formal_v6_d{density}_q+1_m044_wl04.npz',root/'raw'/f'routeA_formal_v6_d{density}_q+1_m045_wl00.npz']
 zs=[np.load(p,allow_pickle=False) for p in files]
 a,b=zs
 ia=np.flatnonzero(a['ccd_active']&(a['weight_by_surface'][:,-1]>0));ib=np.flatnonzero(b['ccd_active']&(b['weight_by_surface'][:,-1]>0))
 pa=a['pixel_index'][ia];pb=b['pixel_index'][ib]
 shared=sorted(set(map(tuple,pa))&set(map(tuple,pb)))
 xa=a['ccd_uv_mm'][ia];xb=b['ccd_uv_mm'][ib]
 dist,idx=cKDTree(xb).query(xa,k=1); j=int(np.argmin(dist)); i2=int(idx[j])
 out[f'd{density}']={'density_lines_mm':density,'m44_lambda_nm':float(a['wavelength_nm']),'m45_lambda_nm':float(b['wavelength_nm']),'m44_fiber':int(a['fiber_id'][ia[j]]),'m45_fiber':int(b['fiber_id'][ib[i2]]),'m44_ray_index':int(ia[j]),'m45_ray_index':int(ib[i2]),'m44_uv_mm':xa[j].tolist(),'m45_uv_mm':xb[i2].tolist(),'minimum_positive_sample_point_distance_mm':float(dist[j]),'shared_sampled_pixels':len(shared),'first_shared_pixels':[list(map(int,x)) for x in shared[:10]],'valid_positive_rays':[int(len(ia)),int(len(ib))],'raw_sha256':[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]}
out['required_A1_clearance_mm']=0.027
out['d50_vs_d25_min_distance_ratio']=out['d50']['minimum_positive_sample_point_distance_mm']/out['d25']['minimum_positive_sample_point_distance_mm']
p=root/'results'/'routeA_density50_adjacent_alias_comparison_v1.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
