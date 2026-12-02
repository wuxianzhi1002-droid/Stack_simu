"""API enum repair for explicit pre-stop POP resampling. Optical design unchanged."""
from nominal_train_v2 import *
from nominal_train_v2 import build as build_v2
def build(Z,s,mount_y_deg=-1.,rf_decenter_mm=(0.,0.),resample=False,grid=512):
    build_v2(Z,s,mount_y_deg,rf_decenter_mm,False,grid)
    if resample:
        p=s.LDE.GetSurfaceAt(5).PhysicalOpticsData
        p.ResampleAfterRefraction=True;p.AutoResample=False
        p.XSampling=getattr(Z.Editors.LDE.XYSampling,f'S{grid}');p.YSampling=getattr(Z.Editors.LDE.XYSampling,f'S{grid}')
        p.XWidth=1.6;p.YWidth=1.6
    s.UpdateStatus()
