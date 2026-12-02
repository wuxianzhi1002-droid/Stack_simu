"""Independent fixed physical-layout repair of frozen v13 native implementation."""
from pathlib import Path
import importlib.util,hashlib,math
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];P=C.with_name('multifiber_echelle_zemax_20261101_v13')/'run_native_p1.py'
if hashlib.sha256(P.read_bytes()).hexdigest()!='572fe15dd69dfd0a30dd2dc66d0de5d1577230135f7b8d35a5eee48263108bef':raise RuntimeError('frozen v13 changed')
sp=importlib.util.spec_from_file_location('p1_v13_frozen',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base)
base.CODE=C;base.OUT=ROOT/'work/04_results_and_datasets'/C.name;base.MODELS=ROOT/'work/01_simulation_models'/C.name
oldbuild=base.build;oldsurface=base.Builder.surface
def build(Z,s,c,seed):
    center=np.array([55.,0.,300.]);off=c['collimator_offaxis_mm'];sag=-off*off/2000
    theta=math.atan2(50,498.75)-math.atan2(off,500+sag)
    co,si=math.cos(theta),math.sin(theta);T=np.array([[co,0,si],[0,1,0],[-si,0,co]])
    downstream=False
    def surface(self,name,P,R,**kw):
        P=np.array(P,dtype=float);R=np.array(R,dtype=float)
        if name=='C_spectrometer_OAP':
            kw['semi']=280;kw['aper']={'type':'circle','radius':48,'dx':off};P=center+T@(P-center);R=T@R
        elif name not in ['R1_relay_OAP','R2_relay_OAP']:
            P+=np.array([off-50,0,0])
            if name in ['Camera_OAP','Fixed_8192_detector']:
                P+=(c['camera_after_P3_mm']-240)*np.array(seed['camera_reference_direction'])
            if name=='Camera_OAP':kw['semi']=400;kw['aper']={'type':'circle','radius':c['camera_clear_radius_mm'],'dx':c['camera_offaxis_mm']}
            if name=='Fixed_8192_detector':P+=R@np.array([*c['detector_common_shift_mm'],0])
            P=center+T@(P-center);R=T@R
        return oldsurface(self,name,P,R,**kw)
    base.Builder.surface=surface
    try:b,body=oldbuild(Z,s,c,seed)
    finally:base.Builder.surface=oldsurface
    for prism in body['prism_bodies']:
        prism['vertices_mm_physical_frame']=[(center+T@(np.array(v)+[off-50,0,0]-center)).tolist() for v in prism['vertices_mm_physical_frame']]
        for key in ['entry_chief_mm','exit_chief_mm']:prism[key]=(center+T@(np.array(prism[key])+[off-50,0,0]-center)).tolist()
        prism['normals']=[(T@np.array(n)).tolist() for n in prism['normals']]
    body['layout_repair']={'collimator_offaxis_mm':off,'spectrometer_rigid_rotation':T.tolist(),'camera_after_P3_mm':c['camera_after_P3_mm'],'detector_common_shift_mm':c['detector_common_shift_mm'],'frozen_native_dependency_sha256':hashlib.sha256(Pdep.read_bytes()).hexdigest()}
    return b,body
Pdep=P;base.build=build
if __name__=='__main__':raise SystemExit(base.main())
