"""Minimal gmsh -> CalculiX tooling (units: mm, N, MPa, tonne/mm3). Screening use only."""
import subprocess, os, re, math, numpy as np, collections
FC = '/Applications/FreeCAD.app/Contents/Resources/bin'
GMSH, CCX = FC + '/gmsh', FC + '/ccx'

def mesh_step(step, out_inp, h, hmin=None, extra=''):
    geo = out_inp.replace('.inp', '.geo')
    open(geo, 'w').write('Merge "%s";\nMesh.MeshSizeMax=%g;\nMesh.MeshSizeMin=%g;\nMesh.MeshSizeFromCurvature=0;\nMesh.ElementOrder=2;\nMesh.Algorithm3D=1;\nMesh.Optimize=1;\nMesh.OptimizeNetgen=0;\nMesh.HighOrderOptimize=2;\n%s\n' % (step, h, hmin or h/4, extra))
    r = subprocess.run([GMSH, geo, '-3', '-order', '2', '-format', 'inp', '-o', out_inp], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-800:], r.stderr[-800:])
    return out_inp

def read_inp(path):
    nodes = {}; tets = []; mode = None; buf = []
    for ln in open(path):
        if ln.startswith('*'):
            mode = None
            u = ln.upper()
            if u.startswith('*NODE'): mode = 'n'
            elif u.startswith('*ELEMENT') and 'C3D10' in u: mode = 'e'
            continue
        if mode == 'n':
            p = ln.split(','); nodes[int(p[0])] = [float(x) for x in p[1:4]]
        elif mode == 'e':
            buf.extend(int(x) for x in ln.replace(',', ' ').split())
            if len(buf) >= 11: tets.append(buf[1:11]); buf = []
    ids = sorted(nodes); idx = {n: i for i, n in enumerate(ids)}
    X = np.array([nodes[n] for n in ids])
    T = np.array([[idx[a] for a in t] for t in tets])
    # drop unused nodes
    used = np.unique(T); remap = -np.ones(len(X), int); remap[used] = np.arange(len(used))
    return X[used], remap[T]

def fix_order(X, T):
    """Detect gmsh vs Abaqus tet10 mid-node ordering by edge-midpoint test; return Abaqus-ordered T."""
    t = T[:200]; c = X[t]
    gm = [(0,1),(1,2),(2,0),(3,0),(3,2),(3,1)]
    ab = [(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]
    def err(edges):
        e = 0
        for k, (a, b) in enumerate(edges):
            e += np.abs(c[:, 4+k] - 0.5*(c[:, a] + c[:, b])).sum()
        return e
    eg, ea = err(gm), err(ab)
    if ea <= eg: return T, 'already-abaqus'
    T2 = T.copy(); T2[:, 8], T2[:, 9] = T[:, 9], T[:, 8]
    # verify
    c2 = X[T2[:200]]; e2 = sum(np.abs(c2[:, 4+k] - 0.5*(c2[:, a] + c2[:, b])).sum() for k, (a, b) in enumerate(ab))
    assert e2 < eg, 'ordering fix failed'
    return T2, 'gmsh->abaqus swap 9/10'

def volumes(X, T):
    c = X[T[:, :4]]
    return np.einsum('ij,ij->i', c[:,1]-c[:,0], np.cross(c[:,2]-c[:,0], c[:,3]-c[:,0]))/6.0

FACES = [(0,1,2,4,5,6),(0,1,3,4,8,7),(1,2,3,5,9,8),(0,2,3,6,9,7)]   # abaqus C3D10 faces as (c,c,c,m,m,m) per element face
FACES = [((0,1,2),(4,5,6)), ((0,1,3),(4,8,7)), ((1,2,3),(5,9,8)), ((0,2,3),(6,9,7))]

def boundary_faces(T):
    cnt = collections.defaultdict(list)
    for e, t in enumerate(T):
        for (c, m) in FACES:
            cnt[tuple(sorted(t[list(c)]))].append((e, [t[i] for i in c], [t[i] for i in m]))
    return [v[0] for v in cnt.values() if len(v) == 1]

def tri_area(p):
    return 0.5*np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0]))

def select_faces(bf, X, pred):
    return [f for f in bf if all(pred(X[n]) for n in f[1] + f[2])]

def face_force(faces, X, total):
    """Distribute a total force vector uniformly over faces (consistent lumping for 6-node tri: corners 0, mids 1/3)."""
    A = {}; tot = 0.0
    for e, c, m in faces:
        a = tri_area(X[c]); tot += a
        for n in m: A[n] = A.get(n, 0.0) + a/3.0
    return {n: np.array(total, float)*a/tot for n, a in A.items()}, tot

def nodes_of(faces):
    s = set()
    for e, c, m in faces: s.update(c); s.update(m)
    return sorted(s)

def write_deck(path, X, T, E, nu, rho=1.24e-9, fixed=(), cloads=None, rigid=None, extra_step='', analysis='static', nmodes=6, point_mass=None):
    """fixed: list of (node, dofs tuple). cloads: {node: (fx,fy,fz)}. rigid: list of dict(nodes, ref(xyz), force, moment)."""
    L = ['*NODE']
    for i, x in enumerate(X): L.append('%d,%.6f,%.6f,%.6f' % (i+1, *x))
    nn = len(X)
    L.append('*ELEMENT, TYPE=C3D10, ELSET=EALL')
    for i, t in enumerate(T): L.append('%d,' % (i+1) + ','.join(str(v+1) for v in t[:10]))
    L += ['*MATERIAL, NAME=PLA', '*ELASTIC', '%g,%g' % (E, nu), '*DENSITY', '%g' % rho, '*SOLID SECTION, ELSET=EALL, MATERIAL=PLA']
    refs = []
    if rigid:
        for k, r in enumerate(rigid):
            rn = nn + 1 + 2*k; rr = rn + 1
            L.append('*NODE'); L.append('%d,%.6f,%.6f,%.6f' % (rn, *r['ref'])); L.append('%d,%.6f,%.6f,%.6f' % (rr, *r['ref']))
            L.append('*NSET, NSET=RB%d' % k); L += [','.join(str(n+1) for n in r['nodes'][i:i+8]) for i in range(0, len(r['nodes']), 8)]
            L.append('*RIGID BODY, NSET=RB%d, REF NODE=%d, ROT NODE=%d' % (k, rn, rr))
            refs.append((rn, rr, r))
    if point_mass is not None and refs:
        L += ['*ELEMENT, TYPE=MASS, ELSET=EM', '%d,%d' % (10**7, refs[0][0]), '*MASS, ELSET=EM', '%g' % point_mass]
    L.append('*STEP')
    if analysis == 'static': L.append('*STATIC')
    else: L += ['*FREQUENCY', '%d' % nmodes]
    L.append('*BOUNDARY')
    for n, d in fixed:
        for dd in d: L.append('%d,%d,%d' % (n+1, dd, dd))
    for rn, rr, r in refs:
        for d in r.get('fix_ref', ()): L.append('%d,%d,%d' % (rn, d, d))
    if cloads:
        L.append('*CLOAD')
        for n, f in cloads.items():
            for d in range(3):
                if f[d] != 0: L.append('%d,%d,%.8g' % (n+1, d+1, f[d]))
    for rn, rr, r in refs:
        L.append('*CLOAD')
        for d in range(3):
            if r.get('force', (0,0,0))[d]: L.append('%d,%d,%.8g' % (rn, d+1, r['force'][d]))
            if r.get('moment', (0,0,0))[d]: L.append('%d,%d,%.8g' % (rr, d+1, r['moment'][d]))
    L.append('*NODE FILE'); L.append('U'); L.append('RF')
    L.append('*EL FILE'); L.append('S')
    L.append('*END STEP')
    open(path, 'w').write('\n'.join(L) + '\n')

def run_ccx(job):
    for ext in ('.frd','.dat','.sta','.cvg','.12d'):
        if os.path.exists(job+ext): os.remove(job+ext)
    r = subprocess.run([CCX, '-i', os.path.basename(job)], cwd=os.path.dirname(job), capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='8', CCX_NPROC_EQUATION_SOLVER='8'))
    if not os.path.exists(job + '.frd'):
        print(r.stdout[-1500:], r.stderr[-500:]); raise RuntimeError('ccx failed')
    return r.stdout

def read_frd(path, nn):
    U = None; S = None; cur = None
    lines = open(path).read().split('\n'); i = 0
    res = {}
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('    100CL'): cur = []; 
        m = re.match(r'^ -4\s+(\w+)\s+(\d+)\s+(\d+)', ln)
        if m:
            name = m.group(1); ncomp = int(m.group(2)); i += 1
            nc = 0
            while lines[i].startswith(' -5'):
                if 'ALL' not in lines[i].split()[1:2]: nc += 1
                i += 1
            ncomp = nc
            data = {}
            while lines[i].startswith(' -1'):
                l = lines[i]; nid = int(l[3:13]); vals = [float(l[13+12*k:25+12*k]) for k in range(ncomp)]
                data[nid] = vals; i += 1
            res.setdefault(name, []).append(data); continue
        i += 1
    return res

def stress_arrays(res, nn):
    S = np.zeros((nn, 6)); d = res['STRESS'][-1]
    for n, v in d.items():
        if n <= nn: S[n-1] = v[:6]
    return S

def vm(S):
    sx, sy, sz, sxy, syz, szx = S.T
    return np.sqrt(0.5*((sx-sy)**2 + (sy-sz)**2 + (sz-sx)**2) + 3*(sxy**2 + syz**2 + szx**2))

def principal(S):
    M = np.zeros((len(S), 3, 3))
    M[:,0,0]=S[:,0]; M[:,1,1]=S[:,1]; M[:,2,2]=S[:,2]
    M[:,0,1]=M[:,1,0]=S[:,3]; M[:,1,2]=M[:,2,1]=S[:,4]; M[:,0,2]=M[:,2,0]=S[:,5]
    w = np.linalg.eigvalsh(M); return w   # ascending


def get_U(res, nn):
    d = res['DISP'][-1]; return np.array([d[i+1][:3] for i in range(nn)])

def get_RF(res, nn):
    d = res['FORC'][-1]; R = np.zeros((nn, 3))
    for n, v in d.items():
        if n <= nn: R[n-1] = v[:3]
    return R

def read_freqs(job):
    txt = open(job + '.dat').read(); out = []
    i = txt.find('E I G E N V A L U E')
    for ln in txt[i:].split('\n'):
        p = ln.split()
        if len(p) == 5 and p[0].isdigit():
            try: out.append(float(p[3]))
            except: pass
    return out
