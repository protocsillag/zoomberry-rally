"""Modelling kit for Zoomberry Rally. Blender axes: Z up, the front of everything faces -Y, units are metres.

Every asset becomes one GLB with a small node tree. There are no textures: colour, roughness, metalness, glow and
baked ambient occlusion are stored per vertex, so the whole game can draw with one shared material.
"""
import bpy, bmesh, math, json, struct, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
pi = math.pi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "public", "models")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ materials
class Mat:
    def __init__(s, col, rough=.5, metal=0., emit=0., glass=False):
        s.hex = col; s.rough = rough; s.metal = metal; s.emit = emit; s.glass = glass
        h = col.lstrip('#'); srgb = np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
        s.lin = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
    @property
    def key(s): return (s.hex, s.rough, s.metal, s.emit, s.glass)
def paint(c): return Mat(c, .28)            # glossy car paint / toy plastic
def soft(c): return Mat(c, .8)              # cloth, fur, rubbery skin
def satin(c): return Mat(c, .5)
def metal(c='#d5dae2', r=.22): return Mat(c, r, 1.)
def glow(c, e=1.): return Mat(c, .4, 0, e)  # e: 0..1, 1 is brightest
def glass(c): return Mat(c, .08, 0, 0, True)
RUBBER = Mat('#23242b', .85); DARK = Mat('#2a2d38', .6); CHROME = metal(); WHITE = paint('#fff8ec'); BLACK = Mat('#17151d', .25)

# ------------------------------------------------------------------ geometry: triangle soup with corner normals
class Geo:
    def __init__(s, P=None, N=None, M=None):
        s.P = np.zeros((0, 3, 3)) if P is None else P; s.N = np.zeros((0, 3, 3)) if N is None else N
        s.M = [] if M is None else list(M)
    def __add__(s, o): return Geo(np.concatenate([s.P, o.P]), np.concatenate([s.N, o.N]), s.M + o.M)
    def __radd__(s, o): return s if o == 0 else o + s
    def tris(s): return len(s.P)
    def xf(s, m):
        A = np.array(m.to_3x3()); t = np.array(m.translation); IT = np.linalg.inv(A).T
        P = s.P @ A.T + t; N = s.N @ IT.T; N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
        if np.linalg.det(A) < 0: P = P[:, ::-1]; N = N[:, ::-1]
        return Geo(P.copy(), N.copy(), s.M)
    def at(s, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.):
        """Scale, then rotate (Euler XYZ, degrees), then move."""
        sc = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        return s.xf(Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1)))
    def mirror(s, ax=0):
        d = [1, 1, 1, 1]; d[ax] = -1; return s.xf(Matrix.Diagonal(d))
    def both(s, ax=0): return s + s.mirror(ax)
    def bounds(s): return s.P.reshape(-1, 3).min(0), s.P.reshape(-1, 3).max(0)
    def bend(s, fn):
        """Move every vertex through fn(array Nx3)->Nx3 and recompute smooth normals by welding."""
        q = fn(s.P.reshape(-1, 3)).reshape(-1, 3, 3); return from_soup(q, s.M, 50)

def _from_object(o, mats, sharp=40, smooth=True):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
    me.calc_loop_triangles(); T = me.loop_triangles; n = len(T)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    vi = np.empty(n * 3, int); T.foreach_get("vertices", vi); li = np.empty(n * 3, int); T.foreach_get("loops", li)
    cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)
    mi = np.empty(n, int); T.foreach_get("material_index", mi)
    g = Geo(co[vi].reshape(-1, 3, 3), cn[li].reshape(-1, 3, 3), [mats[min(i, len(mats) - 1)] for i in mi])
    ev.to_mesh_clear(); d = o.data; bpy.data.objects.remove(o)
    (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.curves).remove(d); return g
def from_poly(v, f, mat, idx=None, sharp=40, bevel=0, seg=2, smooth=True, solidify=0, subdiv=0):
    """Mesh from vertices and faces. mat: a Mat or list, with idx giving the slot per face."""
    mats = mat if isinstance(mat, (list, tuple)) else [mat]
    me = bpy.data.meshes.new("t"); me.from_pydata([tuple(map(float, p)) for p in v], [], f); me.update()
    for _ in mats: me.materials.append(None)
    if idx is not None: me.polygons.foreach_set("material_index", idx)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o)
    if solidify: m = o.modifiers.new("s", 'SOLIDIFY'); m.thickness = solidify; m.offset = 0
    if subdiv: m = o.modifiers.new("d", 'SUBSURF'); m.levels = m.render_levels = subdiv
    if bevel:
        m = o.modifiers.new("b", 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(35); m.use_clamp_overlap = True
        if smooth: sharp = max(sharp, 60); m.harden_normals = True
    return _from_object(o, mats, sharp, smooth)
def from_soup(P, M, sharp=40):
    mats = []; idx = []
    for m in M:
        if m not in mats: mats.append(m)
        idx.append(mats.index(m))
    v = P.reshape(-1, 3); return from_poly(v, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(P))], mats, idx, sharp)

# ------------------------------------------------------------------ primitives
def box(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.03, seg=2, taper=(1, 1)):
    """Rounded box centred on loc. taper scales the top face in x and y."""
    x, y, z = [k / 2 for k in size]
    v = [(i * (taper[0] if k > 0 else 1), j * (taper[1] if k > 0 else 1), k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return from_poly(v, f, mat, bevel=bevel, seg=seg).at(loc, rot)
def lathe(prof, mat, seg=32, axis='Z', loc=(0, 0, 0), rot=(0, 0, 0), bands=None, sharp=40, arc=360, caps=True):
    """Spin profile rows (position along axis, radius). bands: material slot per profile step."""
    v = []; f = []; idx = []; full = arc >= 360; n = seg if full else seg + 1
    for p, r in prof:
        for i in range(n):
            a = math.radians(arc) * i / seg; c, s = r * math.cos(a), r * math.sin(a)
            v.append((c, s, p) if axis == 'Z' else (p, c, s) if axis == 'X' else (s, p, c))
    for k in range(len(prof) - 1):
        for i in range(seg):
            j = (i + 1) % n
            if prof[k][1] < 1e-6 and prof[k + 1][1] < 1e-6: continue
            q = (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)
            f.append(q); idx.append(bands[k] if bands else 0)
    if full and caps:
        for k in (0, len(prof) - 1):
            if prof[k][1] > 1e-4: f.append(tuple(k * n + i for i in range(n))); idx.append((bands[0] if k == 0 else bands[-1]) if bands else 0)
    # degenerate rings are merged by remove_doubles, which also drops zero-area quads to triangles
    return from_poly(v, f, mat, idx, sharp).at(loc, rot)
def ball(r, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=20):
    r = (r,) * 3 if isinstance(r, (int, float)) else r; k = max(6, seg // 2)
    return lathe([(-math.cos(pi * i / k), math.sin(pi * i / k) if 0 < i < k else 0) for i in range(k + 1)], mat, seg, sharp=180).at(loc, rot, r)
def cyl(a, b, r, mat, r2=None, seg=20, bevel=.01):
    a, b = Vector(a), Vector(b); L = (b - a).length; r2 = r if r2 is None else r2; e = min(bevel, r * .4, max(r2, 1e-3) * .4 if r2 > 0 else 1, L * .4)
    pr = [(0, r - e), (e, r), (L - e, r2), (L, max(0, r2 - e))] if r2 > 0 else [(0, r - e), (e, r), (L, 0)]
    q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return lathe(pr, mat, seg, sharp=50).xf(Matrix.Translation(a) @ q)
def torus(R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=32, seg2=10, arc=360):
    return tube([(R * math.cos(math.radians(arc) * i / seg), R * math.sin(math.radians(arc) * i / seg), 0) for i in range(seg if arc >= 360 else seg + 1)], r, mat, seg=seg2, res=1, closed=arc >= 360).at(loc, rot)
def _spline(pts, res, closed):
    P = [Vector(p) for p in pts]; n = len(P); out = []
    if res <= 1: return P
    for i in range(n if closed else n - 1):
        g = lambda k: P[k % n] if closed else P[max(0, min(n - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(res):
            t = j / res; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return out
def tube(pts, r, mat, seg=10, res=6, closed=False, caps=True, flat=1.):
    """Smooth pipe through pts. r is a number or one radius per point. flat squashes the section."""
    Q = _spline(pts, res, closed); n = len(Q); rs = r if isinstance(r, (list, tuple)) else [r] * len(pts); R = []
    for i in range(n):
        u = i / max(1, (n if closed else n - 1)) * (len(rs) if closed else len(rs) - 1); k = int(u); t = u - k; a = rs[k % len(rs)]; b = rs[(k + 1) % len(rs)] if closed else rs[min(k + 1, len(rs) - 1)]
        R.append(a + (b - a) * (t * t * (3 - 2 * t)))
    T = [((Q[(i + 1) % n] - Q[i - 1]) if closed else (Q[min(n - 1, i + 1)] - Q[max(0, i - 1)])).normalized() for i in range(n)]
    up = Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((0, 1, 0)); nrm = (up - T[0] * up.dot(T[0])).normalized(); v = []; f = []
    fr = []
    for i in range(n):
        nrm = (nrm - T[i] * nrm.dot(T[i])).normalized(); fr.append(nrm.copy())
    tw = 0
    if closed:
        e = (fr[-1] - T[0] * fr[-1].dot(T[0])).normalized(); tw = math.atan2(e.cross(fr[0]).dot(T[0]), e.dot(fr[0]))
    for i in range(n):
        N = Matrix.Rotation(tw * i / n, 3, T[i]) @ fr[i] if closed else fr[i]; B = T[i].cross(N)
        for j in range(seg): a = 2 * pi * j / seg; v.append(Q[i] + (N * math.cos(a) * flat + B * math.sin(a)) * R[i])
    for i in range(n if closed else n - 1):
        for j in range(seg): a, b = i * seg, ((i + 1) % n) * seg; f.append((a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j))
    if not closed and caps: f += [tuple(range(seg)), tuple((n - 1) * seg + j for j in range(seg))]
    return from_poly(v, f, mat, sharp=60)
def loft(S, mat, r0=.08, r1=.08, seg=32, rings=14, stripe=None, stripe_mat=None, exp=2.6, caps=(None, None)):
    """Smooth body along Y. S rows: (y, half width, half height, centre z). r0/r1 round the two ends.
    stripe=k paints 2k segments along the top with stripe_mat. caps: material for the front and rear end faces."""
    def at(y):
        n = len(S[0]); k = max(i for i in range(len(S) - 1) if S[i][0] <= y + 1e-9); a, b = S[k], S[k + 1]; p = S[k - 1] if k else a; q = S[k + 2] if k + 2 < len(S) else b; h = b[0] - a[0]; t = (y - a[0]) / h; o = []
        for j in range(1, n):
            m0 = (b[j] - p[j]) / (b[0] - p[0]); m1 = (q[j] - a[j]) / (q[0] - a[0])
            o.append((2*t**3-3*t*t+1)*a[j] + (t**3-2*t*t+t)*h*m0 + (-2*t**3+3*t*t)*b[j] + (t**3-t*t)*h*m1)
        return o
    y0, y1 = S[0][0], S[-1][0]; E = 4
    ys = [y0 + r0 * (1 - math.cos(pi / 2 * i / E)) for i in range(E)] + [y0 + r0 + (y1 - r1 - y0 - r0) * i / rings for i in range(rings + 1)] + [y1 - r1 * (1 - math.cos(pi / 2 * i / E)) for i in range(E - 1, -1, -1)]
    v = []; f = []; idx = []
    for y in ys:
        w, h, z = at(y); ins = 0
        if y < y0 + r0: ins = r0 * (1 - math.sqrt(max(0, 1 - ((y0 + r0 - y) / r0) ** 2)))
        if y > y1 - r1: ins = r1 * (1 - math.sqrt(max(0, 1 - ((y - y1 + r1) / r1) ** 2)))
        w = max(.01, w - ins); h = max(.01, h - ins)
        for i in range(seg):
            a = 2 * pi * (i + .5) / seg; c, s = math.cos(a), math.sin(a); v.append((w * math.copysign(abs(c) ** (2 / exp), c), y, z + h * math.copysign(abs(s) ** (2 / exp), s)))
    R = len(ys)
    for r in range(R - 1):
        for i in range(seg):
            f.append((r*seg+i, r*seg+(i+1) % seg, (r+1)*seg+(i+1) % seg, (r+1)*seg+i)); idx.append(1 if stripe and abs((i + 1) % seg - seg / 4) <= stripe - .5 else 0)
    f += [tuple(range(seg)), tuple((R-1)*seg+i for i in range(seg))]; idx += [2, 3]
    return from_poly(v, f, [mat, stripe_mat or mat, caps[0] or mat, caps[1] or mat], idx, sharp=50)
def extrude(poly, depth, mat, bevel=.01, seg=2, loc=(0, 0, 0), rot=(0, 0, 0), holes=(), res=4, smooth=False):
    """Flat 2D outline (x, y points) given a thickness along Z, centred, with rounded edges. smooth rounds the outline itself."""
    cu = bpy.data.curves.new("t", 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0, depth / 2 - bevel); cu.bevel_depth = bevel; cu.bevel_resolution = seg - 1; cu.resolution_u = res
    for pl in (poly, *holes):
        if smooth:
            s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pl) - 1)
            for b, p in zip(s.bezier_points, pl): b.co = (*p, 0); b.handle_left_type = b.handle_right_type = 'AUTO'
        else:
            s = cu.splines.new('POLY'); s.points.add(len(pl) - 1)
            for b, p in zip(s.points, pl): b.co = (*p, 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); return _from_object(o, [mat], 50).at(loc, rot)
def text(body, size, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.0):
    """Block letters in the XY plane, centred. Rotate (90,0,0) to stand them up facing -Y."""
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = body; cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.resolution_u = 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); return _from_object(o, [mat], 40).at(loc, rot)
def star(n, R, r, off=90): return [((R if i % 2 == 0 else r) * math.cos(math.radians(off) + pi * i / n), (R if i % 2 == 0 else r) * math.sin(math.radians(off) + pi * i / n)) for i in range(2 * n)]
def ngon(n, r, off=0): return [(r * math.cos(math.radians(off) + 2 * pi * i / n), r * math.sin(math.radians(off) + 2 * pi * i / n)) for i in range(n)]
def ring_of(n, fn, axis='Z', off=0):
    """Sum of fn(i) rotated around an axis n times."""
    g = Geo()
    for i in range(n): g = g + fn(i).xf(Matrix.Rotation(math.radians(off) + 2 * pi * i / n, 4, axis))
    return g

# ------------------------------------------------------------------ sculpting: smooth blended solids (signed distance fields)
class Sdf:
    def __init__(s, f, lo, hi): s.f = f; s.lo = np.array(lo, float); s.hi = np.array(hi, float)
    def __call__(s, p): return s.f(p)
    def move(s, loc=(0, 0, 0), rot=(0, 0, 0)):
        M = np.array(Euler([math.radians(a) for a in rot]).to_matrix()); t = np.array(loc, float)
        c = np.array([[x, y, z] for x in (s.lo[0], s.hi[0]) for y in (s.lo[1], s.hi[1]) for z in (s.lo[2], s.hi[2])]) @ M.T + t
        return Sdf(lambda p: s.f((p - t) @ M), c.min(0), c.max(0))
    def flip(s): lo = s.lo.copy(); hi = s.hi.copy(); lo[0], hi[0] = -s.hi[0], -s.lo[0]; return Sdf(lambda p: s.f(p * np.array([-1, 1, 1])), lo, hi)
    def sym(s, k=.0): return join(s, s.flip(), k=k)
    def grow(s, d): return Sdf(lambda p: s.f(p) - d, s.lo - d, s.hi + d)
def ell(r, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = np.array((r,) * 3 if isinstance(r, (int, float)) else r, float)
    def f(p): k0 = np.linalg.norm(p / r, axis=-1); k1 = np.linalg.norm(p / (r * r), axis=-1); return k0 * (k0 - 1) / (k1 + 1e-9)
    return Sdf(f, -r, r).move(loc, rot)
def cap(a, b, ra, rb=None):
    """Limb from a to b, radius ra to rb."""
    a = np.array(a, float); b = np.array(b, float); rb = ra if rb is None else rb; d = b - a; L = d @ d + 1e-12
    def f(p): h = np.clip(((p - a) @ d) / L, 0, 1); return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
    m = max(ra, rb); return Sdf(f, np.minimum(a, b) - m, np.maximum(a, b) + m)
def rbox(size, r=.05, loc=(0, 0, 0), rot=(0, 0, 0)):
    h = np.array(size, float) / 2 - r
    def f(p): q = np.abs(p) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return Sdf(f, -h - r, h + r).move(loc, rot)
def tor(R, r, loc=(0, 0, 0), rot=(0, 0, 0)):
    return Sdf(lambda p: np.hypot(np.hypot(p[..., 0], p[..., 1]) - R, p[..., 2]) - r, (-R - r, -R - r, -r), (R + r, R + r, r)).move(loc, rot)
def path(pts, rs, k=0.): return join(*[cap(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)], k=k)
def join(*S, k=.05):
    """Union with a soft blend of width k."""
    def f(p):
        d = S[0](p)
        for s in S[1:]:
            e = s(p)
            if k > 0: h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d + (e - d) * h - k * h * (1 - h)
            else: d = np.minimum(d, e)
        return d
    return Sdf(f, np.min([s.lo for s in S], 0), np.max([s.hi for s in S], 0))
def cut(a, b, k=.02):
    def f(p): d = a(p); e = -b(p); h = np.clip(.5 - .5 * (d - e) / k, 0, 1); return d + (e - d) * h + k * h * (1 - h)
    return Sdf(f, a.lo, a.hi)
def both_of(a, b): return Sdf(lambda p: np.maximum(a(p), b(p)), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))
def half(axis, v, side=1):
    """Half space: axis 0/1/2, side=1 keeps coordinates below v. Useful as a mark."""
    return Sdf(lambda p: side * (p[..., axis] - v), (-9,) * 3, (9,) * 3)
def sculpt(s, mat, tris=1500, marks=(), res=64):
    """Turn a blended solid into a clean mesh. marks: (Sdf, Mat) pairs painted in order, with crisp edges, wherever the Sdf is negative."""
    from skimage.measure import marching_cubes
    pad = .04 * (s.hi - s.lo).max(); lo = s.lo - pad; hi = s.hi + pad; h = (hi - lo).max() / res; n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = s(g)
    V, F, _, _ = marching_cubes(d, 0); V = V * h + lo
    def grad(p, e=1e-3):
        G = np.stack([s(p + np.eye(3)[i] * e) - s(p - np.eye(3)[i] * e) for i in range(3)], -1); return G / (np.linalg.norm(G, axis=-1, keepdims=True) + 1e-12)
    if len(F) > tris:
        me = bpy.data.meshes.new("t"); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o)
        m = o.modifiers.new("d", 'DECIMATE'); m.ratio = tris / len(F); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = o.evaluated_get(dg); q = ev.to_mesh(); q.calc_loop_triangles()
        V = np.array([v.co for v in q.vertices]); F = np.array([t.vertices for t in q.loop_triangles]); ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    for _ in range(2): V = V - grad(V) * s(V)[:, None]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); flip = (fn * grad((a + b + c) / 3)).sum(-1) < 0; F[flip] = F[flip][:, ::-1]
    who = np.zeros(len(F), int); pal = [mat]
    for k, (g, m) in enumerate(marks):
        V, F, who, side = _split(V, F, who, g(V)); pal.append(m); who = np.where(side, k + 1, who)
    N = grad(V); P = V[F]; A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); ok = A > 1e-10
    return Geo(P[ok], N[F][ok], [pal[i] for i in who[ok]])
def _split(V, F, who, g):
    """Cut triangles along g=0 so painted markings have a clean curved border."""
    g = np.where(np.abs(g) < 1e-5, -1e-5, g); V = list(V); outF = []; outW = []; outS = []; cache = {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache: t = g[a] / (g[a] - g[b]); V.append(V[a] + (V[b] - V[a]) * t); cache[k] = len(V) - 1
        return cache[k]
    for f, w in zip(F, who):
        s = [g[i] < 0 for i in f]
        if all(s) or not any(s): outF.append(tuple(f)); outW.append(w); outS.append(s[0]); continue
        k = next(i for i in range(3) if s[i] != s[(i + 1) % 3] and s[i] != s[(i + 2) % 3]); a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; p, q = mid(a, b), mid(a, c)
        outF += [(a, p, q), (p, b, c), (p, c, q)]; outW += [w] * 3; outS += [s[k], not s[k], not s[k]]
    return np.array(V), np.array(outF), np.array(outW), np.array(outS)

# ------------------------------------------------------------------ wheels (shared look, many styles)
def wheel(R, W, hub, tyre=RUBBER, tread=14, rim=None, lugs=.03):
    """Wheel centred on the origin with its axle along X and the outer face towards +X. hub: Geo placed on the outer face, facing +X."""
    h = W / 2; r = R - lugs * .55; ri = R * .6; b = min(.07, h * .5); pr = [(-h * .8, ri), (-h * .96, ri + .02)] + [(-h + b - b * math.cos(pi / 2 * i / 4), r - b + b * math.sin(pi / 2 * i / 4)) for i in range(5)]
    pr += [(-p, q) for p, q in reversed(pr)]; g = lathe(pr + [pr[0]], tyre, 30, 'X', caps=False)
    if tread:
        v = []; f = []
        for row in (-1, 1):
            for k in range(tread):
                a = 2 * pi * (k + (.5 if row > 0 else 0)) / tread; da = 2 * pi / tread * .33; b0 = len(v)
                for rr in (r - .03, R):
                    for xx, sk in ((.012, -.25), (h * .8, .25)):
                        for d in (-1, 1): q = a + d * da + sk * da; z = rr - (.012 if xx > .05 else 0); v.append((row * xx, z * math.cos(q), z * math.sin(q)))
                f += [tuple(b0 + i for i in q) for q in ((4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        g += from_poly(v, f, tyre, sharp=30)
    rim = rim or WHITE; g += lathe([(-h * .75, 0), (-h * .75, ri), (h * .88, ri + .012), (h * .98, ri), (h * .98, ri * .92), (h * .62, ri * .88), (h * .62, 0)], rim, 30, 'X')
    return g + hub.at((h * .62, 0, 0))
def citrus_hub(r, peel, pulp, n=8):
    seg = lambda i: extrude([(r*.16, 0)] + [(r*.8*math.cos(t), r*.8*math.sin(t)) for t in np.linspace(-pi/n*.8, pi/n*.8, 4)], .04, pulp, .01, 2)
    return (ring_of(n, seg) + lathe([(0, r), (.02, r), (.03, r*.95), (.03, r*.88), (.018, r*.85), (.018, 0)], [peel, WHITE], 30, bands=[0, 0, 0, 0, 1]) + lathe([(0, r*.17), (.045, r*.17), (.06, r*.1), (.062, 0)], CHROME, 14)).at(rot=(0, 90, 0)).at(rot=(0,0,0))
def star_hub(r, col, cap, n=5):
    return (extrude(star(n, r*.92, r*.45), .05, col, .015, 2, loc=(0, 0, .02)) + lathe([(0, r*.2), (.06, r*.2), (.075, r*.12), (.078, 0)], cap, 16)).at(rot=(0, 90, 0))
def disc_hub(r, col, cap, spokes=5):
    return (ring_of(spokes, lambda i: box((r*.8, r*.22, .04), col, (r*.45, 0, .02), bevel=.012)) + lathe([(0, r*.24), (.06, r*.24), (.075, r*.15), (.078, 0)], cap, 16)).at(rot=(0, 90, 0))

# ------------------------------------------------------------------ assets and export
LIB = []
COMPACT = False  # True stores positions as 16-bit steps and colours as bytes, about a third smaller, for sets with many big models
class Asset:
    """Named tree of nodes. node(name, geo, loc, parent, rot) places geo with its own pivot; geo is given relative to that pivot. geo None makes an anchor."""
    def __init__(s, name): s.name = name; s.nodes = []
    def node(s, name, geo=None, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), scale=1.): s.nodes.append(dict(name=name, geo=geo, loc=loc, parent=parent, rot=rot, scale=scale)); return s
    def world(s, n):
        nd = next(x for x in s.nodes if x['name'] == n); m = Matrix.Translation(nd['loc']) @ Euler([math.radians(a) for a in nd['rot']]).to_matrix().to_4x4() @ Matrix.Scale(nd['scale'], 4)
        return s.world(nd['parent']) @ m if nd['parent'] else m
    def tris(s): return sum(n['geo'].tris() for n in s.nodes if n['geo'])
    def bounds(s):
        b = [n['geo'].xf(s.world(n['name'])).bounds() for n in s.nodes if n['geo'] and n['geo'].tris()]; return np.min([x[0] for x in b], 0), np.max([x[1] for x in b], 0)
    def save(s, ao=.9, ao_dist=.55, ground=False, rays=40):
        geos = [(n, n['geo'].xf(s.world(n['name']))) for n in s.nodes if n['geo'] and n['geo'].tris()]
        solid = [np.array([not m.glass and m.emit < .5 for m in g.M]) for _, g in geos]
        allP = np.concatenate([g.P[k] for (_, g), k in zip(geos, solid)]); T = allP.reshape(-1, 3).tolist(); tri = [(3*i, 3*i+1, 3*i+2) for i in range(len(allP))]
        if ground and len(allP): lo = allP.reshape(-1, 3).min(0); k = len(T); z = float(lo[2]) - .002; T += [(-50, -50, z), (50, -50, z), (50, 50, z), (-50, 50, z)]; tri += [(k, k+1, k+2), (k, k+2, k+3)]
        bvh = BVHTree.FromPolygons(T, tri) if tri else None; size = float(np.max(np.ptp(allP.reshape(-1, 3), axis=0))) if len(allP) else 1; dist = ao_dist * min(1.5, max(.3, size / 2.4)) if ao_dist == .55 else ao_dist
        i = np.arange(rays) + .5; ph = np.arccos(1 - 2 * i / rays); th = pi * (1 + 5 ** .5) * i; sph = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
        js = dict(asset=dict(version="2.0", generator="Zoomberry kit"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[{}], materials=[dict(name="toy", pbrMetallicRoughness=dict(metallicFactor=.1, roughnessFactor=.45)), dict(name="glass", alphaMode="BLEND", pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.08, baseColorFactor=[1, 1, 1, .35]))]); blob = bytearray()
        def acc(a, ct, ty, norm=False, mm=False, target=34962):
            while len(blob) % 4: blob.append(0)
            js['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes()); d = dict(bufferView=len(js['bufferViews'])-1, componentType=ct, count=len(a), type=ty)
            if norm: d['normalized'] = True
            if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
            js['accessors'].append(d); return len(js['accessors']) - 1
        yup = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); names = [n['name'] for n in s.nodes]; bl = []
        world = {id(n): g for n, g in geos}
        for n in s.nodes:
            m = C @ (Matrix.Translation(n['loc']) @ Euler([math.radians(a) for a in n['rot']]).to_matrix().to_4x4() @ Matrix.Scale(n['scale'], 4)) @ C.inverted(); t, q, sc = m.decompose(); d = dict(name=n['name'], translation=list(t), rotation=[q.x, q.y, q.z, q.w])
            if n['scale'] != 1: d['scale'] = [n['scale']] * 3
            js['nodes'].append(d)
            if n['parent']: next(x for x in js['nodes'] if x['name'] == n['parent']).setdefault('children', []).append(len(js['nodes']) - 1)
            else: js['scenes'][0]['nodes'].append(len(js['nodes']) - 1)
            g = n['geo']
            if not g or not g.tris(): continue
            if COMPACT: lo_, hi_ = yup(g.P.reshape(-1, 3)).min(0), yup(g.P.reshape(-1, 3)).max(0); mid = (lo_ + hi_) / 2; ext = float(max((hi_ - lo_).max() / 2, 1e-6))
            prims = []; wg = world[id(n)]; isg = np.array([m.glass for m in g.M])
            for gl in (False, True):
                k = isg == gl
                if not k.any(): continue
                P = g.P[k].reshape(-1, 3); N = g.N[k].reshape(-1, 3); M = [m for m, x in zip(g.M, k) if x]; col = np.repeat(np.array([m.lin for m in M]), 3, 0); pr = np.repeat(np.array([[m.rough, m.metal, m.emit] for m in M]), 3, 0)
                WP = wg.P[k].reshape(-1, 3); WN = wg.N[k].reshape(-1, 3); K = np.concatenate([np.round(P, 5), np.round(N, 2), np.round(col, 4), np.round(pr, 3)], 1); _, ui, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); vis = np.ones(len(ui))
                if ao and bvh and not gl:
                    cache = {}
                    for a, u in enumerate(ui):
                        kk = (*np.round(WP[u], 4), *np.round(WN[u], 1))
                        if kk not in cache:
                            nn = WN[u]; o = Vector(WP[u] + nn * .006); hit = 0.; tot = 0.
                            for r in sph:
                                dt = r @ nn
                                if dt < .08: continue
                                tot += dt; h = bvh.ray_cast(o, Vector(r), dist)[3]
                                if h is not None: hit += dt * (1 - h / dist) ** .6
                            cache[kk] = 1 - ao * hit / tot
                        vis[a] = cache[kk]
                c16 = np.round(np.clip(np.concatenate([col[ui], vis[:, None]], 1), 0, 1) * 65535).astype('<u2'); n8 = np.zeros((len(ui), 4), 'i1'); n8[:, :3] = np.round(yup(N[ui]) * 127); uv0 = np.round(pr[ui][:, :2] * 65535).astype('<u2'); uv1 = np.round(np.stack([pr[ui][:, 2], np.zeros(len(ui))], 1) * 65535).astype('<u2')
                if COMPACT:
                    q16 = np.zeros((len(ui), 4), '<i2'); q16[:, :3] = np.round((yup(P[ui]) - mid) / ext * 32767); at = dict(POSITION=acc(q16, 5122, "VEC3", True, mm=True)); js['bufferViews'][-1]['byteStride'] = 8; ac = js['accessors'][-1]; ac['min'] = ac['min'][:3]; ac['max'] = ac['max'][:3]
                else: at = dict(POSITION=acc(yup(P[ui]).astype('<f4'), 5126, "VEC3", mm=True))
                n_js = acc(n8, 5120, "VEC3", True); js['bufferViews'][-1]['byteStride'] = 4; at['NORMAL'] = n_js
                at['COLOR_0'] = acc(np.round(c16 / 257).astype('u1'), 5121, "VEC4", True) if COMPACT else acc(c16, 5123, "VEC4", True); at['TEXCOORD_0'] = acc(uv0, 5123, "VEC2", True)
                if not COMPACT or uv1.any(): at['TEXCOORD_1'] = acc(uv1, 5123, "VEC2", True)
                ix = inv.astype('<u2' if len(ui) < 65535 else '<u4'); prims.append(dict(attributes=at, indices=acc(ix, 5123 if ix.dtype == np.dtype('<u2') else 5125, "SCALAR", target=34963), material=int(gl)))
                bl.append((n, P[ui], inv.reshape(-1, 3), N[ui], np.concatenate([col[ui] * vis[:, None], np.ones((len(ui), 1))], 1), pr[ui], gl))
            js['meshes'].append(dict(name=n['name'], primitives=prims))
            if COMPACT: js['nodes'].append(dict(name=n['name'] + '_mesh', translation=mid.tolist(), scale=[ext] * 3, mesh=len(js['meshes']) - 1)); d.setdefault('children', []).append(len(js['nodes']) - 1)
            else: d['mesh'] = len(js['meshes']) - 1
        js['buffers'][0]['byteLength'] = len(blob); js['extensionsUsed'] = js['extensionsRequired'] = ["KHR_mesh_quantization"]; J = json.dumps(js, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4)
        while len(blob) % 4: blob.append(0)
        with open(os.path.join(OUT, s.name + ".glb"), 'wb') as fh: fh.write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(blob)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
        lo, hi = s.bounds(); print(f"{s.name}: {s.tris()} tris, {len(blob)//1024} KB, size {np.round(hi-lo,2)}, min {np.round(lo,2)}, max {np.round(hi,2)}", flush=True); LIB.append((s, bl)); return s
def reset():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials): 
        for x in list(c): c.remove(x)
def write_blend(name, spacing=3.):
    """Keep an editable copy of everything saved so far, laid out in a row."""
    sc = bpy.context.scene; mats = {}
    def bmat(pr, gl):
        k = (round(float(pr[0]), 2), round(float(pr[1]), 2), round(float(pr[2]), 2), gl)
        if k not in mats:
            m = bpy.data.materials.new(f"toy r{k[0]} m{k[1]}" + (f" glow{k[2]}" if k[2] else "") + (" glass" if gl else "")); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = "Col"; nt.links.new(a.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = k[0]; b.inputs["Metallic"].default_value = k[1]
            if k[2]: nt.links.new(a.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = k[2] * 3
            if gl: b.inputs["Alpha"].default_value = .35
            mats[k] = m
        return mats[k]
    x = 0
    for a, bl in LIB:
        col = bpy.data.collections.new(a.name); sc.collection.children.link(col); obs = {}
        lo, hi = a.bounds(); w = float(hi[0] - lo[0])
        for n in a.nodes:
            parts = [b for b in bl if b[0] is n]
            if parts:
                V = np.concatenate([p[1] for p in parts]); off = np.cumsum([0] + [len(p[1]) for p in parts]); F = np.concatenate([p[2] + o for p, o in zip(parts, off)]); Nn = np.concatenate([p[3] for p in parts]); Cc = np.concatenate([p[4] for p in parts]); Pr = np.concatenate([p[5] for p in parts]); gl = np.concatenate([[p[6]] * len(p[2]) for p in parts])
                me = bpy.data.meshes.new(n['name']); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set("color", Cc.ravel()); me.normals_split_custom_set_from_vertices(Nn.tolist()); sl = {}
                idx = []
                for f, g in zip(F, gl):
                    m = bmat(Pr[f[0]], g)
                    if m not in sl: sl[m] = len(sl); me.materials.append(m)
                    idx.append(sl[m])
                me.polygons.foreach_set("material_index", idx); o = bpy.data.objects.new(f"{a.name}.{n['name']}", me)
            else: o = bpy.data.objects.new(f"{a.name}.{n['name']}", None); o.empty_display_size = .1
            col.objects.link(o); obs[n['name']] = o; o.location = n['loc']; o.rotation_euler = [math.radians(r) for r in n['rot']]; o.scale = (n['scale'],) * 3
            if n['parent']: o.parent = obs[n['parent']]
            else: o.location.x += x - float(lo[0])
        x += w + max(.4, w * .3)
    p = os.path.join(ROOT, "blender", name + ".blend"); bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); print("saved", p)
def want(n): return len(sys.argv) < 2 or n in sys.argv[1:]
reset()
