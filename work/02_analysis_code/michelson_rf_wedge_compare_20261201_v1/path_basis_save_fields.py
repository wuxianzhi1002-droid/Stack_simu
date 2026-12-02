import json,sys,importlib.util,os
from pathlib import Path
import numpy as np
from scipy.interpolate import BarycentricInterpolator
p=Path(__file__).with_name('lct_polar_new.py');sp=importlib.util.spec_from_file_location('m',p);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);f=np.load(m.O/f'mode{m.w:g}_2_1_1.npz')['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;F,W=m.calc(f,24,64);phase=np.exp(1j*m.k*np.array([z['chief'][4] for z in m.models[1:]]));env=F[1:]/phase[:,None,None,None,None];full=np.einsum('i,ircyx->rcyx',m.co,F[1:]);ref=-.5*F[0];C=np.sum(full*np.conj(ref)*W[None,None],axis=(1,2,3));Ps=np.sum(abs(full)**2*W[None,None],axis=(1,2,3));out=[]
for nodes in [[0,1,2,3,6,12],[0,1,2,3,4,6,8,10,12],[0,1,2,3,4,5,6,7,9,10,12]]:
 predpaths=BarycentricInterpolator(nodes,env[nodes],axis=0)(np.arange(13))*phase[:,None,None,None,None];pred=np.einsum('i,ircyx->rcyx',m.co,predpaths);Cp=np.sum(pred*np.conj(ref)*W[None,None],axis=(1,2,3));Pp=np.sum(abs(pred)**2*W[None,None],axis=(1,2,3));out.append({'nodes':nodes,'max_rel_C':float(max(abs(C-Cp)/abs(C))),'max_abs_C':float(max(abs(C-Cp))),'max_rel_Ps':float(max(abs(Ps-Pp)/Ps))})
np.savez_compressed(m.BASE/f'full13_singlemode_fields_{m.w:g}_2_1_1.npz',fields=F,weights=W);(m.BASE/f'path_basis_refinement_with_fields_{m.w:g}.json').write_text(json.dumps(out,indent=2));print(os.environ['RF_CASE'],m.w,json.dumps(out,indent=2))
