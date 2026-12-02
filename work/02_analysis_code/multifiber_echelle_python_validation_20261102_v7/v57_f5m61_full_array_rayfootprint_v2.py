from pathlib import Path
import importlib.util, json, hashlib, time
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_full_array_rayfootprint_v2'; OUT.mkdir(parents=True,exist_ok=True)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
GEO=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_unique_pixel_overlap_cross_strip_v7_full_array/geometry.json'
sp=importlib.util.spec_from_file_location('pilot',CODE/'wavefront_huygens_pilot.py'); w=importlib.util.module_from_spec(sp); sp.loader.exec_module(w)
tab=json.loads(TAB.read_text(encoding='utf-8')); src=[x for x in tab['nodes'] if int(x['fiber'])==5]
org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5; ORDER=61; dirs,_=w.angle_rule(64,128,w.CFG['na']); geom=json.loads(GEO.read_text(encoding='utf-8'))
dh=np.asarray(geom['dispersion_hat']); chiefxy=np.asarray(geom['chief_xy_mm']); det=w.SURF['Fixed_8192_detector']; detR=np.asarray(det['R']); detP=np.asarray(det['P']); edge=-36864.; px=9.
start=time.time(); hits=[]; failures={}
for i,d in enumerate(dirs):
 r=w.trace_path(org,d,LAM/1000.,ORDER)
 if r['status']!='ok': failures[r['status']]=failures.get(r['status'],0)+1; continue
 p=np.asarray(r['hits'][-1]['p']); raydir=np.asarray(r['direction']); t=float(np.dot(detP-p,detR[:,2])/np.dot(raydir,detR[:,2])); pdet=p+t*raydir; loc=detR.T@(pdet-detP); s=float((loc[:2]*1000.-chiefxy*1000.)@dh); xidx=int(np.floor((loc[0]*1000.-edge)/px)); yidx=int(np.floor((loc[1]*1000.-edge)/px)); hits.append({'s_um':s,'local_mm':[float(loc[0]),float(loc[1])],'pixel':[xidx,yidx],'in_detector':0<=xidx<8192 and 0<=yidx<8192,'opl_mm':float(r['opl_mm'])})
 if (i+1)%1024==0: print(json.dumps({'rays':i+1,'total':len(dirs),'valid':len(hits),'failures':failures,'elapsed_s':round(time.time()-start,1)}),flush=True)
vals=np.array([x['s_um'] for x in hits]); summary={'identity':'v57 F5 physical fiber center 365.5nm m61; independent ray fan projected from Camera_OAP to detector plane, no wave optics','task_input_sha256':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/fixed_v57_model.zmx').read_bytes()).hexdigest().upper() if (ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/fixed_v57_model.zmx').exists() else None,'source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'n_directions':len(dirs),'na':float(w.CFG['na']),'direction_rule':'existing angle_rule(64,128,NA), equal-area direction disk as defined in wavefront_huygens_pilot.py','source_center_mm':org.tolist(),'chief_local_mm':chiefxy.tolist(),'dispersion_hat':dh.tolist(),'valid_rays':len(hits),'failures':failures,'inside_detector_count':sum(x['in_detector'] for x in hits),'s_um_quantiles':{str(q):float(np.quantile(vals,q)) for q in [0,.01,.05,.5,.95,.99,1]},'s_um_minmax':[float(vals.min()),float(vals.max())],'elapsed_s':time.time()-start,'ray_impacts':hits}
p=OUT/'rayfootprint.json'; p.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8'); print(json.dumps({k:v for k,v in summary.items() if k!='ray_impacts'},indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
