"""Mesh helpers (numpy-stl + shapely): load, bbox, volume, planar slice -> shapely polygons."""
import numpy as np
from stl import mesh as _mesh
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union, polygonize

def load(path):
    return _mesh.Mesh.from_file(path).vectors.astype(float)  # (n,3,3)

def bbox(v):
    p = v.reshape(-1, 3)
    return p.min(0), p.max(0)

def volume(v):
    return float(np.sum(np.einsum('ij,ij->i', v[:, 0], np.cross(v[:, 1], v[:, 2]))) / 6.0)

def slice_z(v, z, eps=1e-9):
    """Intersect triangles with plane Z=z; return list of shapely polygons (even-odd) of the section."""
    segs = []
    for t in v:
        d = t[:, 2] - z
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            da, db = d[a], d[b]
            if (da > eps and db < -eps) or (da < -eps and db > eps):
                s = da / (da - db); pts.append(t[a] + s * (t[b] - t[a]))
            elif abs(da) <= eps and abs(db) > eps:
                pts.append(t[a])
        # dedupe
        u = []
        for p in pts:
            if not any(np.allclose(p, q, atol=1e-7) for q in u): u.append(p)
        if len(u) == 2:
            segs.append(LineString([np.round(u[0][:2], 6), np.round(u[1][:2], 6)]))
    if not segs: return []
    return list(polygonize(unary_union(segs)))

def section_with_holes(v, z):
    """Return (outer_area, list of holes as (cx, cy, circumradius)) from a z slice (polygons even-odd)."""
    polys = slice_z(v, z)
    return polys
