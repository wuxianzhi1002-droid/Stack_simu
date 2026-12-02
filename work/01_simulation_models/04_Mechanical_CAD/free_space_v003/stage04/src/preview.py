"""Off-screen rendering of actual tessellated CAD, no native CAD application."""
from pathlib import Path
import vtk

def actor_for(shape,color):
    vertices,triangles=shape.tessellate(.35,.2)
    pts=vtk.vtkPoints()
    for v in vertices: pts.InsertNextPoint(*v.toTuple())
    cells=vtk.vtkCellArray()
    for tri in triangles:
        cells.InsertNextCell(3)
        for index in tri: cells.InsertCellPoint(index)
    poly=vtk.vtkPolyData(); poly.SetPoints(pts); poly.SetPolys(cells)
    normals=vtk.vtkPolyDataNormals(); normals.SetInputData(poly); normals.SplittingOff(); normals.Update()
    mapper=vtk.vtkPolyDataMapper(); mapper.SetInputConnection(normals.GetOutputPort())
    actor=vtk.vtkActor(); actor.SetMapper(mapper)
    actor.GetProperty().SetColor(*color[:3]); actor.GetProperty().SetOpacity(color[3])
    actor.GetProperty().SetAmbient(.22); actor.GetProperty().SetDiffuse(.78)
    return actor

def render(model,target,head=False):
    ren=vtk.vtkRenderer(); ren.SetBackground(.94,.96,.98)
    for i in model.instances:
        if head and i.group!='measurement_head': continue
        if not head and i.group in ('off_table_equipment','parked_accessories','unresolved_interfaces','base'): continue
        if not head and i.name in ('CHAMBER','LID'): continue  # cutaway display, solids still in STEP
        ren.AddActor(actor_for(i.shape(),i.part.color))
    if not head:
        for key,points in model.paths.items():
            for a,b in zip(points,points[1:]):
                source=vtk.vtkLineSource(); source.SetPoint1(*a); source.SetPoint2(*b)
                tube=vtk.vtkTubeFilter(); tube.SetInputConnection(source.GetOutputPort()); tube.SetRadius(.5); tube.SetNumberOfSides(8)
                mapper=vtk.vtkPolyDataMapper(); mapper.SetInputConnection(tube.GetOutputPort())
                actor=vtk.vtkActor(); actor.SetMapper(mapper); actor.GetProperty().SetColor(*((.08,.6,.4) if key=='illumination' else (.8,.2,.15)))
                ren.AddActor(actor)
    text=vtk.vtkTextActor(); text.SetInput('RF HEAD | gap = actual scale (0.1 mm nominal)' if head else 'FREE-SPACE RF v003 | dimension-driven proxies | chamber/lid hidden')
    text.GetTextProperty().SetFontSize(21); text.GetTextProperty().SetColor(*((1,1,1) if head else (.1,.15,.2))); text.SetDisplayPosition(20,20); ren.AddActor2D(text)
    camera=ren.GetActiveCamera()
    if head: camera.SetPosition(80,-100,85); camera.SetFocalPoint(0,0,10)
    else: camera.SetPosition(950,-1300,1050); camera.SetFocalPoint(0,60,80)
    camera.SetViewUp(0,0,1); camera.ParallelProjectionOn(); ren.ResetCamera()
    if head: camera.SetFocalPoint(0,0,30); camera.SetPosition(110,-150,130); camera.SetParallelScale(70)
    ren.ResetCameraClippingRange()
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(1500,1000); win.Render()
    capture=vtk.vtkWindowToImageFilter(); capture.SetInput(win); capture.ReadFrontBufferOff(); capture.Update()
    writer=vtk.vtkPNGWriter(); writer.SetFileName(str(target)); writer.SetInputConnection(capture.GetOutputPort()); writer.Write(); win.Finalize()
