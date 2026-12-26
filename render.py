"""Shaded renders of the easel and a stand-in board, from the STLs in out/. Run after easel.py."""
import sys
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

PARTS = [("easel", (0.95, 0.45, 0.10)),   # orange PLA
         ("board", (0.05, 0.35, 0.18)),   # solder-mask green
         ("pico", (0.10, 0.45, 0.15)),
         ("usb", (0.75, 0.75, 0.78))]
LIGHT = np.array([-0.4, -0.7, 0.8]); LIGHT /= np.linalg.norm(LIGHT)


def view(fname, elev, azim, parts=PARTS, size=(9, 7)):
    """All parts in one collection, so matplotlib depth-sorts face by face, not part by part."""
    tris, cols = [], []
    for name, rgb in parts:
        m = trimesh.load(f"out/{name}.stl")
        tris.append(m.vertices[m.faces])
        shade = 0.35 + 0.65 * np.clip(m.face_normals @ LIGHT, 0, 1)
        cols.append(np.clip(np.outer(shade, rgb), 0, 1))
    tri, col = np.concatenate(tris), np.concatenate(cols)
    fig = plt.figure(figsize=size, dpi=150); ax = fig.add_subplot(projection="3d")
    ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors="none", linewidths=0))
    pts = tri.reshape(-1, 3); lo, hi = pts.min(0), pts.max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2 * 0.8
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    fig.tight_layout(); fig.savefig(fname, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    view("out/render-front.png", 18, -60)
    view("out/render-back.png", 22, 125)
    view("out/render-empty.png", 25, -40, parts=PARTS[:1])
    print("renders in out/")
