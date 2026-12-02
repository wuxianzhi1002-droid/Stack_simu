"""Stable optical identifiers shared by STEP names, JSON and annotated views."""
import numpy as np
from external_rays import world

CATALOG={
 'SOURCE':('O01','EQ99X_LASER_DRIVEN_BROADBAND_SOURCE','EQ-99X 激光驱动宽带光源'),
 'M1':('O02','M1_ILLUMINATION_OAP_COLLIMATOR','M1：照明离轴抛物面准直镜'),
 'ILLUM_AP':('O03','ILLUMINATION_DIAMETER_STOP_1MM','照明光阑：名义束径 1 mm'),
 'SHUTTER':('O04','ILLUMINATION_SHUTTER','照明快门／通光孔'),
 'BS':('O05','WIDEBAND_BEAMSPLITTER','宽带分光镜：入射／返回分离'),
 'VIEWPORT_GLASS':('O06','VACUUM_VIEWPORT_WINDOW','近真空腔窗口玻璃'),
 'RF':('O07','RF_REFERENCE_FLAT_HEIGHT_DATUM','RF 参考平晶：下表面高度基准'),
 'WAFER':('O08','WAFER_300MM_TOP_SURFACE_PROXY','300 mm 硅片／顶表面代理'),
 'M2':('O09','M2_RECEIVE_OAP_COLLIMATOR','M2：接收离轴抛物面镜'),
 'RECEIVE_AP':('O10','RECEIVE_PUPIL_STOP','接收瞳孔光阑'),
 'M3':('O11','M3_OAP_SLIT_IMAGING_MIRROR','M3：入口成像离轴抛物面镜'),
 'FIELD_STOP':('O12','FIELD_STOP_SPEC_ENTRANCE_50UM','50 μm 视场光阑／谱仪入口'),
 'FOLD':('O13','SPEC_FOLD_MIRROR_45DEG','谱仪入口折叠镜：45° 入射'),
 'COLLIMATOR':('O14','SPEC_COLLIMATING_MIRROR','谱仪准直反射镜'),
 'PRISM':('O15','SPEC_CAF2_DOUBLE_PASS_PRISM','CaF2 交叉色散棱镜：双程'),
 'GRATING':('O16','SPEC_REFLECTIVE_ECHELLE_GRATING','反射式中阶梯光栅'),
 'CAMERA':('O17','SPEC_FOCUSING_CAMERA_MIRROR','谱仪成像／聚焦反射镜'),
 'CCD':('O18','SPEC_CCD_ACTIVE_AREA_PROXY','CCD 感光面代理'),
}

def step_name(key):
    code,english,_=CATALOG[key]
    return code+'__'+english

def labels(model,q,pose):
    internal={'FOLD':'fold','COLLIMATOR':'collimator','PRISM':'prism_center','GRATING':'grating','CAMERA':'detector_mirror','CCD':'detector_center'}
    result=[]
    for key,(code,english,chinese) in CATALOG.items():
        if key in internal: point=world(pose,q[internal[key]])
        else:
            inst=model.get(key); point=np.asarray(inst.pose.origin)
            if key=='SOURCE': point=np.asarray(inst.shape().Center().toTuple())
            if key=='WAFER':
                bb=inst.part.shape.BoundingBox()
                point=world(inst.pose,(bb.xmax*.65,0.,bb.zmax))
        result.append(dict(id=code,key=key,english=english,chinese=chinese,world_anchor_mm=point))
    return result
