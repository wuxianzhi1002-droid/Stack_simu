from pathlib import Path
import csv,json,hashlib
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');EX=B/'route_A/executor';S=EX/'supplement_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checks(root,items):
 out=[]
 for r in items:
  p=root/r['path'];out.append({'file':str(p),'sha_ok':p.is_file() and sha(p)==r['sha256'],'bytes_ok':p.is_file() and ('bytes' not in r or p.stat().st_size==r['bytes'])})
 return out
a=json.loads((S/'results/route_A_supplement_manifest_v1.json').read_text());m=json.loads((EX/'results/routeA_manifest_v1.json').read_text());mainhash={Path(x['path']).name:x['sha256_verified_from_raw_and_checkpoint'] for x in m['formal_raw_hashes']};ac=checks(S,a['artifact_files']);r=list(csv.DictReader((S/'results/route_A_geometric_widths_v1.csv').open(encoding='utf-8')));wr=max(r,key=lambda x:float(x['equivalent_geometric_90pct_width_nm']));rr=min(r,key=lambda x:float(x['R90_geometric_proxy']));cases=[rr,wr,next(x for x in r if x['order']=='65' and x['fiber']=='3')];summ=json.loads((EX/'results/routeA_full_summary_v6_d25_q+1_v6.json').read_text());samples=[]
for row in cases:
 o=int(row['order']);f=int(row['fiber']);lam=float(row['wavelength_nm']);rs=sorted([x for x in summ if x['order']==o],key=lambda x:x['wavelength_nm']);ls=np.array([x['wavelength_nm'] for x in rs]);j=int(np.argmin(abs(ls-lam)));assert abs(ls[j]-lam)<1e-9;lo=max(0,j-1);hi=min(16,j+1);cs=[];data=None
 for k in (lo,j,hi):
  z=np.load(EX/'raw'/rs[k]['raw_file']);fid=z['fiber_id'];w=z['weight_by_surface'][:,-1];uv=z['ccd_uv_mm'];mask=(fid==f)&z['ccd_active']&(w>0)&np.isfinite(uv).all(axis=1);pp=uv[mask];ww=w[mask];cs.append(np.average(pp,axis=0,weights=ww))
  if k==j:data=(pp,ww)
 der=(cs[-1]-cs[0])/(ls[hi]-ls[lo]);disp=np.linalg.norm(der);pp,ww=data;q=(pp-cs[1])@(der/disp);sort=np.argsort(q);cum=np.cumsum(ww[sort]);width=np.interp(.95*cum[-1],cum,q[sort])-np.interp(.05*cum[-1],cum,q[sort]);dl=float(width/disp);samples.append({'order':o,'fiber':f,'wavelength_nm':lam,'recomputed_Dlambda90_nm':dl,'saved_Dlambda90_nm':float(row['equivalent_geometric_90pct_width_nm']),'abs_difference_nm':abs(dl-float(row['equivalent_geometric_90pct_width_nm']))})
bm=json.loads((B/'route_B/results/routeB_supplement_manifest_v1.json').read_text());bc=[]
for key in ('input_files','output_files','protected_originals_unchanged_at_supplement_write'):bc+=checks(Path('.'),bm[key])
area0=24.192*48.384;areaA=139.968**2
out={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','scope':'Independent supplements metadata, CSV statistics and3 raw-based geometric90width recomputations; no FWHM/PSF claim','A_artifact_checks':ac,'A_1496_raw_references_match_prior_independently_verified_formal_hash_list':len(a['raw_hashes'])==1496 and all(mainhash.get(x['raw_file'])==x['sha256'] for x in a['raw_hashes']),'A_width_rows':len(r),'A_max_width_row':wr,'A_min_R90_row':rr,'A_raw_based_sample_recomputations':samples,'B_all_supplement_file_checks':bc,'areas':{'baseline_mm2':area0,'A_mm2':areaA,'A_ratio':areaA/area0,'B_3_CCD_mm2':3*area0,'B_ratio':3.},'primary_source_note':'Semrock actual catalog was verified in prior project note. Current independent online re-open timed out; do not describe this turn as new PDF page validation. Band averages are not pointwise guarantees.','A_efficiency_formula_issue':'Original supplement omits explicit entrance OAP reflectance and CaF2 bulk absorption. Versioned erratum requested; unknowns must not default1 and geometric losses must not be multiplied twice.'}
out['all_checked_artifact_hashes_pass']=all(x['sha_ok'] and x['bytes_ok'] for x in ac+bc);(B/'review/AB_supplements_independent_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'all_hashes_pass':out['all_checked_artifact_hashes_pass'],'A_artifacts':len(ac),'B_files':len(bc),'A_raw_hash_reference_match':out['A_1496_raw_references_match_prior_independently_verified_formal_hash_list'],'width_sample_errors_nm':[x['abs_difference_nm'] for x in samples],'areas':out['areas']},ensure_ascii=False,indent=2))
