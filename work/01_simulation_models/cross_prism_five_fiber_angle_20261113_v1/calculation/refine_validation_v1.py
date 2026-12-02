from pathlib import Path
import sys,json,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import scan_vector_v1 as S
M=S.M
out={'method':'65 wavelength samples per order; 16 full-core rim angles and 16 full-pupil rim angles, each plus center; same finite envelope method as coarse scan.','cases':[]}
k,w,npnt=S.prep(65,16)
coarse=json.loads((M.OUT/'vector_angle_scan_v1.json').read_text())['cases']
for aa,name in [([60],'single60'),([75],'single75'),([40,40],'two40')]:
 r=S.run_case(k,w,npnt,aa,name)
 old=next(c for c in coarse if c['name']==name)
 r['change_from_coarse']={key:float(r[key]-old[key]) for key in ['single_fiber_adjacent_order_gap_mm','same_order_different_fibers_gap_mm','all_traces_sampled_gap_mm']}
 r['span_change_mm']=(np.array(r['ideal_f450_uncut_span_xy_mm'])-old['ideal_f450_uncut_span_xy_mm']).tolist()
 out['cases'].append(r)
 print(json.dumps(r),flush=True)
del k,w
kin=M.rays(64,64).reshape(-1,3)
kg,good=M.grating(kin,131,200.);assert good.all()
lo,hi=79.,81.
for _ in range(45):
 mid=(lo+hi)/2
 _,ok,_,_=M.stack(kg,200.,[mid])
 if ok.all():lo=mid
 else:hi=mid
out['finite_200nm_m131_apex_transmission_threshold_deg_bracket']=[lo,hi]
out['threshold_scope']='Sampled full-core and full-pupil boundary directions only, fixed 400nm minimum-deviation orientation. Other finite apertures, surface loss and all-band optimization not included.'
(M.OUT/'refinement_validation_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps({'threshold':out['finite_200nm_m131_apex_transmission_threshold_deg_bracket']}),flush=True)
