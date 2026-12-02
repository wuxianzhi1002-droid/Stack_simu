import json,sys,importlib.util
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];BASE=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';O=BASE/'corrected_v4';O.mkdir(exist_ok=True);p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('model_independent',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));wave=200.;arm=m.arm('reference',wave);rel=relay.optic(wave,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);sys.argv=[sys.argv[0],'--wavelength','200'];mods=[]
for name in ['lct_polar_dynamic','lct_polar_corrected_v4']:
 p=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1'/f'{name}.py';spec=importlib.util.spec_from_file_location(name,p);o=importlib.util.module_from_spec(spec);sys.modules[name]=o;spec.loader.exec_module(o);o.models=o.models[:1];mods.append(o)
N=1024;dx=.003125;axis=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(axis,axis);waist=.3;k=2*np.pi/.0002;results=[]
for qx,qy in [(0.,0.),(.003,.003),(-.003,.003),(.003,-.003),(-.003,-.003)]:
 q=np.array([qx,qy]);v=m.direction(q);p=m.P0-np.r_[100*q/v[2],0.];a=m.trace(arm,p,v,wave);b,xy,_,blocked=relay.continue_trace(rel,a,wave);assert not blocked;f=np.zeros((2,N,N),complex);f[0]=np.exp(-(X*X+Y*Y)/waist**2)*np.exp(1j*k*(qx*X+qy*Y))*dx
 for tag,o in zip(['old_B_inverse_transpose','corrected_B_inverse'],mods):
  o.centers=np.repeat(xy[None,:],5,axis=0);field,W=o.calc(f,32,96);E=field[0,0];I=np.sum(abs(E)**2,axis=0);t,tw=np.polynomial.legendre.leggauss(32);rad=.05*(t+1);angle=2*np.pi*np.arange(96)/96;U=rad[:,None]*np.cos(angle)[None,:];V=rad[:,None]*np.sin(angle)[None,:];c=np.array([np.sum(U*I*W),np.sum(V*I*W)])/np.sum(I*W);results.append(dict(mapping=tag,qx=qx,qy=qy,ray_fiber_xy_mm=xy.tolist(),wave_centroid_offset_um=(1000*c).tolist(),wave_centroid_error_um=float(1000*np.linalg.norm(c))))
print(json.dumps(results,indent=2));(O/'lct_ray_wave_control_200_q3.json').write_text(json.dumps(results,indent=2))
