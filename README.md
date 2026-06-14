# vibecad

Code-first 3D modeling into `.glb` / `.stl` with [build123d](https://github.com/gumyr/build123d) and [vibecad](https://github.com/rawwerks/VibeCAD) Claude skill. Additional interactive [Open3D](https://github.com/isl-org/Open3D?tab=License-1-ov-file) 3D viewer in Google Colab.

> Models are authored as parametric Python scripts - edit a variable, re-run, get a new part. See [`CLAUDE.md`](CLAUDE.md) for the full authoring playbook.

> **Best fit:** this workflow shines on **engineering / hard-surface** models / parts built from primitives, booleans, and exact dimensions (enclosures, brackets, mechanical parts). It is **not** best suited to **organic** shapes (a strawberry, a face, a plant): build123d is parametric CSG, not sculpting nor smooth surfaces.

## Requirements

- Python 3.11+
- [vibecad](https://github.com/rawwerks/VibeCAD) - Claude skill driving this code-CAD workflow
- [build123d](https://github.com/gumyr/build123d) - parametric CAD modeling
- [VTK](https://pypi.org/project/vtk/) - offscreen PNG previews
- (Colab only) [Open3D](https://github.com/isl-org/Open3D) - interactive viewer

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install build123d vtk
```

Verify:

```bash
python -c "import build123d, vtk; print('ok')"
```

## Run

Each model lives in its own folder under `outputs/<model>/`, containing the script and all generated artifacts. To (re)generate a model, run its script:

```bash
python outputs/<model>/<model>.py
```

Render a preview PNG (offscreen, no display needed):

```bash
# args: src.glb  out.png  elevation_deg  azimuth_deg  zoom
python render_vtk.py outputs/keycap/keycap.glb outputs/keycap/keycap.png 25 -35 1.1
```

## View interactively (Google Colab)

`open3d/colab_3d_viewer.ipynb` views a `.glb`/`.stl` from Google Drive with Open3D.

1. Upload a model (e.g. `outputs/<model>/<model>.glb`) to your Google Drive.
2. Open the notebook in [Colab](https://colab.research.google.com/), set `MODEL_PATH`,
   and run top to bottom.

It uses `draw_plotly` (inline WebGL) because Colab is headless - `o3d.visualization.draw_geometries()` needs a native window and won't work there.

## Project layout

```
vibecad/
├── render_vtk.py              # GLB -> PNG offscreen renderer (VTK)
├── outputs/                   # one folder per model: script + .glb/.stl/.png
│   ├── {model}/.glb,.stl,.png,.py
├── open3d/
│   └── colab_3d_viewer.ipynb  # interactive viewer for Colab
├── image-references/          # source photos used while modeling
└── CLAUDE.md                  # authoring playbook / conventions
```

## Make a new model

1. Create `outputs/<model>/<model>.py` (copy an existing one as a starting point).
2. Build the geometry with build123d and `export_gltf` / `export_stl` into the same
   folder.
3. `python outputs/<model>/<model>.py`, then render a preview with `render_vtk.py`.

Conventions (units, orientation, the build123d API in use) are documented in [`CLAUDE.md`](CLAUDE.md).
