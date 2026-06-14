#!/usr/bin/env python3
"""Cherry MX compatible 1u keycap (OEM-ish profile)."""
from build123d import (
    RectangleRounded, Rectangle, Sphere, Cylinder, Box, Pos, loft,
    export_gltf, export_stl,
)

# --- params (mm) ---
base_w   = 18.0   # bottom footprint
top_w    = 14.0   # top surface
height   = 9.0    # base -> top
wall     = 1.5    # side wall thickness
ceil_t   = 2.0    # roof thickness under dish
dish_r   = 28.0   # spherical dish radius
dish_d   = 1.2    # dish depth at center
corner   = 1.5    # vertical corner radius

# --- tapered body via loft ---
body = loft([
    RectangleRounded(base_w, base_w, corner),
    Pos(0, 0, height) * RectangleRounded(top_w, top_w, corner),
])

# --- dish the top (subtract big sphere) ---
body -= Pos(0, 0, height + dish_r - dish_d) * Sphere(dish_r)

# --- hollow the underside ---
inner = loft([
    Pos(0, 0, -0.1)            * Rectangle(base_w - 2 * wall, base_w - 2 * wall),
    Pos(0, 0, height - ceil_t) * Rectangle(top_w - 2 * wall,  top_w - 2 * wall),
])
body -= inner

# --- Cherry MX + stem (post hangs from roof into cavity) ---
post_h   = 4.0
post_z   = (height - ceil_t) - post_h / 2          # center of post
post     = Pos(0, 0, post_z) * Cylinder(radius=2.75, height=post_h)
cross    = (Box(4.1, 1.27, post_h + 2) + Box(1.27, 4.1, post_h + 2))
stem     = post - Pos(0, 0, post_z) * cross
body    += stem

# --- export ---
export_gltf(body, "./keycap.glb", binary=True)
export_stl(body, "./keycap.stl")

bb = body.bounding_box()
print(f"Size: {bb.max.X-bb.min.X:.1f} x {bb.max.Y-bb.min.Y:.1f} x {bb.max.Z-bb.min.Z:.1f} mm")
print(f"Volume: {body.volume:.0f} mm^3")
print("Wrote keycap.glb, keycap.stl")
