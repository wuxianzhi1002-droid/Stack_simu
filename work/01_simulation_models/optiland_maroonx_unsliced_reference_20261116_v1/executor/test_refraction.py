from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
d=np.array([[0.,0.,1.]]);L=np.array([400.]);n=k.index(L);A=math.radians(60);i=math.radians(30);N1=np.array([0,math.sin(i),-math.cos(i)]);N2=np.array([0,-math.sin(A-i),-math.cos(A-i)]);di=k.refract(d,N1,1/n);print('n',n,'N1',N1,'di',di,'dot',di@N2);print('out',k.refract(di,N2,n));