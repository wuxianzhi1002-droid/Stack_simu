from pathlib import Path
import sys,importlib.util,json,hashlib
import numpy as np
sys.dont_write_bytecode=True
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');p=B/'route_C/executor/route_c_engine_v4.py';spec=importlib.util.spec_from_file_location('route_C_current_port_audit',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
c=np.zeros((1,2));centers=np.vstack([m.transform_core(c,i)[2][0] for i in range(1,6)]);sep=np.linalg.norm(np.diff(centers,axis=0),axis=1);core=m.disk(4,8,.1);r=[]
for f in range(1,6):
 _,_,t=m.transform_core(core,f);r.append(float(np.max(np.linalg.norm(t-centers[f-1],axis=1)-np.linalg.norm(core,axis=1))))
ctx=m.context();d={'scope':'Independent v4 source-port transform static numerical audit only. Does not mean corrected full-band native trace exists or A1-A7 passed.','task_id':m.TASK_ID,'engine_file':str(p),'engine_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actual_output_center_uv_mm':centers.tolist(),'actual_adjacent_center_separation_mm':sep.tolist(),'minimum_cladding_clearance_mm':float(min(sep)-.4),'max_core_radius_mapping_error_mm':max(abs(x) for x in r),'actual_array_rotation_deg':float(np.degrees(m.FIBER_TWIST_RAD)),'entrance_f_mm':ctx['f'],'entrance_D_mm':m.ENTRY_DIAM_MM,'candidate_reformatter_body_mm':ctx['candidate']['physical_envelopes_mm']['fiber_reformatter_package'],'not_proven':['Actual fiber-guided NA transfer, UV attenuation and FRD','Corrected full-band raw population matches these ports','Prism body and forward paths','Detector isolation and optical PSF/resolution']}
(B/'review/route_C_corrected_ports_static_audit_v1.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(d,ensure_ascii=False,indent=2))
