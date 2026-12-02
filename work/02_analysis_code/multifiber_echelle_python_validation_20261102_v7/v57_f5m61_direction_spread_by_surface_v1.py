from pathlib import Path
import hashlib,importlib.util,json,time
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TABLE.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
lam=365.5;order=61;nr=32;nphi=64;dire,_=w.angle_rule(nr,nphi,w.CFG['na']); names=['R1_relay_OAP','R2_relay_OAP','C_spectrometer_OAP','Echelle_79lpm','P1_entry','P1_exit','P2_entry','P2_exit','P3_entry','P3_exit','Camera_OAP']; by={n:[] for n in names};t0=time.time();fail={}
for d in dire:
 q=w.trace_path(origin,d,lam/1000,order)
 if q['status']!='ok':fail[q['status']]=fail.get(q['status'],0)+1;continue
 for h in q['hits']:by[h['surface']].append(h['direction_after'])
rows=[]
for name,arr in by.items():
 a=np.asarray(arr); mean=a.mean(axis=0);mean/=np.linalg.norm(mean);ang=np.arccos(np.clip(a@mean,-1,1))*1e3;rows.append({'surface':name,'n':len(a),'mean_direction':mean.tolist(),'angular_deviation_mrad_quantiles':np.quantile(ang,[0,.5,.95,.99,1]).tolist(),'component_std':a.std(axis=0).tolist()})
res={'identity':'direction spread of rays launched from one physical fiber-center point across prescribed source NA; per-surface test of collimation/image formation','fiber':5,'source_center_mm':origin.tolist(),'lambda_nm':lam,'order':order,'NA':w.CFG['na'],'sampling':[nr,nphi],'failures':fail,'surfaces':rows,'elapsed_s':time.time()-t0,'wavefront_code_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'limitations':['finite geometric ray grid; does not calculate diffraction','assumed equal-solid-angle source radiance','no mechanical solid-body intersections in v57 pilot']};out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_direction_spread_by_surface_v1';out.mkdir(parents=True,exist_ok=True);f=out/'result.json';f.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps(res,indent=2));print('SHA256',hashlib.sha256(f.read_bytes()).hexdigest().upper())
