from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());D=f['detector']['geometry'];c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);source=np.genfromtxt(p/'stage1_source_science_v1.csv',delimiter=',',skip_header=1);weights=source[:,-1];base={};lams=[205.123,253.652,400.,546.079,588.2417337702772,588.389,599.271,600.]
for line in (p/'stage1_full_cases_v2_stdout.log').read_text(errors='replace').splitlines():
 if line.startswith('CASE_RAY,'):
  a=np.array(list(map(float,line.split(',')[1:])));i=int(a[0]);j=i if i<2 else i+1;base.setdefault(j,[]).append(a[10:13])
for line in (p/'stage1_full_eval_v2_stdout.log').read_text(errors='replace').splitlines():
 if line.startswith('RAY,'):
  a=np.array(list(map(float,line.split(',')[1:])));base.setdefault(2,[]).append(a[2:].reshape(-1,3)[-1])
conv={}
for line in (p/'stage1_convergence_v1_stdout.log').read_text(errors='replace').splitlines():
 if line.startswith('CONV_RAY,'):
  a=np.array(list(map(float,line.split(',')[1:])));conv.setdefault(int(a[0]),[]).append(a[6:9])
results=[]
for i in range(8):
 A=np.array(base[i]);B=np.array(conv[i]);assert A.shape==B.shape==(4704,3);e=np.linalg.norm(A-B,axis=1);uv=np.stack(((B-c)@u,(B-c)@v),axis=1);hit=(abs((B-c)@n)<1e-5)&(np.max(abs(uv),axis=1)<13.82401);r={'lambda_nm':lams[i],'count':len(A),'hits_on_plane':int(hit.sum()),'weight_sum':float(weights.sum()),'hit_weight_sum':float(weights[hit].sum()),'geometry_rtol_baseline':1e-9,'geometry_rtol_tight':1e-11,'solver_rtol_baseline':1e-5,'solver_rtol_tight':1e-8,'eventtol_baseline':.01,'eventtol_tight':1e-5,'max_change_mm':float(e.max()),'rms_change_mm':float(np.sqrt(np.mean(e**2))),'worst_ray_id':int(e.argmax()),'limit_mm':.00027};results.append(r)
(p/'stage1_convergence_comparison_v1.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
