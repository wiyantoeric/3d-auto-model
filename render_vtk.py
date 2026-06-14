import sys, math, vtk

src = sys.argv[1] if len(sys.argv) > 1 else "model.glb"
out = sys.argv[2] if len(sys.argv) > 2 else "model.png"
el  = math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 25)   # elevation deg
az  = math.radians(float(sys.argv[4]) if len(sys.argv) > 4 else -35)  # azimuth deg (from +X)
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.1

ren = vtk.vtkRenderer()
ren.SetBackground(0.96, 0.96, 0.97)
renwin = vtk.vtkRenderWindow()
renwin.SetOffScreenRendering(1)
renwin.SetSize(1100, 760)
renwin.AddRenderer(ren)

imp = vtk.vtkGLTFImporter()
imp.SetFileName(src)
imp.SetRenderWindow(renwin)
imp.Update()

# glTF defaults metallicFactor=1.0; with no environment map metallic surfaces
# render near-black and hide their base color. Force non-metallic so the
# per-part colors show under the LightKit below.
actors = ren.GetActors()
actors.InitTraversal()
acts = [actors.GetNextActor() for _ in range(actors.GetNumberOfItems())]
# build123d's export_gltf bakes a -90deg X rotation (CAD Z-up -> glTF Y-up).
# Undo it for the whole scene at once via an assembly (a world-space rotation that
# composes correctly with each part's baked translation), so CAD coords match the
# render: CAD +Z is up, azimuth measured from +X.
assembly = vtk.vtkAssembly()
for a in acts:
    p = a.GetProperty()
    p.SetInterpolationToPBR()
    p.SetMetallic(0.0)
    p.SetRoughness(0.6)
    ren.RemoveActor(a)
    assembly.AddPart(a)
assembly.RotateX(90)
ren.AddActor(assembly)

ren.ResetCamera()
b = ren.ComputeVisiblePropBounds()
cx, cy, cz = (b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2
diag = math.sqrt((b[1]-b[0])**2 + (b[3]-b[2])**2 + (b[5]-b[4])**2)
dist = diag * 0.95

cam = ren.GetActiveCamera()
cam.SetViewUp((1, 0, 0) if math.degrees(el) > 70 else (0, 0, 1))   # avoid degenerate up near top
cam.SetFocalPoint(cx, cy, cz)
cam.SetPosition(cx + dist*math.cos(el)*math.cos(az),
                cy + dist*math.cos(el)*math.sin(az),
                cz + dist*math.sin(el))
ren.ResetCamera()                 # fit whole model, keep view direction
ren.ResetCameraClippingRange()
cam.Zoom(zoom)

lk = vtk.vtkLightKit()
lk.SetKeyLightIntensity(1.6)
lk.AddLightsToRenderer(ren)

renwin.Render()
w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(renwin); w2i.Update()
wr = vtk.vtkPNGWriter(); wr.SetFileName(out); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()
print("wrote", out)
