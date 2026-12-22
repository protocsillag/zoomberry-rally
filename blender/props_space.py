"""Scenery for Aurora Orrery: a clockwork model of the planets, floating under an aurora.
Planets, the sun, asteroids and the arm are centred on their origin; everything else stands on z=0."""
from kit import *
from kit import sculpt as plain_sculpt

# ------------------------------------------------------------------ palette
BR = Mat('#e2a43a', .2, .78); BRL = Mat('#ffd069', .18, .68); BRD = Mat('#a86a24', .36, .65)
ICE = Mat('#a9e4f8', .16, 0, .08); ICE2 = Mat('#6cc6f0', .16, 0, .08); ICED = Mat('#3f93d8', .2, 0, .08); ICEG = glow('#8debff', .35); ICEH = glow('#d8fbff', .5)
IND = satin('#2c2a68'); INDL = satin('#45409a'); INDD = satin('#1d1a48'); TEAL = paint('#14808f'); TEALL = paint('#2bb5b4')
CORAL = paint('#ff7d68'); MINT = paint('#8ff0c4'); CREAM = paint('#fff0d4'); WARM = glow('#ffc21f', .4); GOLD = (glow('#ffd21f', .4), glow('#ffb30f', .3)); PANEL = Mat('#171a3a', .45)

# ------------------------------------------------------------------ helpers (also used by props_volcano)
def rng(seed): return np.random.default_rng(seed)
def smax(q, k): m = q.max(-1, keepdims=True); return m[..., 0] + k * np.log(np.exp((q - m) / k).sum(-1))
def chunk(r, n=16, seed=0, k=.05, j=.2, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Chiselled boulder: the soft intersection of n random planes, about r in half size."""
    r = np.array((r,) * 3 if isinstance(r, (int, float)) else r, float); g = rng(seed); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = pi * (1 + 5 ** .5) * i + g.uniform(0, 6)
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + g.normal(0, .16, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; off = 1 - g.uniform(0, j, n)
    return Sdf(lambda p: smax((p / r) @ d.T - off, k) * r.min(), -r * 1.35, r * 1.35).move(loc, rot)
def waves(seed, f, n=5):
    """Smooth pseudo-random field, roughly -1..1."""
    g = rng(seed); a = g.normal(0, 1, (n, 3)); a = a / np.linalg.norm(a, axis=1)[:, None] * g.uniform(.6, 1.4, (n, 1)) * f; b = g.uniform(0, 6.28, n)
    return lambda p: np.sin(p @ a.T + b).sum(-1) / n ** .5 / 1.2
def lumpy(s, amp, f, seed=0): w = waves(seed, f); return Sdf(lambda p: s(p) + amp * w(p), s.lo - amp, s.hi + amp)
def region(fn): return Sdf(fn, (-1,) * 3, (1,) * 3)
def geodesic(n):
    t = (1 + 5 ** .5) / 2; I = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]) / math.hypot(1, t)
    Fi = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = []; ix = {}; F = []
    def add(p):
        p = p / np.linalg.norm(p); k = tuple(np.round(p, 6) + 0.)
        if k not in ix: ix[k] = len(V); V.append(p)
        return ix[k]
    for a, b, c in Fi:
        A, B, C = I[a], I[b], I[c]; g = {(i, j): add(A + (B - A) * i / n + (C - A) * j / n) for i in range(n + 1) for j in range(n + 1 - i)}
        for i in range(n):
            for j in range(n - i):
                F.append((g[i, j], g[i + 1, j], g[i, j + 1]))
                if i + j < n - 1: F.append((g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    return np.array(V), np.array(F)
def _cut_mesh(V, F, who, g, fixed, normal, proj):
    """Split a mesh along g=0. Free vertices close to the line are first moved onto it, so the border stays smooth and has few slivers.
    normal and proj give the surface direction at a point and put a point back on the surface."""
    edge = np.full(len(V), 9.); W = V.copy()
    for i in range(3): L = np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1); np.minimum.at(edge, F[:, i], L); np.minimum.at(edge, F[:, (i + 1) % 3], L)
    for _ in range(5):
        d = g(W); n = normal(W); G = np.stack([g(W + np.eye(3)[i] * 1e-3) - g(W - np.eye(3)[i] * 1e-3) for i in range(3)], -1) / 2e-3; G -= n * (G * n).sum(-1, keepdims=True); W = proj(W - np.clip(d / ((G * G).sum(-1) + 1e-9), -9, 9)[:, None] * G * (np.linalg.norm(W - V, axis=1) < edge)[:, None])
    near = (np.linalg.norm(W - V, axis=1) < .32 * edge) & (np.abs(g(W)) < 1e-3) & ~fixed; V = np.where(near[:, None], W, V); d = g(V); d = np.where(near | (np.abs(d) < 1e-6), 0, d)
    ball_ = normal is proj; V = list(V); D = list(d); fx = list(fixed | near); cache = {}; oF = []; oW = []; oS = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache: t = D[a] / (D[a] - D[b]); V.append(proj((V[a] + (V[b] - V[a]) * t)[None])[0] if ball_ else V[a] + (V[b] - V[a]) * t); fx.append(True); D.append(0); cache[k] = len(V) - 1
        return cache[k]
    for f, w in zip(F.tolist(), who):
        s = [0 if D[i] == 0 else (1 if D[i] > 0 else -1) for i in f]
        if not (1 in s and -1 in s): T = [(tuple(f), -1 in s or (s == [0, 0, 0] and float(g(proj((sum(V[i] for i in f) / 3)[None]))[0]) < 0))]
        elif 0 in s: k = s.index(0); a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; m = mid(b, c); T = [((a, b, m), D[b] < 0), ((a, m, c), D[c] < 0)]
        else: k = next(i for i in range(3) if s[i] != s[(i + 1) % 3] and s[i] != s[(i + 2) % 3]); a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; p, q = mid(a, b), mid(a, c); T = [((a, p, q), D[a] < 0), ((p, b, c), D[a] > 0), ((p, c, q), D[a] > 0)]
        for t, k in T: oF.append(t); oW.append(w); oS.append(k)
    return np.array(V), np.array(oF), np.array(oW), np.array(oS), np.array(fx)
def _sound(P):
    """Which triangles keep three separate corners and some area once the file is rounded."""
    e = np.stack([np.linalg.norm(P[:, i] - P[:, (i + 1) % 3], axis=1) for i in range(3)], 1); A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); ok = (e.min(1) > 5e-5) & (A > 1e-9)
    q = np.sort(np.unique(np.round(P.reshape(-1, 3), 5), axis=0, return_inverse=True)[1].reshape(-1, 3), 1); first = np.zeros(len(P), bool); first[np.unique(q, axis=0, return_index=True)[1]] = True; return ok & first
def sculpt(s, mat, tris=1500, marks=(), res=64):
    """kit.sculpt with cleaner painted borders for fewer triangles."""
    g = plain_sculpt(s, mat, tris, (), res)
    if not marks: return g
    _, ix, inv = np.unique(np.round(g.P.reshape(-1, 3), 6), axis=0, return_index=True, return_inverse=True); V = g.P.reshape(-1, 3)[ix]; F = inv.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    def normal(p, e=1e-3): G = np.stack([s(p + np.eye(3)[i] * e) - s(p - np.eye(3)[i] * e) for i in range(3)], -1); return G / (np.linalg.norm(G, axis=-1, keepdims=True) + 1e-12)
    proj = lambda p: p - normal(p) * s(p)[:, None]; who = np.zeros(len(F), int); pal = [mat]; fx = np.zeros(len(V), bool)
    for k, (q, m) in enumerate(marks): V, F, who, side, fx = _cut_mesh(V, F, who, q, fx, normal, proj); pal.append(m); who = np.where(side, k + 1, who)
    P = V[F]; N = normal(V); ok = _sound(P); return Geo(P[ok], N[F][ok], [pal[i] for i in who[ok]])
def globe(n, mat, marks=(), disp=None):
    """Unit sphere with crisp painted regions (functions of direction, negative inside), raised by disp(direction)."""
    V, F = geodesic(n); who = np.zeros(len(F), int); pal = [mat]; unit = lambda a: a / np.linalg.norm(a, axis=-1, keepdims=True); fx = np.zeros(len(V), bool)
    for k, (g, m) in enumerate(marks): V, F, who, side, fx = _cut_mesh(V, F, who, g, fx, unit, unit); pal.append(m); who = np.where(side, k + 1, who)
    if disp is None: P = N = V
    else:
        at = lambda d: unit(d) * (1 + disp(unit(d)))[:, None]; up = np.where(np.abs(V[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); a = unit(np.cross(up, V)); b = np.cross(V, a); e = .012
        P = at(V); N = unit(np.cross(at(V + e * a) - at(V - e * a), at(V + e * b) - at(V - e * b)))
    T = P[F]; ok = _sound(T)
    return Geo(T[ok], N[F][ok], [pal[i] for i in who[ok]])
def dirs(*ll): return [np.array([math.cos(math.radians(b)) * math.cos(math.radians(a)), math.cos(math.radians(b)) * math.sin(math.radians(a)), math.sin(math.radians(b))]) for a, b in ll]
def stand(g, d, r=1., spin=0):
    """Put a piece built along +Z on a sphere, pointing out along d."""
    d = Vector(d); return g.xf(Matrix.Translation(d * r) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z'))
def gem(h, r, mats, seed=0, n=6, tip=.32, bev=.05, base=.78):
    """Faceted crystal along +Z with an open bottom; each facet takes one of mats."""
    g = rng(seed); v = []; f = []; idx = []; c = g.uniform(-.25, .25, 2) * r; cut = g.uniform(-.1, .1, n) * h
    for i in range(n): a = 2 * pi * i / n; v.append((r * base * math.cos(a), r * base * math.sin(a), 0))
    for i in range(n): a = 2 * pi * i / n; v.append((r * math.cos(a), r * math.sin(a), h * (1 - tip) + cut[i] * .6))
    v.append((c[0], c[1], h)); o = g.integers(0, len(mats))
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n)]; idx += [(i + o) % len(mats)] * 2 + [(i + o + 1) % len(mats)]
    return from_poly(v, f, list(mats), idx, bevel=bev, seg=1) if bev else from_poly(v, f, list(mats), idx, sharp=12)
def cluster(n, R, h, r, mats, seed=0, lean=34, tip=.32, n6=6, bev=.05, core=1.):
    """A tall crystal with shorter ones leaning out around it."""
    g = rng(seed); G = gem(h * core, r, mats, seed, n6, tip, bev).at((0, 0, -.05 * h), (g.uniform(-5, 5), g.uniform(-5, 5), g.uniform(0, 60)))
    for i in range(n):
        a = 360 * (i + g.uniform(-.2, .2)) / n; q = (.38 if i % 2 else .62) * g.uniform(.85, 1.15); rr = r * (.6 if i % 2 else .8); d = R * (1 if i % 2 else .7)
        G += gem(h * q, rr, mats, seed + i + 1, n6, tip, bev).at((d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), -.04 * h), (0, lean * g.uniform(.6, 1.1) * (1 if i % 2 else .6), a))
    return G
def gear_outline(n, R, root, top=.17, bot=.29):
    o = []
    for i in range(n):
        for rr, q in ((root, -bot), (R, -top), (R, top), (root, bot)): a = 2 * pi * (i + q) / n; o.append((rr * math.cos(a), rr * math.sin(a)))
    return o
def sector(r0, r1, a, w, k=5):
    """Window between two spokes: radii r0..r1, centred on angle a, spokes w wide."""
    e0 = a[1] - math.asin(min(.9, w / 2 / r0)); e1 = a[1] - math.asin(w / 2 / r1); c = a[0]
    return [(r1 * math.cos(c + t), r1 * math.sin(c + t)) for t in np.linspace(-e1, e1, k)] + [(r0 * math.cos(c + t), r0 * math.sin(c + t)) for t in np.linspace(e0, -e0, 3)]
def gear(n, R, th, mat, hub=BRL, jewel=ICEG, spokes=5, rim=.66, bev=.04, tooth=.16, detail=1, back=True):
    """Clock gear lying in XY, centred on the origin: open spokes, raised hub with a jewel, studs on the rim."""
    root = R * (1 - tooth); s = pi / spokes; g = extrude(gear_outline(n, R - bev, root), th * .8, mat, bev, 1, holes=[sector(R * .3, R * rim, (2 * s * i + s, s), R * .13) for i in range(spokes)])
    half_ = lathe([(0, R * .245), (th * .44, R * .245), (th * .5, R * .22), (th * .5, R * .14)], hub, 16 if detail else 10, caps=False)
    j = lathe([(th * .42, R * .15), (th * .56, R * .11), (th * .6, 0)], jewel, 10, sharp=20)
    one = half_ + j
    if detail: one += ring_of(spokes, lambda i: lathe([(th * .38, R * .035), (th * .47, R * .035), (th * .5, 0)], hub, 7).at((R * (rim + 1 - tooth) / 2, 0, 0)), off=0)
    return g + one + (one.at(rot=(180, 0, 0)) if back else Geo())
def band(R0, R1, w, mat, seg=48, b=.02):
    """Flat hoop round Z: radii R0..R1, height w."""
    h = w / 2
    if not b: return lathe([(-h, R0), (-h, R1), (h, R1), (h, R0), (-h, R0)], mat, seg, caps=False)
    return lathe([(-h, R0 + b), (-h, R1 - b), (-h + b, R1), (h - b, R1), (h, R1 - b), (h, R0 + b), (h - b, R0), (-h + b, R0), (-h, R0 + b)], mat, seg, sharp=50, caps=False)
def rod(a, b, r, mat, seg=6): return tube([a, b], r, mat, seg, 1, caps=False)
def star3(R, r, d, mats, n=5, bev=.035):
    """Puffy faceted star standing in XZ, facing -Y, with two-tone facets."""
    o = star(n, R, r); m = len(o); v = [(x, 0, z) for x, z in o] + [(0, -d, 0), (0, d, 0)]; f = []; idx = []
    for i in range(m): f += [(i, (i + 1) % m, m), (i, (i + 1) % m, m + 1)]; idx += [i % 2, i % 2]
    return from_poly(v, f, list(mats), idx, sharp=1, bevel=R * bev, seg=1)
def drop_to(s, x, z, y0=-60., steps=60):
    """March along +Y until the solid s is hit; the y of its front surface at (x, z)."""
    p = np.array([x, y0, z], float)
    for _ in range(steps): p[1] += max(.0, float(s(p[None])[0])) * .8
    return p[1]
def clear_check(a, w, h):
    """Stop the build if anything reaches into a road opening w wide and h high."""
    u = [(i / 8, j / 8) for i in range(9) for j in range(9 - i)]
    for n in a.nodes:
        if not n['geo']: continue
        P = n['geo'].xf(a.world(n['name'])).P
        for s, t in u:
            q = P[:, 0] * (1 - s - t) + P[:, 1] * s + P[:, 2] * t; bad = (np.abs(q[:, 0]) < w / 2 - 1e-3) & (q[:, 2] < h - 1e-3) & (q[:, 2] > .02)
            assert not bad.any(), f"{a.name}.{n['name']} blocks the opening at {q[bad][0]}"
def pins(col=BR, r=.985):
    """The brass axle ends that show every planet is part of the machine."""
    p = lathe([(r, .13), (r + .03, .13), (r + .045, .115), (r + .045, .05), (r + .12, .04), (r + .15, .06), (r + .19, .045), (r + .205, 0)], col, 12, caps=False); return p + p.at(rot=(180, 0, 0))

# ------------------------------------------------------------------ planets
def planet_a():
    """Butterscotch: a banded gas giant with a tilted ring."""
    a = Asset('sp_planet_a'); lon = lambda p: np.arctan2(p[..., 1], p[..., 0])
    def edge(z, amp, k, ph): return lambda p: p[..., 2] - z - amp * np.sin(k * lon(p) + ph) * (1 - p[..., 2] ** 2) - amp * .45 * np.sin((2 * k + 1) * lon(p) + 2 * ph)
    c = dict(p=satin('#ff9f7a'), c=satin('#ffe6bd'), g=satin('#f2b54e'), r=satin('#f0705e'), t=satin('#3fa9ad'), d=satin('#c9566a'))
    m = [(edge(.78, .02, 5, 0), c['c']), (edge(.58, .03, 6, 1), c['g']), (edge(.42, .022, 7, 2), c['c']), (edge(.26, .035, 5, 3), c['r']), (edge(.02, .035, 6, 4), c['p']), (edge(-.1, .02, 8, 5), c['c']), (edge(-.3, .035, 5, 1.5), c['g']), (edge(-.46, .025, 7, .5), c['r']), (edge(-.62, .025, 6, 2.5), c['c']), (edge(-.8, .02, 5, 3.5), c['t'])]
    o, = dirs((-62, -12)); e1 = np.cross([0, 0, 1], o); e1 /= np.linalg.norm(e1); e2 = np.cross(o, e1)
    def spot(w, h, tw=0): return lambda p: np.where(p @ o > 0, np.hypot(p @ e1 / w, (p @ e2 + tw * (p @ e1)) / h) - 1, 1.)
    m += [(spot(.4, .25), c['c']), (spot(.32, .185), c['d']), (spot(.2, .11), c['p']), (spot(.1, .05), c['c'])]
    g = globe(11, c['t'], m) + pins()
    ring = Geo()
    for r0, r1, mt, h in ((1.32, 1.5, satin('#ffe0a6'), .014), (1.53, 1.79, BR, .02), (1.82, 1.93, ICE, .014), (1.98, 2.1, satin('#ff9f7a'), .012)): ring += lathe([(-h, r0), (-h, r1), (h, r1), (h, r0), (-h, r0)], mt, 52, sharp=50, caps=False)
    a.node('body', g.at(rot=(0, 14, 0)) + ring.at(rot=(9, 20, 0))); a.save(ao_dist=.35)
def planet_b():
    """Old Pockmark: a cratered moon."""
    a = Asset('sp_planet_b'); B = satin('#c9cfe8'); FL = satin('#7f86bd'); RI = satin('#eceffb'); DK = satin('#a5acd4')
    cs = [((-75, 18), .44, .085), ((-15, -22), .36, .075), ((-125, -30), .30, .065), ((35, 32), .33, .07), ((100, 5), .42, .08), ((160, 38), .32, .07), ((170, -28), .38, .075), ((-60, -52), .2, .05), ((-28, 52), .24, .05), ((60, -40), .28, .06), ((-150, 12), .2, .045), ((-100, 58), .2, .045), ((8, 6), .19, .045), ((-102, 0), .17, .04), ((70, 60), .18, .04), ((135, -60), .2, .045)]
    D = dirs(*[c[0] for c in cs]); ang = lambda d: (lambda p: np.arccos(np.clip(p @ d, -1, 1)))
    def disp(p):
        h = .012 * waves(3, 3.2)(p)
        for d, (_, r, k) in zip(D, cs): t = ang(d)(p) / r; h = h + np.where(t < 1, -k + (k * 1.45) * np.clip((t - .62) / .38, 0, 1) ** 1.6, k * .45 * np.exp(-((t - 1) / .22) ** 2) * (t < 2))
        return h
    m = []
    for d, (_, r, k) in zip(D, cs): m += [(lambda p, d=d, r=r: ang(d)(p) - r * 1.17, RI), (lambda p, d=d, r=r: ang(d)(p) - r * .97, DK), (lambda p, d=d, r=r: ang(d)(p) - r * .63, FL)]
    g = globe(12, B, m, disp) + pins(r=.97)
    for i, s in ((0, 1.), (4, .9), (6, .85)): g += stand(cluster(4, .055, .2 * s, .04, [glow('#8ff0d8', .5), glow('#c8fff0', .5), MINT], 3 + i, bev=0), D[i], .905)
    a.node('body', g); a.save(ao_dist=.3)
def planet_c():
    """Puddle: an ocean world with raised cartoon continents and small clouds."""
    a = Asset('sp_planet_c'); SEA = Mat('#1f8fd0', .16); SH = Mat('#48c3e2', .18); SAND = satin('#ffe3a0'); GR = satin('#63d39a'); GR2 = satin('#36ab86'); SN = satin('#f6fbff')
    bl = [((-70, 25), .42), ((-50, 5), .30), ((-88, 2), .22), ((-20, -35), .34), ((-5, -20), .22), ((40, 25), .45), ((62, 2), .33), ((110, -20), .38), ((130, 10), .26), ((-150, 25), .42), ((-165, -5), .28), ((-120, -38), .28), ((175, -45), .25), ((5, 48), .18), ((-35, 45), .15)]; D = dirs(*[b[0] for b in bl]); w = waves(5, 9)
    def land(p):
        s = 0
        for d, (_, r) in zip(D, bl): s = s + np.exp(-(np.arccos(np.clip(p @ d, -1, 1)) / r) ** 2 * 1.4)
        return .62 - s + .07 * w(p)
    pole = lambda p: .87 - np.abs(p[..., 2]) + .025 * np.sin(6 * np.arctan2(p[..., 1], p[..., 0])); st = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    disp = lambda p: np.maximum(.035 * st(-land(p) / .09) + .03 * st((-land(p) - .42) / .3), .04 * st(-pole(p) / .03))
    g = globe(11, SEA, [(lambda p: land(p) - .11, SH), (land, SAND), (lambda p: land(p) + .09, GR), (lambda p: land(p) + .56, GR2), (pole, SN)], disp) + pins(r=1.02)
    for i, (k, h) in enumerate((((-68, 20), .15), ((-60, 27), .11), ((42, 24), .15), ((-150, 26), .15), ((112, -20), .13), ((-18, -34), .12), ((52, 18), .1))):
        d, = dirs(k); g += stand(lathe([(0, h * .62), (h * .62, h * .24), (h, 0)], [satin('#8b6fb8'), SN], 7, bands=[0, 1], sharp=20, caps=False), d, 1.045)
    puff = sum((ball(q, Mat('#ffffff', .7, 0, .08), c, seg=8) for q, c in (((.085, .075, .07), (0, 0, .025)), ((.062, .058, .05), (.095, .012, 0)), ((.055, .05, .045), (-.095, -.01, 0)))), Geo())
    for i, (k, s) in enumerate((((-95, 18), 1.3), ((-40, 28), 1.1), ((-55, -25), 1.4), ((5, 8), 1.2), ((75, 32), 1.4), ((150, -20), 1.4), ((-140, -8), 1.2))): d, = dirs(k); g += stand(puff.at(scale=s), d, 1.12, i * 1.3)
    a.node('body', g); a.save(ao_dist=.3)
def planet_d():
    """Humbug: a puffed candy-swirl world with a belt of crystals."""
    a = Asset('sp_planet_d'); C = [paint('#ff8f86'), paint('#fff3dc'), paint('#7fe3c4'), paint('#fff3dc')]; n, k, L = 12, 6, 24
    def P(i, j, e=0, q=0):
        b = pi * (j / L - .5) + q; t = i / k; l = 2 * pi * t / n + e + 1.5 * b - 1.5 * q; h = 1 + .055 * (abs(math.sin(pi * (t + e * n / 2 / pi))) ** .55 - .75) * min(1, math.cos(b) / .5)
        return Vector((h * math.cos(b) * math.cos(l), h * math.cos(b) * math.sin(l), h * math.sin(b)))
    v = [P(i, j) for j in range(L + 1) for i in range(n * k)]; f = []; idx = []
    for j in range(L):
        for i in range(n * k): i2 = (i + 1) % (n * k); f.append((j * n * k + i, j * n * k + i2, (j + 1) * n * k + i2, (j + 1) * n * k + i)); idx.append(i // k % 4)
    g = from_poly(v, f, C, idx, sharp=180) + pins()
    belt = [ICEG, ICE, ICE2]
    for i in range(8): d, = dirs((45 * i - 62, 14 * math.sin(i * 2.4))); g += stand(cluster(4, .085, .36 if i % 2 else .27, .075, belt, 20 + i, 30, bev=.008 if i % 2 else 0), d, .95)
    for i in range(14):
        d, = dirs((i * 137.5, (42 if i % 2 else -42) + 11 * math.sin(i * 1.7))); g += stand(lathe([(0, .036), (.022, .032), (.036, 0)], BRL, 8, sharp=180, caps=False), d, .99)
    a.node('body', g); a.save(ao_dist=.3)

# ------------------------------------------------------------------ the machine
def sun():
    a = Asset('sp_sun'); w = waves(4, 4.2); w2 = waves(9, 7)
    g = globe(8, Mat('#ffa400', .9, 0, .35), [(lambda p: w(p) - .15, Mat('#ffbe00', .9, 0, .4)), (lambda p: w(p) + .4 + .1 * w2(p), Mat('#ffd91f', .9, 0, .45)), (lambda p: w(p) + .95, Mat('#fff07a', .9, 0, .5))], lambda p: .015 * w2(p))
    ax = lathe([(.98, .2), (1.03, .2), (1.06, .16), (1.06, .09), (1.12, .07), (1.62, .055), (1.66, .1), (1.8, .1), (1.83, .07), (1.86, .05), (1.98, .035), (2.02, .06), (2.08, .045), (2.1, 0)], BR, 14, caps=False); g += ax + ax.at(rot=(180, 0, 0))
    g += band(1.66, 1.84, .1, BR, 48, 0) + ring_of(24, lambda i: box((.1, .03 if i % 6 else .07, .03), BRL if i % 6 else ICEH, (1.75, 0, .055), bevel=0)) + band(1.68, 1.8, .07, BRD, 48, 0).at(rot=(90, 0, 20))
    a.node('body', g)
    r1 = band(1.2, 1.27, .15, BRL, 44, 0).at(rot=(90, 0, 0)); s1 = r1 + r1.at(rot=(0, 0, 90)) + band(1.19, 1.26, .1, BR, 44, 0) + ring_of(4, lambda i: ball(.07, CORAL if i % 2 else MINT, (1.29, 0, 0), seg=10)); a.node('spin_a', s1, parent='body', rot=(24, 0, 0))
    s2 = band(1.42, 1.5, .24, BR, 52, 0) + band(1.41, 1.49, .1, BRL, 44, 0).at(rot=(90, 0, 0)) + ring_of(12, lambda i: star3(.11, .05, .04, (ICEH, ICEG), bev=0).at((0, -1.5, 0)) if i % 3 == 0 else ball((.035, .02, .035), BRL, (0, -1.5, 0), seg=5))
    a.node('spin_b', s2, parent='body', rot=(-34, 22, 0)); a.save(ao_dist=.3)
def gear_big():
    a = Asset('sp_gear_big'); g = gear(20, 4, .6, BR, BRL, TEALL, spokes=6, bev=.05, tooth=.12, rim=.68) + band(2.95, 3.2, .52, BRL, 40, 0)
    a.node('body', g.at((0, 0, .36))); a.save(ao_dist=.6)
def gear_small():
    a = Asset('sp_gear_small'); g = gear(14, 1.6, .5, Mat('#d98f3a', .28, .7), BRL, CORAL, spokes=4, bev=.035, tooth=.17, rim=.66) + band(1.12, 1.22, .45, BRL, 32, 0)
    a.node('body', g.at((0, 0, .3))); a.save(ao_dist=.4)
def arm():
    a = Asset('sp_arm'); g = lathe([(-.7, .3), (-.7, .55), (-.6, .62), (-.35, .62), (-.3, .5), (.3, .5), (.35, .62), (.6, .62), (.7, .55), (.7, .3)], BR, 24) + lathe([(.7, .3), (.8, .28), (.9, .14), (.92, 0)], TEALL, 16, caps=False).both(2)
    n = 6; h = lambda x: .52 - .3 * (x - .4) / 8.9; P = lambda k, x: (x, h(x) * math.sin(2 * pi * k / 3), h(x) * math.cos(2 * pi * k / 3))
    X = [.45 + (9.1 - .45) * i / n for i in range(n + 1)]
    for k in range(3):
        g += rod(P(k, X[0]), P(k, X[-1]), .085, BR, 6)
        for i in range(n): g += rod(P(k + (i % 2), X[i]), P(k + 1 - (i % 2), X[i + 1]), .04, BRL, 5)
    for i in range(1, n, 2):
        g += sum((rod(P(k, X[i]), P(k + 1, X[i]), .045, BRD, 5) for k in range(3)), Geo())
        for k in range(3): g += ball(.12, BRL, P(k, X[i]), seg=6)
    g += lathe([(8.95, 0), (8.95, .3), (9.02, .36), (9.2, .36), (9.27, .3), (9.3, .16), (9.45, .14)], BR, 18, 'X') + ball(.3, BRL, (9.7, 0, 0), seg=12) + torus(.3, .05, TEALL, (9.7, 0, 0), (0, 90, 0), 18, 6)
    a.node('body', g); a.save(ao_dist=.5)

# ------------------------------------------------------------------ ice and rock
ROCK = satin('#5a55a6'); ROCKD = satin('#3a3678'); ROCKL = satin('#8780cf')
def crystal_a():
    a = Asset('sp_crystal_a'); b = sculpt(both_of(join(chunk((1.35, 1.25, .5), 14, 2, loc=(0, 0, .15)), chunk((.7, .6, .45), 12, 5, loc=(1.05, -.5, .1)), k=.1), Sdf(lambda p: -p[..., 2], (-9, -9, 0), (9, 9, 9))), ROCK, 420, [(region(lambda p: .42 - p[..., 2] + .06 * np.sin(p[..., 0] * 5) * np.cos(p[..., 1] * 4)), satin('#e9f8ff'))], res=44)
    g = b + cluster(7, .72, 4.7, .52, [ICE, ICE2, ICEG], 11, 32, .26, bev=.05).at((0, 0, .3)) + cluster(3, .22, 1.3, .17, [glow('#8ff0d8', .45), MINT, ICEG], 4, 34, bev=.02).at((1.25, -.65, .4))
    a.node('body', g); a.save(ao_dist=.9, ground=True)
def crystal_b():
    a = Asset('sp_crystal_b'); b = sculpt(both_of(chunk((1.7, 1.2, .5), 16, 8, loc=(0, 0, .12)), Sdf(lambda p: -p[..., 2], (-9, -9, 0), (9, 9, 9))), ROCK, 380, [(region(lambda p: .4 - p[..., 2] + .06 * np.sin(p[..., 0] * 4 + 1)), satin('#e9f8ff'))], res=44)
    M = [ICED, ICE2, ICEG]; g = b
    for i, (x, y, h, r, tx, ty) in enumerate(((-.2, .1, 3.3, .5, 4, -10), (.75, .05, 2.5, .42, -3, 22), (-1.05, -.1, 2.0, .36, 6, -30), (.25, -.6, 1.5, .32, 30, 8), (-.55, -.65, 1.1, .24, 30, -20), (1.25, -.35, 1.2, .24, 18, 38), (.3, .65, 1.7, .32, -24, 6), (-.8, .5, 1.2, .25, -24, -24))): g += gem(h, r, M if i % 3 else [ICE, ICEG, ICEH], 30 + i, 6, .3, .045).at((x, y, .2), (tx, ty, i * 25))
    g += cluster(3, .2, .9, .14, [CORAL, glow('#ff9d86', .4), CORAL], 6, 32, bev=.02).at((1.2, -.75, .2), (14, 10, 0))
    a.node('body', g); a.save(ao_dist=.9, ground=True)
def asteroid(name, seed, r, craters, gems, cols):
    a = Asset(name); s = chunk(r, 18, seed, .06, .22); M = []
    for d, q in craters:
        d, = dirs(d); lo, hi = 0., 3.
        for _ in range(30):
            t = (lo + hi) / 2
            if s((d * t)[None])[0] < 0: lo = t
            else: hi = t
        c = d * lo; s = join(s, tor(q, q * .24).move(c - d * q * .12, [math.degrees(x) for x in Vector(d).to_track_quat('Z', 'Y').to_euler()]), k=q * .3); s = cut(s, ell(q * 1.02, tuple(c + d * q * .42)), q * .3); M += [(ell(q * 1.34, tuple(c)), cols[2]), (ell(q * .9, tuple(c + d * q * .12)), cols[1])]
    g = sculpt(s, cols[0], 740, M, res=84)
    for i, (d, h) in enumerate(gems):
        d, = dirs(d); lo, hi = 0., 3.
        for _ in range(30):
            t = (lo + hi) / 2
            if s((d * t)[None])[0] < 0: lo = t
            else: hi = t
        g += stand(cluster(4, .15 * h / .7, h, .12 * h / .7, cols[3], seed + i, 36, bev=.014 if i == 0 else 0), d, lo - .06)
    a.node('body', g); a.save(ao_dist=.45)
def asteroid_a(): asteroid('sp_asteroid_a', 21, (1.05, .85, .8), [((-70, 20), .36), ((48, -28), .3), ((140, 25), .38), ((-140, -35), .26)], [((-28, 38), .5)], (ROCK, INDD, ROCKL, [MINT, glow('#8ff0d8', .4), TEALL]))
def asteroid_b(): asteroid('sp_asteroid_b', 34, (.85, .85, .82), [((-125, -10), .24)], [((-60, 35), .75), ((40, 10), .6), ((150, -20), .7)], (satin('#46509e'), INDD, satin('#7f93d6'), [ICE, ICE2, ICEG]))
def asteroid_c(): asteroid('sp_asteroid_c', 47, (1.0, .7, .62), [((-95, 5), .26), ((60, 20), .28)], [((-30, 30), .5), ((170, 35), .45)], (satin('#2f7f95'), satin('#17465e'), satin('#6fc7c4'), [CORAL, glow('#ffa58c', .4), CORAL]))

# ------------------------------------------------------------------ things people built
def lantern():
    a = Asset('sp_lantern'); g = lathe([(0, .46), (.1, .46), (.14, .42), (.14, .34), (.2, .3), (.3, .26), (.36, .13), (.5, .085)], [IND, BR, BRL], 8, bands=[0, 1, 1, 0, 0, 1, 1], sharp=25, caps=False)
    g += lathe([(.48, .085), (1.55, .06)], BR, 10, caps=False) + lathe([(.98, .06), (1.0, .1), (1.08, .1), (1.1, .06)], BRL, 10, caps=False) + lathe([(1.5, .06), (1.54, .13), (1.6, .15), (1.63, .07), (1.7, .05)], BRL, 12, caps=False)
    c = (0, 0, 2.24); g += star3(.46, .235, .17, GOLD).at(c)
    g += torus(.57, .042, BR, c, (90, 0, 0), 30, 8) + torus(.57, .03, BRD, c, (90, 0, 90), 26, 6) + lathe([(2.78, .05), (2.82, .1), (2.86, .1), (2.9, .04), (2.98, .03), (3.0, 0)], BRL, 10, caps=False)
    for i in range(5): t = math.radians(90 + 72 * i); g += rod((.42 * math.cos(t), 0, 2.24 + .42 * math.sin(t)), (.56 * math.cos(t), 0, 2.24 + .56 * math.sin(t)), .022, BR, 5)
    g += tube([(.06, 0, 1.25), (.3, 0, 1.22), (.42, 0, 1.38), (.3, 0, 1.48), (.24, 0, 1.4)], [.03, .028, .026, .024, .03], BR, 6, 4).both() + ball(.055, TEALL, (0, -.1, 1.04), seg=8)
    a.node('body', g); a.save(ground=True)
def telescope():
    a = Asset('sp_telescope'); top = (0, .1, 4.3); g = Geo()
    for i in range(3):
        t = math.radians(-90 + 120 * i + 60); c, s = math.cos(t), math.sin(t); f = (2.35 * c, 2.35 * s + .1, 0); k = (.32 * c, .32 * s + .1, 3.9); m = [k[j] + (f[j] - k[j]) * .55 for j in range(3)]
        g += rod(k, m, .17, IND, 8) + rod([m[j] * .97 + k[j] * .03 for j in range(3)], [f[j] + (.14 if j == 2 else 0) for j in range(3)], .115, BR, 8) + lathe([(-.18, .13), (-.16, .22), (.16, .22), (.18, .13)], BRL, 12).at(m, (0, 0, 0)) + lathe([(0, .3), (.1, .3), (.2, .16), (.22, 0)], BRD, 12, caps=False).at((f[0], f[1], 0)) + rod((0, .1, 1.75), m, .045, BRL, 6)
    g += lathe([(1.6, .0), (1.6, .16), (1.68, .2), (1.82, .2), (1.9, .16), (1.9, 0)], BR, 14, loc=(0, .1, 0)) + lathe([(3.62, .3), (3.7, .5), (3.98, .5), (4.08, .4), (4.2, .24), (4.6, .22)], BR, 20, loc=(0, .1, 0))
    t = lathe([(-3.1, 0), (-3.1, .2), (-3.05, .26), (-2.75, .26), (-2.7, .2), (-2.45, .2), (-2.45, .36), (-2.38, .42), (-2.2, .42), (-2.12, .36), (-1.0, .4), (-1.0, .52), (-.92, .57), (-.72, .57), (-.64, .52), (1.35, .62), (1.35, .74), (1.44, .8), (1.7, .8), (1.78, .74), (3.0, .84), (3.0, .96), (3.1, 1.03), (3.45, 1.03), (3.55, .96), (3.55, .86), (3.3, .84)], [BR, TEAL, BRL, IND], 24, bands=[3, 3, 3, 3, 3, 0] + [2] * 5 + [0] + [2] * 5 + [1] + [2] * 5 + [0] + [2] * 7, caps=False)
    t += lathe([(3.3, .86), (3.42, .5), (3.47, 0)], ICEG, 24, sharp=180, caps=False) + tube([(0, .75, -1.7), (0, .75, .6)], .11, BR, 8, 1) + tube([(0, .75, -2.0), (0, .75, -1.7)], .15, IND, 8, 1) + tube([(0, .75, .6), (0, .75, .85)], .16, BRL, 8, 1)
    for z in (-1.0, .3): t += rod((0, .4, z), (0, .75, z), .06, BRL, 6)
    g += t.at((0, .1, 5.0), (52, 0, 0)) + lathe([(-.78, .3), (-.7, .36), (.7, .36), (.78, .3)], BR, 18, 'X').at((0, .1, 5.0))
    g += box((.16, .55, 1.0), BR, (.7, .1, 4.75), bevel=.05).both() + box((1.5, .5, .2), BR, (0, .1, 4.3), bevel=.05)
    gr = gear(12, .62, .16, BRL, BR, CORAL, 4, detail=0, bev=.02).at(rot=(0, 90, 0)); g += gr.at((.9, .1, 5.0)).both() + gear(9, .3, .14, BRD, BR, MINT, 3, detail=0, bev=.015).at(rot=(0, 90, 20)).at((.9, .1, 4.18))
    a.node('body', g); a.save(ao_dist=.7, ground=True)
def observatory():
    a = Asset('sp_observatory'); Z = 4.4; SNOW = satin('#e4f4ff')
    s = join(chunk((4.15, 3.7, 1.35), 20, 3, .05, .14, (0, 0, 3.7)), chunk((2.7, 2.5, 1.7), 16, 9, .05, .2, (.3, .1, 2.4)), chunk((1.3, 1.2, 1.6), 12, 4, .05, .2, (.1, 0, 1.55)), k=.35); s = both_of(s, Sdf(lambda p: p[..., 2] - Z - .06 * np.sin(p[..., 0] * 1.3) * np.cos(p[..., 1]), (-9, -9, -9), (9, 9, Z + .1)))
    g = sculpt(s, ROCK, 1050, [(region(lambda p: waves(6, 1.0)(p) + .6), ROCKD), (region(lambda p: Z - .5 - p[..., 2] + .2 * np.sin(7 * np.arctan2(p[..., 1], p[..., 0])) + .1 * np.sin(12 * np.arctan2(p[..., 1], p[..., 0]))), SNOW)], res=76)
    c = (.45, .35, Z); W = Mat('#fff2dc', .6); H = Geo()
    H += lathe([(-.1, 2.35), (.3, 2.35), (.36, 2.22), (2.3, 2.12), (2.3, 2.34), (2.38, 2.4), (2.58, 2.4), (2.66, 2.3)], [INDL, W, BR], 32, bands=[0, 0, 1, 2, 2, 2, 2], caps=False)
    R = 2.24; H += lathe([(2.62 + R * math.sin(t), R * math.cos(t) if t < 1.57 else 0) for t in np.linspace(0, pi / 2, 9)], IND, 32, sharp=180, caps=False)
    def on(az, el, r): az, el = math.radians(az), math.radians(el); return Vector((r * math.cos(el) * math.sin(az), -r * math.cos(el) * math.cos(az), 2.62 + r * math.sin(el)))
    for az in (45, 90, 135, 180, 225, 270, 315): H += tube([on(az, e, R + .01) for e in np.linspace(2, 80, 6)], .05, BR, 5, 1, caps=False)
    w = .42; e = np.linspace(.08, 1.75, 9); r = R + .1; v = [(x, -math.sqrt(r * r - w * w) * math.cos(t), 2.62 + math.sqrt(r * r - w * w) * math.sin(t)) for t in e for x in (-w, w)]; H += from_poly(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], Mat('#ffc933', .6, 0, .35), sharp=180)
    H += tube([(w, -math.sqrt(r * r - w * w) * math.cos(t), 2.62 + math.sqrt(r * r - w * w) * math.sin(t)) for t in e], .07, BRL, 6, 1).both()
    H += lathe([(1.5, .36), (2.7, .36), (2.7, .44), (2.95, .44), (3.0, .4), (3.0, .34), (2.9, .32)], [TEAL, BRL], 18, bands=[0, 1, 1, 1, 1, 1], caps=False).at((0, 0, 2.62), (48, 0, 0)) + lathe([(2.88, .34), (2.94, 0)], ICEG, 16, sharp=180, caps=False).at((0, 0, 2.62), (48, 0, 0))
    H += lathe([(0, .16), (.1, .16), (.14, .08), (.45, .05), (.5, .1), (.58, .1), (.63, 0)], BRL, 10, caps=False).at((0, .35, 2.62 + R - .06), (-9, 0, 0))
    def window(az, z, q):
        k = torus(q, .06, BR, (0, 0, 0), (90, 0, 0), 12, 5) + lathe([(-.02, q), (.04, q * .8), (.05, 0)], glow('#ffc92e', .4), 14, caps=False).at(rot=(90, 0, 0)) + box((2 * q, .05, .05), BR, (0, -.05, 0), bevel=0) + box((.05, .05, 2 * q), BR, (0, -.05, 0), bevel=0); return k.at((0, -2.16, z)).at(rot=(0, 0, az))
    for az in (42, 100, 180, 225, -100): H += window(az, 1.35, .42)
    door = [(-.42, 0), (.42, 0), (.42, .95)] + [(.42 * math.cos(t), .95 + .42 * math.sin(t)) for t in np.linspace(0, pi, 9)][1:-1] + [(-.42, .95)]
    D = extrude(door, .16, CORAL, .02, 1).at((0, -2.24, .3), (90, 0, 0)) + tube([(x * 1.12, -2.28, .3 + z * 1.06) for x, z in door[1:] + door[:1]], .075, BR, 6, 1) + ball(.06, BRL, (.26, -2.36, .85), seg=8) + lathe([(0, .16), (.03, .13), (.03, 0)], glow('#ffc92e', .4), 10).at((0, -2.31, 1.22), (90, 0, 0))
    D += box((1.3, .6, .22), INDL, (0, -2.55, .16), bevel=.04, seg=1) + box((1.6, .6, .16), INDL, (0, -2.95, .05), bevel=.04, seg=1); H += D.at(rot=(0, 0, -14))
    g += H.at(c)
    A = lathe([(-.1, .95), (1.5, .9), (1.42, 1.18), (1.5, 1.2), (2.7, .06), (2.7, 0)], [W, CORAL], 20, bands=[0, 1, 1, 1, 1], caps=False) + lathe([(2.62, .1), (2.75, .13), (2.88, 0)], BRL, 10, caps=False) + window(0, .85, .28).at((0, 2.16 - .92, 0)).at(rot=(0, 0, -30)); g += A.at((-2.35, -.35, Z), scale=1.0)
    g += box((.42, .42, 1.3), INDL, (-1.65, .55, Z + 2.35), bevel=.05, seg=1) + box((.56, .56, .18), BR, (-1.65, .55, Z + 3.05), bevel=.04, seg=1)
    g += cluster(4, .3, 1.5, .2, [ICE, ICE2, ICEG], 5, 32, bev=.02).at((3.2, -1.3, Z - .15)) + cluster(3, .2, .9, .14, [MINT, glow('#8ff0d8', .5), MINT], 9, 32, bev=.02).at((-3.3, .9, Z - .15))
    for i, (x, y, z, h, tx, ty) in enumerate(((1.9, -.9, 1.7, 1.5, 150, 25), (-1.6, -.9, 1.9, 1.7, 150, -28), (.2, 1.5, 1.6, 1.4, 215, 0), (2.35, .5, 1.9, 1.7, 180, 48))): g += gem(h, .26, [ICE2, ICED, ICEG], 50 + i, 6, .4, .025).at((x, y, z), (tx, ty, 0))
    lo = g.bounds()[0][2]; a.node('body', g.at((0, 0, -lo))); a.save(ao_dist=.9)
def arch():
    a = Asset('sp_arch'); g = Geo()
    p = box((2.7, 2.7, .7), IND, (0, 0, .35), bevel=.12, seg=1) + box((2.3, 2.3, .4), BR, (0, 0, .88), bevel=.08, seg=1) + lathe([(1.05, .98), (1.3, .98), (1.7, .72)], BRL, 12, caps=False)
    p += lathe([(1.5, .52), (7.1, .52)], [glow('#4fcdf5', .4), glow('#8debff', .4)], 6, sharp=20, caps=False) + ring_of(6, lambda i: rod((.74, 0, 1.4), (.74, 0, 7.1), .09, BR, 5), off=30)
    for z in (3.2, 5.2): p += band(.62, .92, .3, BRL if z < 4 else TEALL, 14, 0).at((0, 0, z))
    p += lathe([(6.9, .72), (7.3, 1.05), (7.7, 1.1)], BRL, 10, caps=False) + box((2.7, 2.5, .5), IND, (0, 0, 7.95), bevel=.1, seg=1) + box((2.3, 2.1, .5), BR, (0, 0, 8.4), bevel=.08, seg=1)
    p += gear(10, 1.42, .4, BR, BRL, ICEG, 3, detail=0, bev=.04, back=False).at((0, -.95, 9.6), (90, 0, 0)) + box((.9, 1.2, 2.2), INDL, (0, .0, 9.5), bevel=.1, seg=1) + lathe([(10.5, .55), (10.7, .6), (11.2, .16), (11.5, .12)], BR, 12, caps=False) + star3(.7, .35, .22, GOLD, bev=0).at((0, 0, 12.0))
    g += p.at((12.15, 0, 0)).both()
    lowc = lambda x: 9.0 - .4 * (x / 11) ** 2; upc = lambda x: 11.9 - 2.0 * (x / 11) ** 2; X = np.linspace(-11.2, 11.2, 9)
    for y in (-.45, .75): g += tube([(x, y, lowc(x)) for x in X], .17, BR, 5, 1) + tube([(x, y, upc(x)) for x in X], .17, BR, 5, 1)
    for i in range(8): x0, x1 = X[i], X[i + 1]; g += rod((x0, .15, lowc(x0) if i % 2 else upc(x0)), (x1, .15, upc(x1) if i % 2 else lowc(x1)), .1, BRL, 5)
    for x in X[1:-1:2]: g += rod((x, -.45, lowc(x)), (x, .75, lowc(x)), .1, BRD, 5) + rod((x, -.45, upc(x)), (x, .75, upc(x)), .1, BRD, 5)
    for x, z, R, n, m, off, j in ((6.35, 10.55, 1.4, 12, TEALL, 0, CORAL), (8.72, 10.05, 1.05, 9, CORAL, 14, MINT)): k = gear(n, R, .34, m, BRL, j, 4, detail=0, bev=0, back=False).at(rot=(0, 0, off)); g += k.at((x, -.85, z), (90, 0, 0)) + k.at((-x, -.85, z), (90, 0, 0))
    g += box((9.0, .3, 1.8), PANEL, (0, -1.15, 10.2), bevel=0) + box((9.6, .3, 2.4), BR, (0, -.95, 10.2), bevel=.1, seg=1)
    for z in (9.18, 11.22): g += box((9.5, .3, .2), BRL, (0, -1.22, z), bevel=.06, seg=1)
    g += box((.2, .3, 2.2), BRL, (4.62, -1.22, 10.2), bevel=.06, seg=1).both()
    face = lathe([(0, 2.55), (.12, 2.55), (.05, 2.25), (.05, 0)], [BRL, INDL], 20, bands=[0, 0, 1], caps=False) + ring_of(12, lambda i: box((.14, .34, .06), ICEH, (0, 2.02, .07), bevel=0))
    g += extrude(gear_outline(16, 3.35, 2.9), .4, BR, .05, 1).at((0, .15, 12.7), (90, 0, 0)) + face.at((0, -.06, 12.7), (90, 0, 0)) + face.at((0, .36, 12.7), (90, 0, 180))
    g += star3(1.85, .95, .5, GOLD).at((0, -.45, 13.2)) + star3(1.85, .95, .5, GOLD).at((0, .75, 13.2))
    a.node('body', g); clear_check(a, 21, 8); a.save(ao_dist=1.0, ground=True)

if __name__ == '__main__':
    ALL = dict(planet_a=planet_a, planet_b=planet_b, planet_c=planet_c, planet_d=planet_d, sun=sun, gear_big=gear_big, gear_small=gear_small, arm=arm, crystal_a=crystal_a, crystal_b=crystal_b,
        asteroid_a=asteroid_a, asteroid_b=asteroid_b, asteroid_c=asteroid_c, lantern=lantern, telescope=telescope, observatory=observatory, arch=arch)
    for n, f in ALL.items():
        if want(n) or want('sp_' + n): f()
    if len(sys.argv) < 2: write_blend('props_space', 1.2)
