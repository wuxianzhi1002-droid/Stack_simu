"""Fixed 400nm native mechanical centering after the reflection-branch repair.

Only two RF mount translations are adjusted, using known native chief-ray
intersections. No angle, conic, film, unknown cavity parameter or wavefront is fitted.
One alignment is reused at every wavelength; chromatic walk remains explicit.
"""
import numpy as np
from model_v2 import connect,frame,trace
from model_v2 import build as base_build,geometry as base_geometry
ALIGNMENT=None
ALIGNMENT_HISTORY=[]

def build(Z,s,wave_nm=400.,pol='x'):
    global ALIGNMENT
    if ALIGNMENT is None:
        base_build(Z,s,400.,pol)
        cells=[s.LDE.GetSurfaceAt(12).GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{j}')) for j in (1,2)]
        def position():return trace(Z,s,15,[(0.,0.)])['raw'][0,4:6]
        for iteration in range(4):
            p=position();values=np.array([float(c.DoubleValue) for c in cells]);ALIGNMENT_HISTORY.append({'iteration':iteration,'translation_mm':values.tolist(),'chief_local_mm':p.tolist()})
            if np.linalg.norm(p)<1e-9:break
            J=np.empty((2,2));step=.001
            for j,c in enumerate(cells):
                c.DoubleValue=float(values[j]+step);s.UpdateStatus();J[:,j]=(position()-p)/step
                c.DoubleValue=float(values[j]);s.UpdateStatus()
            shift=np.linalg.solve(J,-p)
            for c,v in zip(cells,values+shift):c.DoubleValue=float(v)
            s.UpdateStatus()
        assert np.linalg.norm(position())<1e-9,'Fixed native alignment failed, do not loosen gate'
        ALIGNMENT=[float(c.DoubleValue) for c in cells]
    changes=base_build(Z,s,wave_nm,pol)
    for j,value in zip((1,2),ALIGNMENT):
        cell=s.LDE.GetSurfaceAt(12).GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{j}'))
        before=float(cell.DoubleValue);cell.DoubleValue=value
        changes.append({'surface':12,'field':f'fixed400nm_center_Par{j}_mm','before':before,'after':value})
    s.UpdateStatus();return changes

def geometry(Z,s):
    report,a=base_geometry(Z,s)
    report['fixed_400nm_mount_translation_mm']=ALIGNMENT
    report['fixed_alignment_history']=ALIGNMENT_HISTORY
    return report,a
