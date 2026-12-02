import importlib.util,time,json
from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/angular_reference_kernel_v1.py')
s=importlib.util.spec_from_file_location('k',p);k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
for kind in ['prism','grism']:
 P=k.parameters(blaze=76,density=79,entrance_F=10,compression=1,camera_F=2,pitch=.45,pixel=13.5)
 t=time.time();r=k.evaluate(P,kind,nodes=5,boundary=16)
 print(json.dumps({'kind':kind,'seconds':time.time()-t,'invalid':r['invalid'],'total':r['total'],'groups':r['groups'],'orders':r['order_count'],'span':r.get('span_mm'),'gaps':r.get('minimum_hull_gap_pixels_within_10px_search')},ensure_ascii=False))