import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D);orders=[45,46];wls=[580.1614901745317,567.5806377802955];rows=[];hulls={}
for name,nr,na,pnr,pna in [('core8x64',8,64,4,24),('pupil8x64',4,24,8,64)]:
 hs=[]
 for m,wl in zip(orders,wls):
  core=s.nodes(nr,na,.1);pupil=s.nodes(pnr,pna,12.5);z=s.trace(P,F,mat,m,np.array([wl]),core[None,:,:],pupil,c1,c2,n400,D,cam);hh=s.hull(np.column_stack([z['u'],z['v']]));hs.append(hh);pix=set(map(tuple,np.column_stack([z['ix'],z['iy']])[z['inside']].tolist()));rows.append({'mode':name,'order':m,'u_width_mm':float(np.ptp(z['u'])),'v_width_mm':float(np.ptp(z['v'])),'pixels':len(pix),'alive_fraction':[float(a.mean()) for a in z['alive'].T]})
 g=s.gap(hs[0],hs[1]);common=[]
 # Reference exact sampled pixel overlap at matching base grid is preserved in the earlier records; this level records SAT only.
 rows[-1]['pair_hull_gap_mm']=g
(OUT/'independent_8x64_refinement.json').write_text(json.dumps({'rows':rows,'scope':'One-factor 8x64 refinements at the confirmed worst order/wavelength pair; overlap support remains independent of center-distance search.'},indent=2),encoding='utf8');print(json.dumps(rows,indent=2))
