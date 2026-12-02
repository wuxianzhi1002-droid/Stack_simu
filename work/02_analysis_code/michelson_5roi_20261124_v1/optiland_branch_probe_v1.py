"""Optiland planar branch geometry probe, not the actual plate interferometer."""
import json
from pathlib import Path
import numpy as np
from optiland import optic
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/optiland_branch_probe_01';OUT.mkdir(parents=True,exist_ok=False)
o=optic.Optic(name='Planar reflected arm feasibility probe')
for i,kw in enumerate([dict(z=-100),dict(z=0,ry=-np.pi/4,material='mirror'),dict(x=200,z=0,ry=np.pi/2,material='mirror'),dict(z=0,ry=-np.pi/4),dict(x=-100,z=0,ry=np.pi/2)]):o.add_surface(index=i,**kw)
r=RealRays(x=[0.],y=[0.],z=[-100.],L=[0.],M=[0.],N=[1.],intensity=[1.],wavelength=[.4]); rows=[]
for j in range(1,len(o.surfaces)):
 o.surfaces[j].trace(r);rows.append({'index':j,'xyz':[float(r.x[0]),float(r.y[0]),float(r.z[0])],'direction':[float(r.L[0]),float(r.M[0]),float(r.N[0])],'opd':float(r.opd[0]),'intensity':float(r.i[0])})
report={'scope':'Single planar reflected arm only, 45deg beam splitter represented by ideal mirror, second encounter transparent; no glass, compensation plate, other arm or interference.','rays':rows,'optiland_version':'0.6.2'}
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8'); print(json.dumps(report,indent=2))
