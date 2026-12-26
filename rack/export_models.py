"""Colored 3D models for viewing: out/rack.glb (whole rack) and out/head.glb (head unit, lid lifted), for f3d,
Blender or any glTF viewer; plus out/rack-assembly.stl, one uncolored file GitHub's STL viewer can show.
Run after rack.py."""
import glob, os, re
import numpy as np, trimesh
from render_rack import COLOR


def scene(prefix):
    sc = trimesh.Scene()
    for f in sorted(glob.glob(f"out/{prefix}*.stl")):
        name = os.path.basename(f)[len(prefix):-4]
        m = trimesh.load(f)
        rgb = COLOR[re.sub(r"\d+$", "", name)]
        m.visual.face_colors = np.array([*[int(255 * c) for c in rgb], 255], dtype=np.uint8)
        sc.add_geometry(m, node_name=name)
    return sc


if __name__ == "__main__":
    rack = scene("asm_"); rack.export("out/rack.glb")
    scene("exp_").export("out/head.glb")
    trimesh.util.concatenate(list(rack.dump())).export("out/rack-assembly.stl")
    for f in ("out/rack.glb", "out/head.glb", "out/rack-assembly.stl"):
        print(f, f"{os.path.getsize(f) / 1e6:.1f} MB")
