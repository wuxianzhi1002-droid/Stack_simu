"""Relocate empty reference/CB planes so every segment is physically forward.

Keeps all actual optical surfaces and the physical source focus fixed. Moves
the initial POP reference 20mm towards the source, with matching source offset.
Moves the entry and exit CB planes without changing their net rigid transform.
"""
import numpy as np
from model_v3 import connect,trace,frame
from model_v3 import build as base_build,geometry as base_geometry

SOURCE_TO_REFERENCE_MM=183.2

def build(Z,s,wave_nm=400.,pol='x'):
    changes=base_build(Z,s,wave_nm,pol)
    physical=(3,6,8,10,13,15)
    before={i:frame(s,i) for i in physical}; anchor=before[3][1].copy()
    def thickness(i,value):
        row=s.LDE.GetSurfaceAt(i);old=float(row.Thickness);row.Thickness=float(value)
        changes.append({'surface':i,'field':'empty_reference_Thickness_mm','before':old,'after':float(value)})
    def decenter(i,j,delta):
        cell=s.LDE.GetSurfaceAt(i).GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{j}'))
        old=float(cell.DoubleValue);cell.DoubleValue=old+float(delta)
        changes.append({'surface':i,'field':f'empty_reference_Par{j}_mm','before':old,'after':float(cell.DoubleValue)})
    R1,_=frame(s,1);R2,_=frame(s,2)
    shift=R1.T@(-5.*R2[:,2])
    thickness(0,SOURCE_TO_REFERENCE_MM)
    thickness(1,20.+shift[2]);decenter(2,1,shift[0]);decenter(2,2,shift[1]);thickness(2,5.)
    s.UpdateStatus()
    R10,_=frame(s,10);R11,_=frame(s,11)
    shift=R10.T@(-5.*R11[:,2])
    thickness(10,shift[2]);decenter(11,1,shift[0]);decenter(11,2,shift[1]);thickness(11,-95.)
    s.UpdateStatus();newanchor=frame(s,3)[1]
    for i in physical:
        R,o=frame(s,i);oldR,oldo=before[i]
        assert np.max(abs(R-oldR))<1e-12,(i,'physical surface rotation changed')
        assert np.max(abs((o-newanchor)-(oldo-anchor)))<1e-9,(i,'physical surface location changed')
    # Same source focus relative to mirror: 183.2+16.464466+3.535534 =203.2mm.
    assert abs(float(s.LDE.GetSurfaceAt(0).Thickness)+float(s.LDE.GetSurfaceAt(1).Thickness)+5.*float(R2[2,2])-203.2)<1e-9
    return changes

def geometry(Z,s):
    report,a=base_geometry(Z,s)
    report['physical_surfaces_preserved_relative_to_mirror']=True
    report['source_to_POP_reference_mm']=SOURCE_TO_REFERENCE_MM
    report['reference_plane_relocation_requires_matching_POP_source_offset']=True
    return report,a
