"""Closed convex sample envelopes; robust when section vertex counts differ.

These are support visualizations, not optical material or irradiance contours.
Boundary positions are projected onto transverse endpoint planes. At degenerate
caustics only, a 1 um drawing floor avoids invalid zero-volume CAD.
"""
import numpy as np
import cadquery as cq
import vtk
from external_rays import unit
from cad_geometry import basis,vec,hull

def ray_envelope(a,b,section_a,section_b):
    a,b=np.asarray(a),np.asarray(b)
    axis=unit(b-a); x,y=basis(axis); length=float(np.linalg.norm(b-a))
    vertices=[]
    for z,center,cloud in [(0.,a,section_a),(length,b,section_b)]:
        offsets=np.asarray(cloud)-center
        boundary=hull([(np.dot(v,x),np.dot(v,y)) for v in offsets])
        if len(boundary)<3:
            boundary=[(.001*np.cos(t),.001*np.sin(t)) for t in np.linspace(0,2*np.pi,12,endpoint=False)]
        vertices.extend([(u,v,z) for u,v in boundary])
    coordinates=np.asarray(vertices)
    scale=np.maximum(np.ptp(coordinates,axis=0),1e-9)
    points=vtk.vtkPoints(); points.SetDataTypeToDouble()
    for p in coordinates/scale: points.InsertNextPoint(*p)
    poly=vtk.vtkPolyData(); poly.SetPoints(points)
    tetra=vtk.vtkDelaunay3D(); tetra.SetInputData(poly); tetra.SetTolerance(1e-10); tetra.SetOffset(10.); tetra.BoundingTriangulationOff()
    surface=vtk.vtkDataSetSurfaceFilter(); surface.SetInputConnection(tetra.GetOutputPort())
    triangles=vtk.vtkTriangleFilter(); triangles.SetInputConnection(surface.GetOutputPort()); triangles.Update()
    mesh=triangles.GetOutput()
    normalized=np.array([mesh.GetPoint(k) for k in range(mesh.GetNumberOfPoints())])
    coordinates=normalized*scale
    world_points=a+coordinates[:,0,None]*x+coordinates[:,1,None]*y+coordinates[:,2,None]*axis
    centroid=normalized.mean(axis=0)
    faces=[]
    for cell_index in range(mesh.GetNumberOfCells()):
        cell=mesh.GetCell(cell_index)
        indices=np.array([cell.GetPointId(k) for k in range(3)])
        pts=normalized[indices]
        if np.dot(np.cross(pts[1]-pts[0],pts[2]-pts[0]),pts.mean(axis=0)-centroid)<0: indices=indices[[0,2,1]]
        wire=cq.Wire.makePolygon([vec(world_points[k]) for k in indices],close=True)
        faces.append(cq.Face.makeFromWires(wire))
    solid=cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    if not solid.isValid() or solid.Volume()<=0: raise ValueError('Invalid finite-ray convex envelope')
    cleaned=solid.clean()
    return cleaned if cleaned.isValid() else solid
