"""FreeCAD helper: write assembly-frame STL meshes (parts + phantom hardware) to $TS_MESH_DIR for render_assembly.py."""
import os, sys, FreeCAD as App, MeshPart
d = os.environ["TS_MESH_DIR"]; os.makedirs(d, exist_ok=True)
doc = App.openDocument(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stand_assembly.FCStd"))
for o in doc.Objects:
    if hasattr(o, "Shape") and o.Shape.Solids:
        MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=0.2, AngularDeflection=0.4).write(os.path.join(d, o.Name + ".stl"))
