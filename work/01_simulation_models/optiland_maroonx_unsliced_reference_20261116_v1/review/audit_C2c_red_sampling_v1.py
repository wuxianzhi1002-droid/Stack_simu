import os
for _name in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[_name]='1'
"""Review1 C2c native/source cases and compare local reference convergence, no tracing."""
from pathlib import Path
import json,importlib.util,hashlib,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
A=load('a',T/'review/analyze_C2_native_reference_v1.py');N=load('n',T/'review/refined_native_case_audit_v1.py');ip=T/'executor/c2c/results/C2c_red_m041_reference_case_index_v1.json';index=read(ip);assert len(index['cases'])==1;old=read(T/'review/C2_baseline32_48_reference_v1.json');cases=read(T/'review/C2b_red_local_sampling_review_v1.json')['cases'];src=read(T/'executor/c1b_full17/results/C1b_case_index_v1.json')['cases'];cal=A.P.chief_calibration(src,'red',41);rp=T/'review/C2c_red_local_sampling_review_v1.json';cached=read(rp).get('cases',[]) if rp.exists() else [];cache={(r['ncore'],r['nangle']):r for r in cached}
for r in index['cases']:
 nc,na=r['ncore'],r['nangle'];p2,p3=ROOT/r['native_B2_raw'],ROOT/r['native_B3_raw'];assert sha(p2)==r['native_B2_sha256'] and sha(p3)==r['native_B3_sha256']
 if (nc,na) in cache:
  q=cache[(nc,na)];assert q['native_B3_sha256']==r['native_B3_sha256'];cases.append(q);continue
 native=N.audit_case(p2,p3,'red',41,r['lambda_nm'],nc,na);assert native['passed'],native
 q=A.analyze(p3,'red',r['lambda_nm'],nc,na,cal,save_path=T/'review/c2c_post/raw'/f'C2c_root_{r["sampling_config_id"]}_v1.npz');q['native_audit']=native;q['mapped_and_profile_sha256']=sha(ROOT/q['mapped_and_profile_raw']);assert q['passed'];cases.append(q);rp.write_text(json.dumps(dict(task_id=index['task_id'],cases=cases,complete=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(ncore=nc,nangle=na,passed=q['passed'],widths=[f['profiles'][-1]['FWHM_nm'] for f in q['fibers']])),flush=True)
lookup={(r['ncore'],r['nangle']):r for r in cases}
def change(a,b):
 rows=[]
 for x,y in zip(a['fibers'],b['fibers']):
  w1,w2=x['profiles'][-1]['FWHM_nm'],y['profiles'][-1]['FWHM_nm'];rows.append(dict(fiber=x['fiber'],centroid_change_px=float(np.linalg.norm(np.array(x['centroid_uv_pixel'])-y['centroid_uv_pixel'])),reference_halfheight_span_relative_change=abs(w1-w2)/w2,halfheight_components_before=x['profiles'][-1]['halfheight_components'],halfheight_components_after=y['profiles'][-1]['halfheight_components']))
 gap=max(abs(x['gap_px']-y['gap_px']) for x,y in zip(a['same_lambda_gaps'],b['same_lambda_gaps']));return dict(before=[a['ncore'],a['nangle']],after=[b['ncore'],b['nangle']],fibers=rows,max_centroid_change_px=max(r['centroid_change_px'] for r in rows),max_relative_width_change=max(r['reference_halfheight_span_relative_change'] for r in rows),max_same_lambda_gap_change_px=gap,local_numeric_converged=all(r['centroid_change_px']<=.1 and r['reference_halfheight_span_relative_change']<=.02 for r in rows) and gap<=.2)
source=[change(lookup[a],lookup[b]) for a,b in [((32,48),(64,48)),((64,48),(128,48)),((128,48),(256,48))]];angle=[change(lookup[a],lookup[b]) for a,b in [((32,48),(32,96)),((32,96),(32,192)),((32,192),(32,384)),((32,384),(32,768)),((32,768),(32,1536))]]
out=dict(task_id=index['task_id'],complete=True,cases=cases,native_source_CCD_geometry_passed=all(r['passed'] for r in cases),source_refinements=source,angle_refinements=angle,two_successive_source_refinements_passed=all(r['local_numeric_converged'] for r in source[-2:]),two_successive_angle_refinements_passed=all(r['local_numeric_converged'] for r in angle[-2:]),joint_vs_core256=change(lookup[(256,48)],lookup[(256,768)]),joint_vs_angle768=change(lookup[(32,768)],lookup[(256,768)]),scope='Red591.891889820279nm only. Native/CCD full-source/point-pupil and same-lambda edge gaps; source/angle independently refined twice plus joint control. Multimodal halfheight outer span not called unique-peak FWHM. No all-band convergence, PSF or real instrument qualification.')
rp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['cases','source_refinements','angle_refinements','joint_vs_core256','joint_vs_angle768']},ensure_ascii=False))
