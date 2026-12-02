"""Complete the coordinate correction: RF decenter follows the real branch.

Keep old geometric v1/fields_01 as provenance. This translation is fixed from
the old engineering alignment, not inversion truth or a wavelength-by-wavelength fit.
"""
import numpy as np
from common import SOURCE
from model import connect,frame,trace
from model import build as first_build,geometry as first_geometry

def build(Z,s,wave_nm=400.,pol='x'):
    changes=first_build(Z,s,wave_nm,pol)
    for par in (1,2):
        cell=s.LDE.GetSurfaceAt(12).GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{par}'))
        before=float(cell.DoubleValue);cell.DoubleValue=-before
        changes.append({'surface':12,'field':f'RF_CoordinateBreak_Par{par}_mm','before':before,'after':-before})
    s.UpdateStatus()
    return changes

def geometry(Z,s):
    report,a=first_geometry(Z,s)
    local=a[15]['raw'][0,4:7];direction=a[15]['raw'][0,7:10]
    report['RF_chief_local_mm']=local.tolist();report['RF_raw_direction']=direction.tolist()
    wave=s.SystemData.Wavelengths.GetWavelength(1).Wavelength*1000
    report['alignment_wavelength_nm']=400.
    report['RF_reference_origin_global_mm']=a[15]['origin'].tolist()
    # A fixed centered setup at 400nm only. Real dispersive walk at the other
    # wavelengths is measured and retained, never steered away separately.
    if abs(wave-400)<1e-9:
        report['RF_center_at_alignment_pass']=bool(np.linalg.norm(local[:2])<1e-7)
        report['passed']=bool(report['passed'] and report['RF_center_at_alignment_pass'])
    else:report['RF_center_at_alignment_pass']=None
    return report,a
