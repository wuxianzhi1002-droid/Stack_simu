import json,sys,ast,importlib.util,argparse
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/private_simulation';p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('fixed',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));import os;case_name=os.environ['ABCD_BLIND'];O=O/case_name;O.mkdir(parents=True,exist_ok=True);tt=json.loads((O.parent/'blind_cases_private.json').read_text());priv=next(v for v in tt['cases'] if v['id']==case_name);gg=json.loads((R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/geometry_alignment.json').read_text())['cases']['parallel_aligned'];outer=np.array(gg['outer_vertex_mm']);mouth=np.array(gg['mouth_vertex_mm']);no=np.array(gg['outer_normal']);nl=np.array(gg['mouth_normal']);basis=np.array(gg['basis']);beta=np.deg2rad([priv['beta_x_deg'],priv['beta_y_deg']]);nr=nl-basis[0]*np.tan(beta[0])-basis[1]*np.tan(beta[1]);nr/=np.linalg.norm(nr);rear=mouth+priv['L_um']/1000*nl;sample=(outer,mouth,rear,no,nl,nr,basis);fn=ast.parse((R/'work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/trace_13.py').read_text());func=next(x for x in fn.body if isinstance(x,ast.FunctionDef) and x.name=='armN');env={'m':m,'sample':sample,'np':np};exec(compile(ast.fix_missing_locations(ast.Module(body=[func],type_ignores=[])),'trace_13.py','exec'),env);armN=env['armN']
parser=argparse.ArgumentParser();parser.add_argument('--wavelength',type=float,required=True);w=parser.parse_args().wavelength;rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);results=[]
for name,arm in [('reference',m.arm('reference',w))]+[(f'path{j}',armN(w,j)) for j in range(13)]:
 def evaluate(z):
  # Input plane z=0 immediately before the tilted BS, back-projected geometrically to P0.
  xx,yy,qx,qy=z;v=m.direction(np.array([qx,qy]));p=np.array([xx,yy,-100.])-v/v[2]*100.;p[2]=-100.
  a=m.trace(arm,p,v,w);b,xy,clear,blocked=relay.continue_trace(rel,a,w);d=np.array(b[-1]['direction'])@relay.basis
  return np.r_[xy,d[:2],b[-1]['opl_mm']-100./v[2]],not blocked and all(v['native_alive'] for v in a+b)
 z=np.zeros(4);origin,valid=evaluate(z);eps=np.array([.001,.001,1e-5,1e-5]);jac=np.column_stack([(evaluate(z+np.eye(4)[i]*eps[i])[0]-evaluate(z-np.eye(4)[i]*eps[i])[0])/(2*eps[i]) for i in range(4)])
 errs=[]; actions=[]
 A=jac[:2,:2];B=jac[:2,2:4];D=jac[2:4,2:4];Bi=np.linalg.inv(B)
 for x in [-.4,.4]:
  for y in [-.4,.4]:
   for q in [-.001,.001]:
    zz=np.array([x,y,q,-q]);r,v=evaluate(zz);approx=origin+jac@zz;errs.append([v,float(np.linalg.norm(r[:2]-approx[:2])),float(np.linalg.norm(r[2:4]-approx[2:4]))]);xx=zz[:2]; yy=r[:2]-origin[:2]; S=origin[4]+origin[2:4]@yy+0.5*xx@(Bi@A)@xx-yy@(Bi.T)@xx+0.5*yy@(D@Bi)@yy;actions.append(float((r[4]-S)*1e6))
 mat=jac[:4,:];aa,bb,cc,dd=mat[:2,:2],mat[:2,2:],mat[2:,:2],mat[2:,2:];sym=np.block([[np.zeros((2,2)),np.eye(2)],[-np.eye(2),np.zeros((2,2))]]);err=np.linalg.norm(mat.T@sym@mat-sym)
 results.append(dict(name=name,chief=origin.tolist(),jacobian=jac.tolist(),B_mm=bb.tolist(),det_B=float(np.linalg.det(bb)),symplectic_residual=float(err),max_image_position_error_mm=max(r[1] for r in errs),max_output_slope_error=max(r[2] for r in errs),max_action_error_nm=max(abs(a) for a in actions),all_valid=all(r[0] for r in errs)))
 print(name,results[-1],flush=True)
(O/f'ray_lct_all_{w:g}.json').write_text(json.dumps(results,indent=2),encoding='utf8')
