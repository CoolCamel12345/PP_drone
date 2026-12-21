"""Simple matplotlib render of the assembled stand (run after export_assembly_mesh.py). Usage: python3 render_assembly.py meshdir out.png"""
import sys, glob, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_stl import load
cols = {"base_mast": "#9aa5b1", "motor_plate": "#e07a5f", "guard_frame": "#3d85c6", "grille_front": "#6fa8dc",
        "grille_rear": "#6fa8dc", "tray": "#b6d7a8", "PHANTOM_loadcell": "#ffd966", "PHANTOM_motor": "#444444", "PHANTOM_prop": "#cc0000"}
fig = plt.figure(figsize=(13, 6.5))
for k, (el, az) in enumerate([(22, -60), (0, -90)]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.stl"))):
        n = os.path.basename(f)[:-4]
        t = load(f)
        pc = Poly3DCollection(t, facecolor=cols.get(n, "gray"), edgecolor="none", alpha=0.25 if n == "PHANTOM_prop" else 1.0)
        ax.add_collection3d(pc)
    ax.set_xlim(-100, 110); ax.set_ylim(-105, 105); ax.set_zlim(0, 210)
    ax.set_box_aspect((210, 210, 210)); ax.view_init(el, az)
    ax.set_xlabel("x (thrust) mm"); ax.set_ylabel("y mm"); ax.set_zlabel("z mm")
    ax.set_title("isometric" if k == 0 else "side view (looking along y)")
fig.suptitle("PP Drone thrust stand, concept assembly (red disc = propeller swept volume, yellow = load cell, dark = motor)  PRELIMINARY")
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110)
