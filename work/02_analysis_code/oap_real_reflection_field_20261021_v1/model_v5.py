"""Preserve geometric source angular support after moving the first reference.

Entrance pupil diameter refers to the empty first reference, not the unchanged
physical D1mm stop. Scale EPD by the corresponding source distance so the same
normalized rays still illuminate the same actual optical points.
"""
from model_v4 import connect,trace,frame,geometry,SOURCE_TO_REFERENCE_MM
from model_v4 import build as base_build

def build(Z,s,wave_nm=400.,pol='x'):
    changes=base_build(Z,s,wave_nm,pol)
    before=float(s.SystemData.Aperture.ApertureValue)
    after=before*SOURCE_TO_REFERENCE_MM/203.2
    s.SystemData.Aperture.ApertureValue=after;s.UpdateStatus()
    changes.append({'surface':1,'field':'reference_EPD_mm_same_source_angle','before':before,'after':after})
    return changes
