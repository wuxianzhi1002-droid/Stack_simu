from pathlib import Path
import importlib.util,numpy as np,math
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
for A,i in [(60,30),(60,0),(60,15),(60,45),(30,15),(70,20),(30,0)]:
 k.GEOM={'apex':A,'incidence':i,'density':600,'order':-1};print(A,i,k.cross(np.array([[0.,0.,1.]]),np.array([400.]),'prism'))