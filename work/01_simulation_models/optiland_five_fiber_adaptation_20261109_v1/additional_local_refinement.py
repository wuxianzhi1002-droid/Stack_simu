import json,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D)
orders=(45,46);wls=(580.1614901745317,567.5806377802955);rows=[];held=[]
for mode,nr,na,pnr,pna in [('core10x96',10,96,4,24),('pupil10x96',4,24,10,96),('combined10x96',10,96,10,96)]:
 hs=[];data=[]
 for m,wl in zip(orders,wls):
  core=s.nodes(nr,na,.1);pupil=s.nodes(pnr,pna,12.5);z=s.trace(P,F,mat,m,np.array([wl]),core[None,:,:],pupil,c1,c2,n400,D,cam);h=s.hull(np.column_stack([z['u'],z['v']]));hs.append(h);data.append(z)
  rows.append({'mode':mode,'order':m,'lambda_nm':wl,'rays':len(z['u']),'u_width_mm':float(np.ptp(z['u'])),'v_width_mm':float(np.ptp(z['v'])),'alive_by_surface':[float(a.mean()) for a in z['alive'].T]})
 g=s.gap(hs[0],hs[1]);px=D['pixel_um']/1000;pixel_sets=[]
 for z in data:pixel_sets.append(set(map(tuple,np.column_stack([z['ix'],z['iy']])[z['inside']].tolist())))
 common=len(pixel_sets[0]&pixel_sets[1]);rows[-1]['pair_sat_gap_mm']=g;rows[-1]['pair_gap_pixels']=g/px;rows[-1]['shared_pixels_with_other_order']=common
 if mode=='combined10x96':held=data
rep={'additional_local_refinement':rows,'criterion_comparison':{'prev_combined_8x64_gap_mm':-0.11939603543279453,'new_combined_10x96_gap_mm':next(r['pair_sat_gap_mm'] for r in rows if r['mode']=='combined10x96' and 'pair_sat_gap_mm' in r),'prev_combined_8x64':{'order45_u':0.26429672581309194,'order45_v':0.23673449961989057,'order46_u':0.2633263516236597,'order46_v':0.23668349664291988},'geometry_is_converged':False,'reason':'Report raw refinement deltas; overlap remains confirmed by common detector pixels. If thresholds remain unsatisfied, state local envelope is not converged and do not claim exact gap.'}}
(OUT/'additional_local_refinement.json').write_text(json.dumps(rep,indent=2),encoding='utf8');print(json.dumps(rep,indent=2),flush=True)
