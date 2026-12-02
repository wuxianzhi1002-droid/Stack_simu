from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
P=k.parameters(blaze=63.4,density=200,entrance_F=12,compression=1,camera_F=2,pitch=.45,pixel=15);P.update({'cross_apex':60,'cross_incidence':30,'cross_density':200,'cross_order':-1});a=math.radians(P['blaze']);d0=np.array([-math.sin(a),0,-math.cos(a)])
for kind in ['prism','grism']:
 print(kind,k.cross(d0[None,:],np.array([400.]),kind),k.cross(np.array([[0.,0.,1.]]),np.array([400.]),kind), k.pupil_jacobian(P,kind,400))