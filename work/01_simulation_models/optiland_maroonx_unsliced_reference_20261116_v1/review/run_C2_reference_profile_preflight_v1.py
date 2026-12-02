from pathlib import Path
import json,hashlib,importlib.util
T=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('profiles',T/'review/geometric_reference_profile_v1.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
rows=P.read(T/'executor/c1b_full17/results/C1b_case_index_v1.json')['cases'];out=[]
for arm,m,nodes in [('blue',70,[0,8,16]),('blue',121,[0,8,16]),('blue',123,[0,8,16]),('red',41,[0,8,16])]:
 cal=P.chief_calibration(rows,arm,m)
 for node in nodes:
  row=next(r for r in rows if r['arm']==arm and r['order']==m and r['node_index_17']==node);r=P.reference_case(row,cal);out.append(r);print(arm,m,node,max(f['levels'][-1]['FWHM_nm'] for f in r['fibers']),flush=True)
p=T/'review/C2_reference_profile_preflight_v1.json';p.write_text(json.dumps(dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',cases=out,profile_code_sha256=hashlib.sha256((T/'review/geometric_reference_profile_v1.py').read_bytes()).hexdigest(),scope='Provisional native geometric32core/48angle science-only profile; calibration uses17 chief lines, local wavelength gradient rejects first-order spatial displacement, and true square-pixel projected box response. No Gaussian or source-truth deconvolution. Not blind science extraction; source/angle/calibration and wave-PSF not qualified.'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
