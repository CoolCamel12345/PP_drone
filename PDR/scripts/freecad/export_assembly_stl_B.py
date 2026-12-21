import FreeCAD, Part, Mesh, MeshPart, json, os
doc = FreeCAD.openDocument("/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/freecad/concept_B_modular_industrial/PPDrone_Concept_B_Master.FCStd")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "blender", "freecad_B_stl"); os.makedirs(OUT, exist_ok=True)
names = []
for o in doc.Objects:
    if o.Name.startswith("L_"):
        m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=0.05, AngularDeflection=0.3)
        m.write(os.path.join(OUT, o.Name + ".stl")); names.append(o.Name)
json.dump(names, open(os.path.join(OUT, "names.json"), "w"))
print("OK", len(names))
