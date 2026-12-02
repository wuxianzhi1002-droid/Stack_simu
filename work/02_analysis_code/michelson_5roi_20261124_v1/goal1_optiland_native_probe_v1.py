"""Test Optiland native viewer for fixed shared Michelson arms."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from optiland import optic,materials
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/goal1_native_probe_01';O.mkdir(parents=True,exist_ok=False)
a=np.pi/4;n=np.array([-np.sin(a),0,np.cos(a)]);back=3*n;cf=np.array([100.,0,0]);cb=cf-3*n;glass=materials.IdealMaterial(n=1.470127387399971)
def surf(pos,mat='air',ry=-a):return dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=ry,material=mat,aperture=50.)
for kind in ('reflected','transmitted'):
 if kind=='reflected':seq=[surf([0,0,0],'mirror'),surf(cf,glass),surf(cb),surf([200,0,0],'mirror',np.pi/2),surf(cb,glass),surf(cf),surf([0,0,0],glass),surf(back),surf([-100,0,0],'air',np.pi/2)]
 else:seq=[surf([0,0,0],glass),surf(back),surf([0,0,200],'mirror',0),surf(back,glass),surf([0,0,0],'mirror'),surf(back),surf([-100,0,0],'air',np.pi/2)]
 o=optic.Optic(kind);o.surfaces.add(index=0,z=-100)
 for i,s in enumerate(seq,1):o.surfaces.add(index=i,is_stop=(i==1),**s)
 o.set_aperture('EPD',1.6);o.fields.set_type('object_height');o.fields.add(y=0);o.wavelengths.add(.4,is_primary=True)
 fig,ax=o.draw(fields='all',wavelengths='primary',num_rays=5,projection='XZ',figsize=(9,6),title=kind);fig.savefig(O/f'{kind}.png',dpi=150);print(kind,'ok',flush=True)
