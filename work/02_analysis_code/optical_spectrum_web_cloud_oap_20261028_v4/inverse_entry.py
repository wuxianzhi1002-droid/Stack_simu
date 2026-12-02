"""Use user bounds consistently in the exact retained blind optimizer calls.

No generation parameters or prior fit are loaded. Default settings reproduce
the old bounds; variable bounds only change the declared search domain/grid.
"""
import json
from pathlib import Path
import numpy as np
import inverse_backend_v2 as backend
root=Path(__file__).resolve().parent.parent
values=json.loads((root/'data/bounds.json').read_text(encoding='utf-8'))
names=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
pairs=np.asarray([values[n] for n in names],dtype=float)
assert pairs.shape==(7,2) and np.isfinite(pairs).all() and (pairs[:,0]<pairs[:,1]).all()
backend.LO=pairs[:,0].copy();backend.HI=pairs[:,1].copy()
source=Path(__file__).with_name('run_inverse_v2.py');text=source.read_text(encoding='utf-8')
assert text.count('grid = np.linspace(95, 105, 501)')==1
text=text.replace('grid = np.linspace(95, 105, 501)','grid = np.linspace(LO[0], HI[0], 501)')
assert text.count('np.zeros((501, 2))')==1
text=text.replace('np.zeros((501, 2))','np.clip(np.zeros((501, 2)), LO[1:3], HI[1:3])')
exec(compile(text,str(source)+' [explicit user bounds]','exec'),{'__name__':'__main__','__file__':__file__})
