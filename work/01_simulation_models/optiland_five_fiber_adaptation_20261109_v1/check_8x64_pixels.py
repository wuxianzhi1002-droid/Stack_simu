import sys,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D);orders=[45,46];wls=[580.1614901745317,567.5806377802955];res=[]
for name,nr,na,pnr,pna in [('core8x64',8,64,4,24),('pupil8x64',4,24,8,64)]:
 sets=[];ws=[]
 for m,wl in zip(orders,wls):
  core=s.nodes(nr,na,.1);pupil=s.nodes(pnr,pna,12.5);z=s.trace(P,F,mat,m,np.array([wl]),core[None,:,:],pupil,c1,c2,n400,D,cam);sets.append(set(map(tuple,np.column_stack([z['ix'],z['iy']])[z['inside']].tolist())));ws.append([float(np.ptp(z['u'])),float(np.ptp(z['v']))])
 res.append({'mode':name,'order_a':45,'order_b':46,'shared_pixels':len(sets[0]&sets[1]),'u_width_a_mm':ws[0][0],'v_width_a_mm':ws[0][1],'u_width_b_mm':ws[1][0],'v_width_b_mm':ws[1][1]})
(OUT/'independent_8x64_pixel_overlap.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2))
