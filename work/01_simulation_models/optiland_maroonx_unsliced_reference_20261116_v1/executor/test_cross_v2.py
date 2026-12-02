from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
print('refract +',k.refract(np.array([[0.,0.,1.]]),np.array([0.,0.,1.]),np.array([1.])))
print('prism',k.cross(np.array([[0.,0.,1.]]),np.array([400.]),'prism'))