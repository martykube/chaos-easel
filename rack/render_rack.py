"""Renders of the Chaos Rack assembly from out/asm_*.stl (run rack.py first)."""
import glob, os, re
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

COLOR = {"cage": (0.95, 0.45, 0.10), "head": (0.20, 0.20, 0.22), "board": (0.05, 0.35, 0.18),
         "pico": (0.10, 0.50, 0.15), "usb": (0.75, 0.75, 0.78), "hub": (0.12, 0.12, 0.14),
         "pi": (0.10, 0.45, 0.20), "psu": (0.70, 0.72, 0.75), "lid": (0.28, 0.28, 0.30), "fan": (0.55, 0.35, 0.25)}
LIGHT = np.array([-0.4, -0.7, 0.8]); LIGHT /= np.linalg.norm(LIGHT)


def view(fname, elev, azim, skip=(), zoom=0.62, only=None, center=None, prefix="asm_"):
    tris, cols = [], []
    for f in sorted(glob.glob(f"out/{prefix}*.stl")):
        kind = re.sub(r"\d+$", "", os.path.basename(f)[len(prefix):-4])
        if kind in skip or (only and os.path.basename(f)[len(prefix):-4] not in only):
            continue
        m = trimesh.load(f)
        tris.append(m.vertices[m.faces])
        shade = 0.35 + 0.65 * np.clip(m.face_normals @ LIGHT, 0, 1)
        cols.append(np.clip(np.outer(shade, COLOR[kind]), 0, 1))
    tri, col = np.concatenate(tris), np.concatenate(cols)
    fig = plt.figure(figsize=(12, 7), dpi=150); ax = fig.add_subplot(projection="3d")
    ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors="none", linewidths=0))
    pts = tri.reshape(-1, 3); lo, hi = pts.min(0), pts.max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2 * zoom
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(fname, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    view("out/rack-front.png", 22, -65)
    view("out/rack-back.png", 28, 120)
    view("out/rack-closeup.png", 26, -55, zoom=0.55, only={"head", "pi", "psu", "cage0", "board0", "pico0", "usb0", "hub0"})
    view("out/head-exploded.png", 30, -60, zoom=0.62, prefix="exp_")
    view("out/head-closed.png", 30, 125, zoom=0.62, prefix="exp_", only={"head", "pi", "psu", "fan"})
    print("renders in out/")
