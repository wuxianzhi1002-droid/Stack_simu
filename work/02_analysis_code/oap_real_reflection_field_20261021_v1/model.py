"""Correct real post-MIRROR propagation; do not change the catalog conic or coating.

The old file is loaded read-only. Downstream physical distances are negative
after one reflection, and the exit CB decenter follows the physical -Y branch.
"""
import sys
import numpy as np
from common import ROOT,SOURCE,sha
sys.path.insert(0,str(ROOT/'work/02_analysis_code/zemax_pop_validation_20261019_v1'))
from connect_probe import connect

def build(Z,s,wave_nm=400.,pol='x'):
    assert sha(SOURCE)=='474342c7ad8d40765c2a6a9944b04012007ed3107b66b57bd354a8505b7a7034'
    s.LoadFile(str(SOURCE),False)
    changes=[]
    for i in (3,6,8,11,13):
        row=s.LDE.GetSurfaceAt(i);before=float(row.Thickness);assert before>0
        row.Thickness=-before;changes.append({'surface':i,'field':'Thickness_mm','before':before,'after':-before})
    cell=s.LDE.GetSurfaceAt(4).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2)
    before=float(cell.DoubleValue);cell.DoubleValue=-before
    changes.append({'surface':4,'field':'CoordinateBreak_Par2_mm','before':before,'after':-before})
    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave_nm/1000.
    s.SystemData.Polarization.Unpolarized=False
    s.SystemData.Polarization.Jx=float(pol=='x');s.SystemData.Polarization.Jy=float(pol=='y')
    s.UpdateStatus()
    if str(s.GetCurrentStatus()):raise RuntimeError(str(s.GetCurrentStatus()))
    return changes

def frame(s,i):
    m=s.LDE.GetGlobalMatrix(i,*([0.]*12));assert m[0]
    a=np.array([float(x) for x in m[1:]]);return a[:9].reshape(3,3),a[9:]

def trace(Z,s,surface,points):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateNormUnpol(len(points),Z.Tools.RayTrace.RaysType.Real,surface)
        mode=__import__('System').Enum.Parse(Z.Tools.RayTrace.OPDMode,'None')
        for px,py in points:d.AddRay(1,0.,0.,float(px),float(py),mode)
        tool.RunAndWaitForCompletion();d.StartReadingResults()
        r=np.array([[float(v) for v in d.ReadNextResult(0,0,0,*([0.]*11))] for _ in points])
    finally:tool.Close()
    assert np.isfinite(r).all() and np.all(r[:,0]==1) and np.all(r[:,2:4]==0),(surface,r[:,2:4].tolist())
    R,o=frame(s,surface);sign=-1 if surface>=3 else 1
    return {'raw':r,'R':R,'origin':o,'position':r[:,4:7]@R.T+o,
            'physical_direction':sign*(r[:,7:10]@R.T),'normal':r[:,10:13]@R.T}

def geometry(Z,s):
    points=[(0.,0.)]+[(r*np.cos(t),r*np.sin(t)) for r in (.4,.8,.95) for t in np.arange(16)*2*np.pi/16]
    a={i:trace(Z,s,i,points) for i in (1,2,3,5,6,8,10,13,15)}
    normal=a[3]['normal'];normal/=np.linalg.norm(normal,axis=1)[:,None]
    di=a[2]['physical_direction'];do=a[3]['physical_direction']
    er=np.linalg.norm(di-2*np.sum(di*normal,axis=1)[:,None]*normal-do,axis=1)
    segments={}
    for i,j in ((3,5),(5,6),(6,8),(8,10),(10,13),(13,15)):
        distance=np.sum((a[j]['position']-a[i]['position'])*a[i]['physical_direction'],axis=1)
        segments[f'{i}_to_{j}']={'min_mm':float(distance.min()),'max_mm':float(distance.max()),'chief_mm':float(distance[0]),
                               'pass':bool(distance.min()>=-1e-8 and (distance[0]>0 or i==5))}
    delta=a[5]['raw'][:,13]-a[3]['raw'][:,13]
    report={'rays':len(points),'surface3_material':str(s.LDE.GetSurfaceAt(3).Material),
            'reflection_error_max':float(er.max()),'segments':segments,
            'mirror_to_stop_optical_path_delta_mm':[float(delta.min()),float(delta.max())],
            'direction_std_after_oap':np.std(do,axis=0).tolist(),
            'chief_physical_after_oap':do[0].tolist(),'chief_stop_global_mm':a[5]['position'][0].tolist()}
    report['passed']=bool(er.max()<1e-10 and delta.min()>0 and all(x['pass'] for x in segments.values()))
    return report,a
