from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
d=np.array([[0.,0.,1.]]);N=np.array([0.,.5,-.866]);ratio=np.array([1/1.44]);cos=np.sum(d*N,axis=-1);tan=ratio[...,None]*(d-cos[...,None]*N);rad=1-np.sum(tan*tan,axis=-1);print(cos,tan,rad,k.refract(d,N,ratio))