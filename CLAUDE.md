# vibecad - code-CAD modeling workflow

Create 3D models **in Python with build123d** (code-first parametric CAD), export to `.glb`/`.stl`, render a preview PNG with VTK, and view interactively in Google Colab with Open3D. This file is the playbook for producing a new model the way `keycap.py` and `keycap.py` were produced.

## Toolchain

| Tool | Role | Install / version here |
|---|---|---|
| **build123d** | the "plugin" - code-based parametric CAD modeling | `pip install build123d` (0.10.0) |
| **VTK** | offscreen PNG renders via `render_vtk.py` | `pip install vtk` (9.3.1) |
| **Open3D** | interactive viewer in Colab | not local; installed in the notebook |

`python -c "import build123d, vtk"` should succeed locally.

## Pipeline (start → outputs)

```
reference image  →  <model>.py (build123d)  →  export_gltf + export_stl
   (optional)              │                         │
image-references/    parametric code   outputs/<model>/<model>.glb  + .stl
                                                     │
                     render_vtk.py  →  outputs/<model>/<model>.png  (preview)
                                                     │
              open3d/colab_3d_viewer.ipynb  →  interactive view in Colab
```

> **Output rule:** all generated artifacts go to **`outputs/<model>/`** (one folder per object), never the repo root. The model script `<model>.py` stays in the repo root.

### 1. (Optional) Reference images
Drop source photos in `image-references/`. Model to match them. Note real-world orientation up front: **+X = front, +Z = up** (convention used by `keycap.py`).

A single perspective photo is **underdetermined** - it can't convey true proportions (perspective foreshortens), the hidden side, or **which plane a part lies in**. Best reference, in order: orthographic views (front+side+top) > dimensioned drawing > 2–3 photos from different angles > one image + a written spec > a lone 3/4 photo.

### 1b. Spec-first - extract, confirm, THEN model (required)
Before writing any geometry, turn the reference into a short structured spec and **echo it back to the user to confirm**. Catching a misread in 5 lines is far cheaper than catching it three renders deep (see the sword guard: a wrong part-plane was invisible from the only photo angle). 

Template:

```
Object:      <what it is>
Scale:       <key dims or ratios, e.g. "blade ~= 3x grip">
Orientation: <which way is front/up; axis mapping>
Parts:       <front->back list: shape, color, size>
Key planes:  <which plane each tricky part lies in>   <-- the thing a photo can't say
```

The highest-value line is whatever resolves a **plane/depth** question - those are the errors a photo hides and a render only reveals late.

### 2. Write `<model>.py` with build123d
Code-first solid modeling. Core API seen in this repo:

- **Primitives**: `Box`, `Cylinder`, `Sphere`, `Rectangle`, `RectangleRounded`,
  `RegularPolygon`
- **Operations**: `extrude(profile, amount, both=True)`, `loft([sketch_a, sketch_b, ...])`
- **Transforms** (left-multiply, compose right-to-left): `Pos(x, y, z) * Rot(rx, ry, rz) * shape`
- **Booleans**: union `+` / `+=`, cut `-` / `-=`, intersect `&`
- **Single solid** (e.g. `keycap.py`): build one `body`, mutate with booleans.
- **Multi-part colored assembly** (e.g. `keycap.py`): collect parts, set
  `shape.color = Color(r, g, b, alpha)` and `shape.label`, combine with
  `Compound(children=parts)`. Per-part color is preserved in the `.glb` (not the `.stl`).

Tapered/organic shapes → `loft` between stacked sketches at different `Pos(...z)`.
Hollowing/dishing → subtract a `Sphere` or an inset `loft`.

### 3. Export (outputs)
Always emit both, binary glTF + STL, into **`outputs/<model>/`**. Create the folder first:

```python
import os
from build123d import export_gltf, export_stl

OUT = "outputs/<model>"
os.makedirs(OUT, exist_ok=True)
export_gltf(model, f"{OUT}/<model>.glb", binary=True)   # colored, for viewing/render
export_stl(model, f"{OUT}/<model>.stl")                 # geometry only, for printing/CAD
```

End the script by printing the bounding box (and volume for single solids) as a sanity
check - see the tail of `keycap.py`.

Run it:
```bash
python <model>.py
```

### 4. Preview render → PNG
`render_vtk.py` loads a `.glb` offscreen (no display needed) and writes a PNG.

```bash
# args: src.glb  out.png  elevation_deg  azimuth_deg  zoom
python render_vtk.py outputs/keycap/keycap.glb outputs/keycap/keycap.png 25 -35 1.1
```

Azimuth is measured from +X; elevation is degrees above the ground plane. It auto-frames the model, uses a `vtkLightKit`, and forces actors non-metallic (glTF defaults `metallicFactor=1.0`, which renders near-black with no environment map and hides every base color - do not remove that fix).

**Always render the angle the reference uses, plus at least one more.** 
A single side view hides depth/placement errors. To judge a part that lies in a plane, render straight down that plane's normal (e.g. look down `Y` for a part in the `XZ` plane). Compare each render against the reference and iterate - this loop is where accuracy comes from, not a
one-shot.

### 5. Interactive viewing in Colab
`open3d/colab_3d_viewer.ipynb` views models from Google Drive with Open3D. Upload the `.glb`/`.stl` to Drive, set `MODEL_PATH`, run top-to-bottom. It uses `draw_plotly` (inline WebGL) because Colab is headless - `draw_geometries()` needs a native window and will not work there. GLB textures are not shown by plotly (vertex colors only); use the notebook's WebRTC cell for full materials/lighting.

## Conventions

- **Units**: millimeters for small parts (`keycap.py`), ~centimeters for vehicle-scale (`keycap.py`). Keep one model internally consistent; `render_vtk.py` and the viewer auto-frame, so absolute scale only matters for printing.
- **Orientation**: +X front, +Z up.
- **Naming / layout**: script `<model>.py` lives in the repo root; its artifacts `<model>.glb`, `<model>.stl`, `<model>.png` all share the stem and live in `outputs/<model>/`. Reference photos go in `image-references/`.
- **Low-poly look**: use `RegularPolygon(r, n)` + `extrude` with a small `n` (e.g. tires use `n=12`).
- **Z-up / render orientation**: `export_gltf` bakes a -90deg X rotation into the glb (CAD Z-up -> glTF Y-up). `render_vtk.py` undoes this (via a `vtkAssembly.RotateX(90)`) so **CAD +Z is up in renders and azimuth is measured from +X** - reason about camera angles directly in CAD coords. (This bake was the hidden cause of earlier "part is rotated 90deg" confusion. Don't remove the assembly rotation.)
- **Section-plane gotcha**: a sketch placed with `Plane(origin, z_dir=...)` does *not* map local x/y to the world axes you expect. A blade section with `z_dir=(1,0,0)` maps local-x→world **Z** and local-y→world **−Y**, so its broad face lands in the **XZ** plane (face normal **Y**). When two parts must be coplanar, verify with `print(Plane(origin, z_dir=...).x_dir, ...)` instead of assuming - building one part in `XY` and another in `XZ` is what made the sword guard stand perpendicular to the blade.

## Quick start for a new model `foo`

```bash
# 1. write foo.py (model + export to outputs/foo/, see keycap.py / keycap.py)
python foo.py   # -> outputs/foo/foo.glb, outputs/foo/foo.stl
python render_vtk.py outputs/foo/foo.glb outputs/foo/foo.png 25 -35 1.1   # preview
# 2. upload outputs/foo/foo.glb to Google Drive, open open3d/colab_3d_viewer.ipynb to view
```
