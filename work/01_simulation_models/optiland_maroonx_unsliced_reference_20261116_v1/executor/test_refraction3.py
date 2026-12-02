from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
d=np.array([[0.,0.,1.]]);N=np.array([0.,.5,-.866]);ratio=np.array([1/1.44]);cos=np.sum(d*N,axis=-1);tan=ratio[...,None]*(d-cos[...,None]*N);rad=1-np.sum(tan*tan,axis=-1);print(cos,rad,k.refract(d,N,ratio))
a=math.radians(60);i=math.radians(30);N1=np.array([0,math.sin(i),-math.cos(i)]);N2=np.array([0,-math.sin(a-i),-math.cos(a-i)]);L=np.array([400.]);n=k.index(L);di=k.refract(d,N1,1/n);print('di',di,'dot2',np.sum(di*N2));print('out',k.refract(di,N2,n))