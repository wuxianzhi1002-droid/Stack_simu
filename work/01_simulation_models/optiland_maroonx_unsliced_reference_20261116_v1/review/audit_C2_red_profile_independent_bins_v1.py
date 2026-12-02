from pathlib import Path
import importlib.util,json,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
P=load('p',T/'review/geometric_reference_profile_v1.py');I=load('independent_pixel',T/'review/independent_pixel_bin_profile_v1.py');rows=P.read(T/'executor/c1b_full17/results/C1b_case_index_v1.json')['cases'];r=next(r for r in rows if r['arm']=='red' and r['order']==41 and r['node_index_17']==0);cal=P.chief_calibration(rows,'red',41);old=P.read(T/'review/C2_reference_profile_preflight_v1.json')['cases'];old=next(x for x in old if x['case_id']==r['target_case_id']);results=[]
with np.load(ROOT/r['native_B3_raw']) as d:
 q=P.mapping('red',d['positions'][:,-1],d['directions'][:,-1],d['valid'][:,-1].astype(bool))
 for fi in range(1,6):
  sel=(d['fiber_id']==fi)&~d['is_geometry_control']&d['valid'][:,-1].astype(bool);c,g=P.wavelength_gradient(cal,r['actual_lambda_nm'],fi);z=I.bin_profile((q['uv'][sel]-c)@g,d['source_weight'][sel],g,.000025);f=old['fibers'][fi-1]['levels'][-1]['FWHM_nm'];results.append(dict(fiber=fi,FWHM_nm=z['FWHM_nm'],producer_FWHM_nm=f,delta_nm=abs(z['FWHM_nm']-f),halfheight_components=z['halfheight_components'],area=z['area'],min_bin_power=z['min_bin_power']))
out=dict(passed=all(x['delta_nm']<2e-6 and abs(x['area']-.4)<1e-10 and x['min_bin_power']>=-1e-12 for x in results),fibers=results,scope='Independently implemented pixel-bin CDF integration vs direct-density producer. Same audited CCD/calibration geometry shared; no second native solver/source convergence.');(T/'review/C2_red_profile_independent_bin_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out));assert out['passed']
