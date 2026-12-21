"""Independent STL watertightness check (numpy only): every undirected edge must be shared by exactly two triangles.
Usage: python3 check_stl.py file.stl [...]"""
import sys, struct, numpy as np
def load(path):
    b = open(path, "rb").read()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, l.split()[1:4])) for l in b.decode().splitlines() if l.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", b[80:84])[0]
    d = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return d["v"].astype(float)
def check(path):
    t = load(path)
    key = np.round(t.reshape(-1, 3), 4)
    _, idx = np.unique(key, axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e.sort(axis=1)
    _, c = np.unique(e, axis=0, return_counts=True)
    bad = int((c != 2).sum())
    # signed volume (cm3)
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6 / 1000
    return len(t), bad, vol
if __name__ == "__main__":
    for p in sys.argv[1:]:
        n, bad, vol = check(p)
        print("%-22s triangles=%6d non-2-manifold edges=%d volume=%.2f cm3 -> %s" % (p.split("/")[-1], n, bad, vol, "WATERTIGHT" if bad == 0 and vol > 0 else "CHECK"))
