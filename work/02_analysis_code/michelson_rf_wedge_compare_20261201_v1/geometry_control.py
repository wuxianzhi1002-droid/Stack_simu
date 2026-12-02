import json,sys,ast,importlib.util,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('fixed',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');case=dict(g['case']);case.update(beta_x_deg=.008,beta_y_deg=.006);base=m.sample_geometry(case,g['RF_lower_vertex_mm'][0]);outer,center,rear,no,nl,nr,basis=base
# Rotate the whole sample's local geometry about the fixed cavity-mouth vertex.
def parallel(v):
 rot=Rotation.from_rotvec(np.array([0.,v[0],v[1]])).as_matrix();n=rot@nl;nr2=rot@nr;basis2=(rot@basis.T).T;return center-3*n,center,center+.1*n,n,n,nr2,basis2
def control():return center-3*nl,center,rear,nl,nl,nr,basis
ref=m.trace(m.arm('reference',400),m.P0,np.array([0.,0.,1.]),400);refout=np.array(ref[-1]['direction']);refpos=np.array(ref[-1]['xyz_mm']);refopl=ref[-1]['opl_mm']
def test(sample,w=400):
 rows=m.trace(m.arm('prompt',w,sample=sample),m.P0,np.array([0.,0.,1.]),w);return np.array(rows[-1]['direction']),np.array(rows[-1]['xyz_mm']),rows[-1]['opl_mm'],rows
def residual(v):
 d,_,_,_=test(parallel(v));return (d-refout)[1:3]
sol=least_squares(residual,[0.,0.],xtol=1e-13,ftol=1e-13,gtol=1e-13); assert sol.success
cases={'wedge':base,'parallel_aligned':parallel(sol.x),'parallel_unaligned_control':control()};out={'case':case,'baseline_geometry_sha256':hashlib.sha256((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_bytes()).hexdigest(),'alignment_definition':'one rigid rotation about fixed cavity-mouth vertex, optimize P1 direction difference vs reference at 400 nm; rear normal and local tangent basis rotate together; no per-wavelength adjustment','rotation_vector_rad':[0.,*sol.x.tolist()],'rotation_vector_deg':np.rad2deg(np.array([0.,*sol.x])).tolist(),'cases':{}}
for name,s in cases.items():
 d,p0,opl,rows=test(s);out['cases'][name]={'outer_vertex_mm':s[0].tolist(),'mouth_vertex_mm':s[1].tolist(),'rear_vertex_mm':s[2].tolist(),'outer_normal':s[3].tolist(),'mouth_normal':s[4].tolist(),'rear_normal':s[5].tolist(),'basis':s[6].tolist(),'output_direction':d.tolist(),'direction_minus_reference':(d-refout).tolist(),'output_xyz_mm':p0.tolist(),'position_minus_reference_mm':(p0-refpos).tolist(),'sample_minus_reference_opl_mm':opl-refopl,'chief_mouth_hit_mm':next(r['xyz_mm'] for r in rows if r['surface']=='RF lower prompt reflection')}
(O/'geometry_alignment.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
