from pathlib import Path
import json,sys
import numpy as np
from scipy.optimize import least_squares
R=Path(__file__).resolve().parent;ROOT=R.parents[3];sys.path.insert(0,str(R));import fit_common_focus_plane_v1 as f
j=json.loads((R/'common_focus_plane_fit_v1.json').read_text());z=np.load(R/'common_focus_plane_fit_samples.npz');P=z['post_OAP_position_mm'];L=z['post_OAP_direction'];train=z['train'];held=~train;cfg=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json').read_text());D=cfg['actual_native_geometry']['single60']['camera_detector']['D'];out=[]
for weight in [.3,.1]:
 def residual(x):
  uv,t=f.spots(x,D,P[train],L[train]);return ((uv-uv.mean(1,keepdims=True))*[weight,1]).ravel()
 fit=least_squares(residual,j['optimization']['x'],bounds=([-10,-8,-8],[10,8,8]),max_nfev=100,ftol=1e-10,xtol=1e-10,gtol=1e-10);uv,t=f.spots(fit.x,D,P,L);c,n,u,v=f.plane(fit.x,D);out.append({'main_residual_weight':weight,'parameters':fit.x.tolist(),'success':bool(fit.success),'heldout':f.stats(uv,held),'train':f.stats(uv,train),'plane':{'center_design_mm':c.tolist(),'normal_design':n.tolist(),'main_axis_design':u.tolist(),'cross_axis_design':v.tolist()}})
x={'task_id':j['task_id'],'scope':'Diagnostic merit tradeoff for common plane only, same 6480 saved native outgoing rays; main/cross refer to detector axes, not a proof of global optimum or a physical new CCD; optimization uses training rays only','baseline_heldout':j['baseline_heldout'],'balanced_2D_heldout':j['fit_heldout'],'weighted_examples':out};(R/'focus_merit_tradeoff_v1.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
