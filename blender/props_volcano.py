"""Scenery for Mount Grumble: a race through a sleepy, grumbling volcano. Everything stands on z=0 except the stalactite, which hangs from its origin."""
from kit import *
from props_space import sculpt, rng, chunk, waves, lumpy, region, gem, cluster, smax, dirs, rod, clear_check, drop_to, star3

# ------------------------------------------------------------------ palette
B1 = satin('#5b4c6b'); B2 = satin('#6d5b80'); B3 = satin('#463a56'); BT = satin('#8a76a0'); BD = satin('#332a42'); ASH = satin('#a596b5')
LAVA = Mat('#ff8100', .55, 0, .3); HOT = Mat('#ffc400', .5, 0, .45); RED = Mat('#f0430f', .55, 0, .25); PALE = Mat('#fff07a', .5, 0, .55)
TEAL = satin('#1fa6a0'); TEALL = satin('#58d6c6'); TQ = Mat('#22d3cf', .16, 0, .18); TQL = Mat('#8ff5e6', .16, 0, .35); TQD = Mat('#0f93a3', .18, 0, .1)
WOOD = satin('#8a5a3c'); WOODD = satin('#5f3b2c'); ROPE = satin('#d9b074'); BONE = satin('#f3e4c4'); BONED = satin('#d8bf95'); PANEL = Mat('#221a2e', .5)
ground = Sdf(lambda p: -p[..., 2], (-60, -60, 0), (60, 60, 60))

# ------------------------------------------------------------------ helpers
def prism(h, r, side, top, bev=.06, tilt=(0, 0), n=6):
    """Hexagonal column with an open bottom and a slightly tilted lid."""
    v = [(r * math.cos(2 * pi * i / n), r * math.sin(2 * pi * i / n), 0) for i in range(n)]; v += [(x, y, h * .45) for x, y, _ in v] + [(x, y, h + tilt[0] * x + tilt[1] * y) for x, y, _ in v]
    return from_poly(v, [(j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i) for j in (0, n) for i in range(n)] + [tuple(range(2 * n, 3 * n))], [side, top], [0] * 2 * n + [1], bevel=bev, seg=1)
def columns(spots, r, seed, sides=(B1, B2, B3), tops=(BT,), joint=.7, bev=.07):
    """Basalt columns. spots: (x, y, height, lid material or None). Tall ones are stacked from drums that sit slightly askew."""
    g = rng(seed); G = Geo()
    for k, (x, y, h, lid) in enumerate(spots):
        m = sides[int(g.integers(0, len(sides)))]; t = lid or tops[k % len(tops)]; c = h * g.uniform(.42, .68) if h > 2.6 and g.uniform() < joint else 0
        if c: G += prism(c, r * 1.0, m, BD, bev).at((x, y, 0)); a = g.uniform(-1, 1, 3); G += prism(h - c, r * .97, sides[int(g.integers(0, len(sides)))], t, bev, g.uniform(-.14, .14, 2)).at((x + .07 * a[0], y + .07 * a[1], c + .02), (0, 0, 5 * a[2]))
        else: G += prism(h, r, m, t, bev, g.uniform(-.14, .14, 2)).at((x, y, 0))
    return G
def hexes(d, n): return [(d * (i + j * .5), d * j * 3 ** .5 / 2) for i in range(-n, n + 1) for j in range(-n, n + 1) if abs(i + j) <= n]
def cracks(seeds, w, mats, base):
    """Marks for glowing veins along the borders of Voronoi cells. The cell borders are cut into the mesh first, so thin veins never break up."""
    S = np.array(seeds, float); D = lambda p: np.linalg.norm(p[..., None, :] - S, axis=-1); gap = lambda p: (lambda q: q[..., 1] - q[..., 0])(np.sort(D(p), -1)[..., :2])
    def cell(i): return region(lambda p: (lambda d: d[..., i] - np.delete(d, i, -1).min(-1))(D(p)))
    return [(cell(i), base) for i in range(len(S))] + [(region(lambda p, q=q: gap(p) - q), m) for q, m in zip(w, mats)], gap
def shard(r, h, seed=0, n=7, k=.12, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Jagged pyramid of rock."""
    g = rng(seed); a = 2 * pi * (np.arange(n) + g.uniform(-.25, .25, n)) / n; rr = r * g.uniform(.72, 1.12, n); hh = h * g.uniform(.95, 1.35, n); N = np.stack([np.cos(a), np.sin(a), rr / hh], 1); L = np.linalg.norm(N, axis=1); N /= L[:, None]; o = rr / L
    N = np.vstack([N, [[.25, -.1, .96]]]); o = np.append(o, h * .95)
    return Sdf(lambda p: smax(p @ N.T - o, k), (-r * 1.8, -r * 1.8, -.5), (r * 1.8, r * 1.8, h * 1.02)).move(loc, rot)
def flame(h, r, seed=0, tris=420):
    """Cartoon flame standing on its origin: hot at the bottom, orange at the tips."""
    s = join(path([(0, 0, r * .8), (.1 * r, 0, h * .45), (-.35 * r, 0, h * .72), (.05 * r, 0, h * .97)], [r * .8, r * .72, r * .36, r * .04]), path([(r * .5, 0, r * .8), (r * .85, .05, h * .45), (r * .7, .05, h * .66)], [r * .42, r * .3, r * .04]), path([(-r * .5, .05, r * .8), (-r * .95, 0, h * .36), (-r * .85, 0, h * .55)], [r * .42, r * .27, r * .04]), k=r * .3)
    wob = lambda p: .06 * h * np.sin(p[..., 0] / r * 5 + seed) + .05 * h * np.sin(p[..., 1] / r * 6)
    return sculpt(s, LAVA, tris, [(region(lambda p: p[..., 2] - h * .5 - wob(p)), HOT), (region(lambda p: p[..., 2] - h * .27 - wob(p) * .8), PALE)], res=44)
def decal(s, c, r, mat, n=10, lift=.014):
    """Round painted spot lying on the solid s near the point c."""
    nr = lambda p: (lambda G: G / (np.linalg.norm(G, axis=-1, keepdims=True) + 1e-12))(np.stack([s(p + np.eye(3)[i] * 1e-3) - s(p - np.eye(3)[i] * 1e-3) for i in range(3)], -1))
    def on(p):
        for _ in range(6): p = p - nr(p) * s(p)[:, None]
        return p
    o = on(np.array([c], float)); m = nr(o)[0]; u = np.cross(m, [.3, .2, .93]); u /= np.linalg.norm(u); v = np.cross(m, u); t = 2 * pi * np.arange(n) / n; q = np.vstack([o, on(o + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v))]); N = nr(q); q = q + N * lift
    F = np.array([(0, i + 1, (i + 1) % n + 1) for i in range(n)]); return Geo(q[F], N[F], [mat] * n)
def chain(a, b, sag, n, R=.3, mat=BT):
    a, b = Vector(a), Vector(b); G = Geo(); P = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for i in range(n):
        d = P[i + 1] - P[i]; c = (P[i] + P[i + 1]) / 2; q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); G += torus(R * .62, R * .2, mat, seg=7, seg2=4).at(scale=(d.length * .5 / (R * .62) + .12, 1, 1)).at(rot=(90 * (i % 2) + 20, 0, 0)).xf(Matrix.Translation(c) @ q)
    return G

# ------------------------------------------------------------------ rocks
def basalt_a():
    a = Asset('vo_basalt_a'); g = rng(3); S = []
    for x, y in hexes(1.24, 2): d = math.hypot(x + .3, y - .5); S.append((x, y, max(.8, 8.3 - 2.15 * d + g.uniform(-.7, .9)), None if g.uniform() > .25 else TEAL))
    a.node('body', columns(S, .715, 5, joint=.3)); a.save(.75, 1.6, ground=True)
def basalt_b():
    a = Asset('vo_basalt_b'); S = []; H = {0: 4.4, 1: 3.7, 2: 2.6}; g = rng(8)
    for x, y in hexes(1.3, 2):
        if abs(y) > 1.3: continue
        d = abs(x - .4) / 1.3; h = max(.7, 5.6 - 1.25 * d - (1.4 if y < -.5 else 0) + g.uniform(-.5, .6)); S.append((x, y, h, LAVA if (y < -.5 and abs(x - .65) < .7) or (y > -.5 and abs(x + 1.3) < .1) else None))
    b = columns(S, .75, 12); b += cluster(4, .3, 1.5, .2, [TQ, TQL, TQD], 3, 30, bev=.02).at((-1.9, -2.15, 0)); a.node('body', b); a.save(.75, 1.4, ground=True)
def basalt_c():
    a = Asset('vo_basalt_c'); g = rng(21); b = Geo()
    for x, y in hexes(1.2, 2):
        d = math.hypot(x, y); 
        if d > 2.2: continue
        h = 6.6 - 1.5 * d + g.uniform(-.8, .6); b += columns([(0, 0, max(1.2, h), TEALL if g.uniform() < .2 else None)], .69, int(g.integers(0, 999)), joint=.5).at((x, y, .05), (-y * 6, x * 6, 0))
    b += sculpt(both_of(join(chunk((3.3, 3.2, .6), 18, 5, .05, .12, (0, 0, .15)), chunk((.8, .7, .6), 12, 7, loc=(2.6, -1.7, .2)), k=.1), ground), B3, 300, res=50); a.node('body', b); a.save(.75, 1.5, ground=True)
def rock_a():
    a = Asset('vo_rock_a'); s = both_of(join(chunk((1.5, 1.35, 1.25), 20, 4, .09, .16, (0, 0, 1.0)), chunk((.75, .7, .6), 14, 9, .06, .16, (1.45, -.7, .35)), k=.12), ground)
    a.node('body', sculpt(s, B2, 760, [(region(lambda p: np.abs(p[..., 2] - 1.0 - .16 * np.sin(p[..., 0] * 2.2 + p[..., 1] * 1.5)) - .13), TEAL), (region(lambda p: 1.55 - p[..., 2] + .22 * np.sin(p[..., 0] * 3) * np.cos(p[..., 1] * 2.4)), BT), (region(lambda p: p[..., 2] - .32 - .12 * np.sin(p[..., 0] * 4 + p[..., 1] * 3)), B3)], res=64)); a.save(ao_dist=1., ground=True)
def rock_b():
    """The one with glowing cracks."""
    a = Asset('vo_rock_b'); g = rng(5); sd = [np.array([1.6 * math.cos(t), 1.6 * math.sin(t), z]) for t, z in zip(np.arange(8) * 2.4 + g.uniform(-.3, .3, 8), np.linspace(.2, 3.1, 8))]
    M, gap = cracks(sd, (.2, .085), (LAVA, HOT), B1); c = chunk((1.75, 1.6, 1.6), 22, 14, .12, .13, (0, 0, 1.35)); s = both_of(Sdf(lambda p: c(p) + .11 * np.exp(-(gap(p) / .2) ** 2), c.lo, c.hi), ground)
    a.node('body', sculpt(s, B1, 460, M, res=72)); a.save(ao_dist=1.1, ground=True)
def rock_c():
    a = Asset('vo_rock_c'); s = both_of(join(chunk((1.9, 1.1, .85), 20, 23, .08, .16, (0, .1, .6)), chunk((.95, .85, .8), 16, 31, .07, .16, (-.55, .1, 1.45)), chunk((.6, .55, .5), 12, 2, .06, .16, (1.5, -.85, .3)), k=.08), ground)
    b = sculpt(s, B3, 760, [(region(lambda p: waves(4, 1.6)(p) + .7), B1), (region(lambda p: 1.75 - p[..., 2] + .15 * np.sin(p[..., 0] * 5)), TEAL)], res=64); b += cluster(4, .24, 1.1, .16, [TQ, TQL, TQD], 6, 34, bev=.016).at((.62, -.55, .95), (14, 14, 0)); a.node('body', b); a.save(ao_dist=1., ground=True)
def stalactite():
    a = Asset('vo_stalactite'); L = [(0, 0, 6, .95), (1.25, .3, 4.2, .68), (-1.15, .35, 3.5, .66), (.45, -1.0, 2.9, .55), (-.7, -.85, 2.1, .45), (.3, 1.1, 2.5, .5), (1.9, -.55, 1.6, .4), (-1.9, -.3, 1.5, .38)]
    s = join(*[path([(x, y, 0), (x * .96, y * .96, -h * .5), (x * .93, y * .93, -h + .06)], [r, r * .5, .05]) for x, y, h, r in L], ell((2.3, 1.7, .5)), k=.3); f = lambda p: s(p) + .055 * np.sin(p[..., 2] * 6.5 + p[..., 0] * 1.5) * np.clip(-p[..., 2], 0, 1)
    s2 = both_of(Sdf(f, s.lo, s.hi), Sdf(lambda p: p[..., 2], (-9, -9, -9), (9, 9, 0)))
    g = sculpt(s2, B1, 1100, [(region(lambda p: p[..., 2] + .75 + .2 * np.sin(p[..., 0] * 3 + p[..., 1] * 2)), B2), (region(lambda p: p[..., 2] + 2.3 + .25 * np.sin(p[..., 0] * 3)), BT)], res=100)
    for (x, y, h, r), m in zip(L[:4], ((LAVA, HOT), (TQ, TQL), (LAVA, HOT), (TQ, TQL))): k = 1.7 if h > 5 else 1.4; g += lathe([(.0, 0), (.06, .09), (.2, .125), (.34, .1), (.62, .055), (.85, 0)], list(m), 10, bands=[1, 1, 1, 0, 0], sharp=180).at((x * .93, y * .93, -h - .12), scale=(k, k, k * .8))
    lo = g.bounds()[0][2]; a.node('body', g.at(scale=(1, 1, 6 / -lo))); a.save(ao_dist=1.1)
def spire():
    a = Asset('vo_spire'); P = [(3.4, 22.5, 0, 0, 1, (0, 2, 0)), (2.8, 16.5, 1.7, .5, 2, (0, 5, 0)), (2.7, 13, -1.8, .7, 3, (2, -6, 0)), (2.2, 10, .7, -1.9, 4, (7, 3, 0)), (2.0, 8, -1.9, -1.7, 5, (7, -8, 0)), (2.3, 7, 3.2, -.9, 6, (1, -2, 0)), (2.3, 5.5, -3.5, .2, 7, (0, 3, 0)), (2.3, 9, .8, 2.4, 8, (2, 2, 0)), (1.9, 3.6, 2.4, -2.9, 9, (-4, 0, 0)), (1.7, 2.8, -4.4, -1.7, 10, (0, 4, 0)), (1.8, 3.2, 4.6, .9, 11, (0, -4, 0)), (1.9, 4.4, -2.4, 2.6, 12, (3, 3, 0))]
    s = join(*[shard(r, h, sd, loc=(x, y, 0), rot=rt) for r, h, x, y, sd, rt in P], k=.25); s = both_of(lumpy(s, .1, 1.1, 4), ground)
    zig = lambda z: .15 + .55 * np.sin(z * 1.15) + .3 * np.sin(z * 2.7 + 1); w = lambda z: .2 + .42 * np.clip((13 - z) / 13, 0, 1)
    fr = lambda p: np.maximum(p[..., 1] - .9, p[..., 2] - 14.5)
    M = [(region(lambda p: waves(3, .45)(p) + .55), B2), (region(lambda p: 13.5 - p[..., 2] + 1.2 * np.sin(p[..., 0] * 1.7 + p[..., 1])), BT), (region(lambda p: np.abs(p[..., 2] - 5.6 - .5 * np.sin(p[..., 0] * .9 + p[..., 1] * .7)) - .42), TEAL), (region(lambda p: p[..., 2] - 1.4 - .5 * np.sin(p[..., 0] * 1.3 + p[..., 1] * 1.7)), B3)]
    g = sculpt(s, B1, 2300, M, res=130)
    pts = [(zig(z), z) for z in np.linspace(14, .15, 34)]; q = [(x, drop_to(s, x, z, -9.) - .02, z) for x, z in pts]; g += tube(q, [.06] + [w(z) for _, z in pts[1:]], LAVA, 7, 1, flat=.5) + tube([(x, y - .28 * w(z), z) for x, y, z in q[4:]], [.03] + [w(z) * .5 for _, _, z in q[5:]], HOT, 6, 1, flat=.5)
    g += cluster(4, .55, 2.6, .34, [TQ, TQL, TQD], 9, 32, bev=.03).at((-2.7, -3.7, 0)) + cluster(3, .4, 1.7, .25, [TQ, TQL, TQD], 4, 32, bev=.02).at((4.4, -3.0, 0)); a.node('body', g); a.save(ao_dist=2.2, ground=True)
def vent():
    a = Asset('vo_vent'); g = rng(6); st = [chunk((.42 * g.uniform(.85, 1.15), .36, .34 * g.uniform(.8, 1.1)), 12, 40 + i, .04, .16, (1.5 * math.cos(2 * pi * i / 11), 1.5 * math.sin(2 * pi * i / 11), .12 + .05 * (i % 2)), (0, 0, 360 * i / 11 + 90)) for i in range(11)]
    s = join(*st, Sdf(lambda p: np.hypot(np.hypot(p[..., 0], p[..., 1]) - 1.5, p[..., 2] * 1.6) - .38, (-1.95, -1.95, -.3), (1.95, 1.95, .3)), k=.08); s = both_of(s, ground); R = lambda p: np.hypot(p[..., 0], p[..., 1])
    b = sculpt(s, B1, 900, [(region(lambda p: waves(4, 2.5)(p) + .5), B2), (region(lambda p: R(p) - 1.42 - .07 * np.sin(7 * np.arctan2(p[..., 1], p[..., 0]))), TEALL), (region(lambda p: R(p) - 1.24 - .05 * np.sin(5 * np.arctan2(p[..., 1], p[..., 0]) + 1)), LAVA)], res=84)
    b += lathe([(.1, 1.3), (.12, .8), (.1, .45), (.04, 0)], [LAVA, HOT, PALE], 24, bands=[0, 1, 2], sharp=180, caps=False).at(rot=(0, 0, 0)); lo, hi = b.bounds(); b = b.at(scale=(2 / hi[0], 2 / hi[0], .5 / hi[2])); a.node('body', flip_up(b)); a.save(ao_dist=.5, ground=True)
def flip_up(g):
    """Turn round any triangle that lies flat and faces down (open discs)."""
    n = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0]); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12); k = (n[:, 2] < -.9) & (g.P[:, :, 2].min(1) > .02); P = g.P.copy(); N = g.N.copy(); P[k] = P[k][:, ::-1]; N[k] = -N[k][:, ::-1]; return Geo(P, N, g.M)
def crystal():
    a = Asset('vo_crystal'); b = sculpt(both_of(join(chunk((.95, .85, .38), 14, 6, loc=(0, 0, .1)), chunk((.4, .36, .3), 10, 3, loc=(.85, -.45, .08)), k=.06), ground), B1, 300, res=40)
    b += cluster(8, .5, 2.4, .3, [TQ, TQL, TQD], 15, 36, bev=.028).at((0, 0, .15)); a.node('body', b); a.save(ao_dist=.7, ground=True)

# ------------------------------------------------------------------ things that grow, burn and lounge
def torch():
    a = Asset('vo_torch'); g = sculpt(both_of(join(chunk((.44, .42, .3), 14, 3, loc=(0, 0, .14)), chunk((.2, .2, .16), 10, 8, loc=(.38, -.2, .08)), k=.04), ground), B1, 260, res=36)
    g += tube([(0, 0, .3), (.03, 0, .9), (-.02, 0, 1.5), (0, 0, 2.0)], [.12, .095, .1, .11], WOOD, 8, 3, caps=False)
    for z in (.62, 1.62, 1.72): g += torus(.115, .035, ROPE, (.01, 0, z), (6 if z > 1 else 0, 5, 0), 12, 5)
    for i in range(3): t = 2 * pi * i / 3 + .5; g += tube([(.09 * math.cos(t), .09 * math.sin(t), 1.55), (.3 * math.cos(t), .3 * math.sin(t), 1.9), (.36 * math.cos(t), .36 * math.sin(t), 2.32)], [.045, .05, .03], WOODD, 6, 2)
    g += lathe([(1.9, .12), (1.98, .24), (2.24, .34), (2.3, .34), (2.3, .27), (2.2, .22)], [B2, BT, B3], 8, bands=[0, 0, 0, 1, 2], sharp=25, caps=False) + ball((.25, .25, .1), LAVA, (0, 0, 2.2), seg=10) + box((.1, .06, .2), TQL, (0, -.28, 2.13), (-18, 0, 0), .02, 1)
    a.node('body', g); a.node('flame', flame(.78, .24), (0, 0, 2.2), 'body'); a.save(ao_dist=.5, ground=True)
def tree():
    a = Asset('vo_tree'); g = rng(12); BK = satin('#4b3a4a')
    T = [[(0, 0, 0), (.12, 0, 1.2), (-.12, .05, 2.4), (.15, 0, 3.5)], [(.1, 0, 3.2), (.75, -.1, 3.9), (1.2, -.15, 4.7)], [(0, .02, 2.5), (-.75, -.1, 3.1), (-1.35, -.1, 4.0)], [(.1, 0, 3.4), (-.1, .3, 4.3), (-.15, .35, 5.2)], [(-.05, 0, 1.9), (.6, -.4, 2.45), (1.15, -.65, 3.0)], [(-.05, 0, 2.9), (.05, .7, 3.5), (.1, 1.15, 4.0)]]
    R = [[.42, .27, .23, .17], [.15, .11, .05], [.17, .12, .05], [.15, .1, .05], [.12, .085, .04], [.12, .09, .04]]; roots = [path([(0, 0, .35), (.55 * math.cos(t), .55 * math.sin(t), .08), (.85 * math.cos(t), .85 * math.sin(t), -.02)], [.25, .13, .06]) for t in (.4, 1.7, 2.9, 4.2, 5.3)]
    s = both_of(join(*[path(p, r) for p, r in zip(T, R)], *roots, k=.12), ground); b = sculpt(s, BK, 760, [(region(lambda p: np.where((p[..., 1] < .1) & (p[..., 2] < 2.3), np.abs(p[..., 0] - .06 * np.sin(p[..., 2] * 5) - .02) - .055 * np.clip(2.3 - p[..., 2], 0, 1), 1.)), LAVA)], res=100)
    leaf = lambda m, L: from_poly([(0, 0, 0), (L * .3, 0, L * .45), (0, 0, L), (-L * .3, 0, L * .45), (0, -L * .1, L * .42), (0, L * .1, L * .42)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], m, sharp=60)
    for (c, q, n) in (((1.25, -.15, 4.85), .72, 15), ((-1.4, -.1, 4.15), .74, 15), ((-.15, .3, 5.2), .66, 14), ((1.2, -.68, 3.1), .5, 10), ((.1, 1.2, 4.1), .55, 10)):
        b += sculpt(chunk((q * .8, q * .8, q * .62), 12, int(q * 100), .05, .16, c), RED, 90, res=22)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; t = i * 2.4 + q * 9; d = Vector((math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z * .8 + .12)); u = (d + Vector((0, 0, .55))).normalized(); m = (HOT, LAVA, LAVA, RED)[int(g.integers(0, 4))] if z < .5 else (HOT, PALE, LAVA)[i % 3]
            b += leaf(m, q * g.uniform(.62, .85)).xf(Matrix.Translation(Vector(c) + Vector((d.x, d.y, d.z * .75)) * q * .72) @ u.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z'))
    lo, hi = b.bounds(); a.node('body', b.at(scale=6 / hi[2])); a.save(ao_dist=.9, ground=True)
def salamander():
    a = Asset('vo_salamander'); O = satin('#ff7a45'); BE = satin('#ffe0b0'); SP = Mat('#ffd21f', .4, 0, .45)
    rk = both_of(join(chunk((1.5, .95, .62), 18, 17, .06, .14, (0, .1, .42)), chunk((.5, .45, .34), 12, 5, .05, .16, (-1.25, -.55, .2)), k=.1), ground)
    g = sculpt(rk, B1, 520, [(region(lambda p: .84 - p[..., 2] + .08 * np.sin(p[..., 0] * 5)), B2), (region(lambda p: np.maximum(p[..., 2] - .3 - .1 * np.sin(p[..., 0] * 4), -9)), B3)], res=60)
    top = 1.0; sp = [(.62, .1, top + .22), (.15, .1, top + .3), (-.3, 0, top + .32)]
    body = join(path([(-.62, -.12, top + .27), sp[2], sp[1], sp[0], (1.05, .2, top + .08), (1.38, .02, .78), (1.52, -.35, .5), (1.32, -.72, .3), (.98, -.86, .22)], [.23, .27, .3, .27, .2, .165, .13, .095, .04]), k=.05)
    leg = lambda p, r: path(p, r); L = [leg([(-.42, -.15, top + .2), (-.42, -.62, top + .06), (-.4, -.86, top - .28)], [.13, .11, .1]), leg([(-.7, .05, top + .2), (-1.05, .1, top + .1), (-1.22, -.12, top - .06)], [.12, .1, .09]), leg([(.6, -.02, top + .15), (.72, -.55, top + .1), (.5, -.78, top - .1)], [.16, .13, .1]), leg([(.6, .2, top + .15), (.8, .55, top + .05), (.72, .72, top - .1)], [.15, .12, .1])]
    toes = [ell((.055, .06, .05), (x + dx, y + dy, z)) for x, y, z in ((-.4, -.92, top - .36), (.46, -.86, top - .16)) for dx, dy in ((-.09, .0), (0, -.045), (.09, .0))]
    s = join(body, *L, *toes, k=.07)
    spots = [q for q in ((-.3, -.14, top + .56, .11), (.0, .16, top + .6, .12), (.22, -.12, top + .56, .13), (.52, .12, top + .5, .12), (.72, -.1, top + .36, .1), (1.02, .1, top + .27, .1), (1.38, -.08, .93, .09), (1.6, -.42, .58, .08), (1.32, -.82, .37, .06), (-.02, -.18, top + .3, .1), (.44, -.18, top + .26, .09), (-.48, .1, top + .5, .09), (.14, .42, top + .3, .12), (.55, .4, top + .25, .1), (-.35, .3, top + .3, .1), (-.62, -.3, top + .4, .07), (1.2, .22, top - .02, .09), (.5, -.5, top + .2, .07))]
    g += sculpt(s, O, 1700, res=120) + sum((decal(s, q[:3], q[3], SP) for q in spots), Geo()); a.node('body', g)
    head = join(ell((.46, .4, .3), (0, -.22, .16)), ell((.36, .3, .2), (0, -.5, .1)), ell((.15, .15, .15), (.27, -.3, .4)).sym(0), k=.1)
    lip = lambda p: p[..., 2] - .045 - .35 * np.abs(p[..., 0]) ** 1.6
    h = sculpt(head, O, 800, [(region(lip), BE)], res=64) + sum((decal(head, c, r, SP) for c, r in (((0, -.2, .47), .09), ((.13, -.02, .42), .07), ((-.15, -.03, .41), .08), ((0, -.44, .36), .055), ((.4, -.15, .26), .07), ((-.4, -.15, .26), .07))), Geo())
    mouth = [(x, float(drop_to(head, x, .045 + .35 * abs(x) ** 1.6, -2.)) - .004, .045 + .35 * abs(x) ** 1.6) for x in np.linspace(-.3, .3, 9)]; h += tube(mouth, [.006] + [.016] * 7 + [.006], BD, 5, 1)
    for s_ in (-1, 1):
        h += ball((.125, .07, .135), Mat('#fff3cf', .15, 0, .1), (s_ * .275, -.4, .425), (12, 0, s_ * 12), 12) + ball((.075, .04, .09), Mat('#17151d', .12), (s_ * .268, -.452, .42), (12, 0, s_ * 10), 10) + ball((.024, .012, .028), glow('#ffffff', .5), (s_ * .268 - .022, -.488, .455), seg=6) + ball((.022, .012, .016), BD, (s_ * .075, -.785, .19), seg=6)
        for k, (an, ln) in enumerate(((62, .34), (95, .42), (128, .34))): t = math.radians(an); d = Vector((s_ * math.sin(t), .35, math.cos(t) * .9)); c = Vector((s_ * .4, -.08, .16)); h += tube([c, c + d * ln * .6 + Vector((0, 0, .03)), c + d * ln + Vector((0, 0, .1))], [.06, .055, .025], TEAL, 6, 2) + ball(.05, TEALL, c + d * ln + Vector((0, 0, .1)), seg=7)
    a.node('head', h, (-.7, -.12, top + .3), 'body', (0, 0, -14)); a.save(ao_dist=.5, ground=True)

# ------------------------------------------------------------------ over the road
def ribs():
    a = Asset('vo_ribs'); P = [(.6, 12.6), (4.5, 13.1), (8.8, 12.4), (12.0, 10.1), (13.5, 6.5), (13.5, 3.0), (12.9, -.3)]; r = [1.05, 1.0, .95, 1.0, 1.0, .92, .8]
    arm = lambda s, k=0: path([(s * x, .25 * math.sin(i * 1.3 + k), z) for i, (x, z) in enumerate(P)], r); vt = join(ell((1.5, 1.7, 1.25), (0, 0, 13.0)), ell((1.1, 1.0, .9), (0, -1.35, 13.1)), ell((1.1, 1.0, .9), (0, 1.35, 13.1)), path([(0, .1, 13.8), (0, .5, 15.2), (0, .9, 16.0)], [.62, .42, .28]), path([(1.1, 0, 13.5), (2.3, .3, 14.5)], [.5, .3]), path([(-1.1, 0, 13.5), (-2.3, .3, 14.5)], [.5, .3]), k=.35)
    knob = [ell((1.05, 1.0, .75), (s * x, 0, z), (0, s * t, 0)) for s in (-1, 1) for x, z, t in ((3.0, 12.95, 90), (12.3, 9.75, 45), (13.35, 4.6, 0))]
    s = both_of(lumpy(join(arm(1), arm(-1, 2), vt, *knob, k=.5), .07, .9, 3), ground)
    CR = [(5.6, 12.6, 1.5, 1.2), (-7.4, 12.2, 1.3, .9), (13.2, 7.6, 1.3, .3), (-13.4, 6.6, 1.4, -.35), (-13.6, 2.9, 1.1, .5), (10.7, 11.2, 1.1, .2)]
    M = [(region(lambda p: p[..., 2] - 2.1 - .35 * np.sin(p[..., 0] * 3 + p[..., 1] * 4)), BONED), (region(lambda p: waves(9, .8)(p) + .95), BONED), (region(lambda p: 14.4 - p[..., 2] + .2 * np.sin(p[..., 0] * 4)), satin('#fff6e0'))]
    moss = lambda p: np.minimum(np.linalg.norm((p - np.array([12.2, 0, 11.4])) / [2.0, 1.6, 1.0], axis=-1), np.linalg.norm((p - np.array([-9.2, .2, 13.4])) / [2.6, 1.6, .9], axis=-1)) - 1 + .16 * np.sin(p[..., 0] * 4) + .12 * np.sin(p[..., 1] * 5 + p[..., 2] * 3)
    M += [(region(moss), TEAL), (region(lambda p: moss(p) + .42), TEALL)]
    g = sculpt(s, BONE, 2100, M, res=150)
    for x, z, l, t in CR:
        u = np.linspace(-1, 1, 7); l *= .8; q = [(x + l * k * math.sin(t) + .16 * (-1) ** i * math.cos(t), z + l * k * math.cos(t) - .16 * (-1) ** i * math.sin(t)) for i, k in enumerate(u)]; q = [(a_, drop_to(s, a_, b_, -7.) + .01, b_) for a_, b_ in q]; q = [p for p in q if p[1] < .2]
        if len(q) > 3: g += tube(q, [.01] + [.09] * (len(q) - 2) + [.01], satin('#8b7358'), 5, 1, flat=.6)
    for sx in (-1, 1):
        rk = both_of(join(chunk((1.7, 1.7, 1.0), 16, 5 + sx, .08, .16, (sx * 13.3, 0, .45)), chunk((.95, .9, .75), 14, 11 + sx, .06, .16, (sx * 14.6, -1.1, .4)), k=.1), Sdf(lambda p: np.maximum(-p[..., 2], 11.35 - sx * p[..., 0]), (-20, -20, 0), (20, 20, 20))); g += sculpt(rk, B1, 420, [(region(lambda p: .95 - p[..., 2] + .15 * np.sin(p[..., 0] * 3)), B2)], res=50) + cluster(4, .35, 1.6, .22, [TQ, TQL, TQD], 7 + sx, 30, bev=.02).at((sx * 14.2, -1.5, .1))
    a.node('body', g); clear_check(a, 22, 9); a.save(ao_dist=1.6, ground=True)
def face():
    a = Asset('vo_face'); g = Geo(); W = 11.65; H = 11.9; q = lambda s, *v: join(*v, k=s)
    skull = both_of(rbox((28.4, 8.6, 27), 3.0, (0, .3, 10.2)), Sdf(lambda p: (np.sqrt((p[..., 0] / 17.2) ** 2 + (p[..., 1] / 9) ** 2 + (np.maximum(p[..., 2] - 4, 0) / 20.2) ** 2) - 1) * 9, (-18, -9, -3), (18, 9, 24.3)))
    jowl = [chunk((2.6, 3.0, 3.6), 16, 3 + i, .15, .14, (s * 12.9, -1.6, 2.6)) for i, s in enumerate((-1, 1))]; ears = [chunk((1.5, 1.5, 3.0), 14, 20 + i, .12, .16, (s * 14.2, .6, 15.2), (0, s * 14, 0)) for i, s in enumerate((-1, 1))]
    cheeks = [ell((3.7, 2.6, 2.3), (s * 8.7, -4.0, 13.4)) for s in (-1, 1)]; nose = q(.8, cap((0, -3.9, 19.6), (0, -5.3, 15.6), 1.3, 1.9), ell((2.9, 2.7, 2.35), (0, -6.0, 14.5)), ell((1.5, 1.7, 1.4), (2.5, -5.2, 14.0)), ell((1.5, 1.7, 1.4), (-2.5, -5.2, 14.0)))
    lip = path([(-12.5, -3.9, -1), (-12.55, -3.9, 8.6), (-11.4, -4.1, 11.6), (-8, -4.4, 12.7), (0, -4.6, 13.0), (8, -4.4, 12.7), (11.4, -4.1, 11.6), (12.55, -3.9, 8.6), (12.5, -3.9, -1)], [1.0, 1.05, 1.1, 1.1, 1.0, 1.1, 1.1, 1.05, 1.0]); lip2 = lip.move((0, 8.0, 0))
    s = lumpy(q(.9, skull, *jowl, *ears), .28, .55, 7); s = q(.7, s, *cheeks, nose, lip, lip2); ey = {1: (6.0, 17.3, 1.0), -1: (-6.0, 17.1, .9)}
    for sx, (x, z, k) in ey.items(): s = cut(s, ell((3.1 * k, 2.6, 2.3 * k), (x, -5.3, z)), .4)
    for sx in (-1, 1): s = cut(s, ell((.62, .9, .5), (sx * 1.5, -7.5, 12.95), (30, 0, 0)), .25)
    brow = lambda sx, z, t: q(.45, *[chunk((1.45, 1.5, 1.15), 12, 60 + i + 5 * sx, .1, .14, (sx * (2.5 + 2.15 * i), -4.95 + .22 * i, z + (i - 1.5) * t - .22 * (i - 1.5) ** 2)) for i in range(4)]); s = q(.2, s, brow(1, 20.6, .75), brow(-1, 19.9, .95))
    mouth = rbox((2 * W, 40, 2 * H), 2.0, (0, 0, 0)); s = cut(s, mouth, .35); s = both_of(s, ground)
    browm = region(lambda p: np.minimum(brow(1, 20.6, .75)(p), brow(-1, 19.9, .95)(p)) - .12); inside = region(lambda p: np.maximum(np.abs(p[..., 0]) - W - .3, p[..., 2] - H - .3)); IN = satin('#8f3b46')
    M = [(region(lambda p: waves(5, .33)(p) + .62), B1), (region(lambda p: np.minimum(lip(p), lip2(p)) - .1), BT), (nose.grow(.05), satin('#7d6891')), (region(lambda p: np.minimum(cheeks[0](p), cheeks[1](p)) + .25), satin('#8d6a8c')), (browm, BD), (region(lambda p: np.maximum(waves(11, .5)(p) + .5, 2.5 - p[..., 1])), satin('#3b8f96')), (region(lambda p: p[..., 2] - 1.1 - .4 * np.sin(p[..., 0] * 1.1 + p[..., 1] * 1.4)), B3), (inside, IN)]
    g += sculpt(s, B2, 3200, M, res=150)
    for y in (-1.9, .4, 2.7): hoop = [(-W - .04, y, 0), (-W - .04, y + .2, 5), (-W - .04, y - .1, 9.6), (-W + .55, y, H - .55), (-9.6, y, H + .04), (-3, y + .2, H + .04), (3, y - .2, H + .04), (9.6, y, H + .04), (W - .55, y, H - .55), (W + .04, y - .1, 9.6), (W + .04, y + .2, 5), (W + .04, y, 0)]; g += tube(hoop, [.3, .22, .3, .26, .3, .22, .22, .3, .26, .3, .22, .3], LAVA, 5, 2, caps=False)
    tooth = lambda w, h, sd: from_poly([(x * w * (1 if z else .8), y * .75 * (1 if z else .7), -h * (1 - z)) for z in (0, 1) for y in (-1, 1) for x in (-1, 1)], [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (0, 2, 3, 1)], BONE, bevel=.25, seg=1)
    for x, w, h, r in ((-7.9, .95, 1.5, 0), (-5.3, 1.1, 1.75, 3), (-2.4, 1.25, 1.7, -2), (3.2, 1.3, 1.8, 0), (6.0, 1.05, 1.45, -5), (8.4, .9, 1.55, 2)): g += tooth(w, h, 0).at((x, -3.6, H + .05), (0, r, 0))
    g += sculpt(join(cap((0, 2.4, 12.4), (0, 2.4, 11.3), .5, .4), ell((.62, .62, .55), (0, 2.4, 10.8)), k=.3), satin('#ff8d76'), 160, res=24)
    r = rng(4); S = []
    for j, (y, n, h0) in enumerate(((-2.2, 7, 24.0), (-.2, 8, 25.3), (1.8, 7, 24.4))):
        for i in range(n): x = (i - (n - 1) / 2) * 2.25; S.append((x, y, h0 - .021 * x * x + r.uniform(-.7, .6), LAVA if (i, j) in ((2, 0), (4, 1)) else TEAL if r.uniform() < .22 else None))
    for x, y, h, l in S: zb = 23.2 - .062 * x * x - 1.6; g += columns([(0, 0, min(26, h) - zb, l)], 1.27, int(r.integers(0, 999)), joint=0, bev=.13).at((x, y, zb))
    for x0, z0, z1, w, am in ((.7, 23.4, 17.4, .5, .4), (11.7, 19.0, 13.0, .48, .3), (-12.0, 18.6, 11.9, .46, .3), (3.7, 15.9, 13.2, .27, .08), (13.3, 8.6, .6, .6, .3), (-13.4, 5.8, .55, .52, .25)):
        n = max(6, int((z0 - z1) / .75)); Z = np.linspace(z0, z1, n); X = x0 + am * np.sin(Z * 1.3); Y = np.array([drop_to(s, x, z, -14.) for x, z in zip(X, Z)])
        for _ in range(3): Y = np.minimum(Y, np.convolve(np.pad(Y, 1, 'edge'), [.25, .5, .25], 'valid'))
        p = list(zip(X, Y - .04, Z)); rr = [w * .4] + [w * (.72 + .2 * math.sin(i * 1.1)) for i in range(n - 2)] + [w * .95]
        g += tube(p, rr, LAVA, 7, 1, flat=.55) + tube([(x, y - .3 * w, z) for x, y, z in p], [k * .5 for k in rr], HOT, 5, 1, flat=.55) + ball((w * 1.12, w * .75, w * 1.3), LAVA, p[-1], seg=9) + ball((w * .6, w * .4, w * .75), HOT, (p[-1][0], p[-1][1] - w * .45, p[-1][2] - .1 * w), seg=7)
    g += cluster(4, .42, 1.7, .26, [TQ, TQL, TQD], 3, 34, bev=.03).at((1.9, -7.4, 16.0), (52, 18, 0)) + cluster(5, .7, 2.8, .4, [TQ, TQL, TQD], 8, 34, bev=.04).at((14.3, -3.6, 0)) + cluster(4, .6, 2.2, .34, [TQ, TQL, TQD], 5, 34, bev=.04).at((-14.4, -3.5, 0))
    e = Geo(); LID = satin('#7d6891')
    for sx, (x, z, k) in ey.items():
        e += ball((2.35 * k, 1.5, 1.8 * k), Mat('#ffd21f', .3, 0, .5), (x, 0, z - 17.2), seg=18) + ball((.8 * k, .4, .95 * k), Mat('#1c1420', .2), (x - sx * .75, -1.28, z - 17.35), (0, 0, -sx * 10), seg=14) + ball((.22, .12, .26), glow('#ffffff', .5), (x - sx * .75 - .28, -1.62, z - 16.95), seg=8)
        L = both_of(ell((2.75 * k, 1.95, 2.2 * k), (x, -3.95, z)), Sdf(lambda p, x=x, z=z, sx=sx, k=k: (z + .35 * k + .22 * sx * (p[..., 0] - x)) - p[..., 2], (-20, -20, 0), (20, 20, 30))); g += sculpt(L, LID, 200, res=40)
        B = both_of(ell((2.7 * k, 1.85, 2.15 * k), (x, -3.9, z)), Sdf(lambda p, z=z, k=k: p[..., 2] - (z - 1.15 * k), (-20, -20, 0), (20, 20, 30))); g += sculpt(B, LID, 120, res=36)
    a.node('body', g); a.node('eyes', e, (0, -3.95, 17.2), 'body'); clear_check(a, 22, 10); a.save(ao_dist=2.6, ground=True)
def arch():
    a = Asset('vo_arch'); g = Geo(); OC = satin('#d98a4b')
    def block(h, w, m, kind):
        """One totem stone, w wide and h tall, with a glowing carved face on its -Y side."""
        b = box((w, 2.3, h), m, (0, 0, h / 2), bevel=.2, seg=1); y = -1.17; G = HOT; bar = lambda x, z, l, t, r=0, mt=G: box((l, .12, t), mt, (x, y, z), (0, r, 0), 0)
        if kind == 0: b += sum((bar(s * .62, h * .62, .62, .3, s * -16) + bar(s * .62, h * .82, .95, .16, s * -16, TEALL) for s in (-1, 1)), Geo()) + bar(0, h * .27, 1.3, .16) + sum((bar(s * .4, h * .2, .2, .24) for s in (-1, 1)), Geo())
        if kind == 1: b += sum((lathe([(0, .36), (.1, .3), (.1, .17)], G, 8, caps=False).at((s * .6, -1.13, h * .62), (90, 0, 0)) + bar(s * .5, h * .24, .5, .16, s * -24) for s in (-1, 1)), Geo()) + extrude([(-.22, 0), (.22, 0), (0, .5)], .5, TEAL, .04, 1).at((0, -1.2, h * .36), (90, 0, 0))
        if kind == 2: b += sum((bar(s * .62, h * .62, .7, .14) + bar(s * .62, h * .5, .3, .2) for s in (-1, 1)), Geo()) + sum((bar(-.6 + .4 * i, h * .24 + (.07 if i % 2 else -.07), .3, .3) for i in range(4)), Geo())
        return b
    for sx in (-1, 1):
        K = (0, 1, 2) if sx < 0 else (2, 0, 1); C = (B2, satin('#4f8f95'), B1) if sx < 0 else (satin('#4f8f95'), B1, B2); p = box((3.0, 2.9, .6), BD, (0, 0, .3), bevel=.15, seg=1); z = .6
        for i, (h, w) in enumerate(((3.0, 2.7), (2.7, 2.45), (2.5, 2.3))): p += block(h, w, C[i], K[i]).at((0, 0, z), (0, 0, (i - 1) * 3 * sx)) + box((w + .15, 2.45, .22), OC if i % 2 else BT, (0, 0, z + h), bevel=.06, seg=1); z += h
        p += box((2.9, 2.7, .55), B3, (0, 0, 9.1), bevel=.15, seg=1) + box((2.0, 1.95, 4.1), B2, (0, 0, 11.35), bevel=.2, seg=1) + sum((extrude([(0, -.55), (.36, 0), (0, .55), (-.36, 0)], .14, mt, 0, 1).at((0, -.98, z), (90, 0, 0)) for z, mt in ((10.35, HOT), (12.0, TEALL))), Geo()) + box((2.3, 2.3, .5), BT, (0, 0, 13.55), bevel=.12, seg=1)
        p += lathe([(13.75, .5), (13.95, .95), (14.5, 1.2), (14.65, 1.2), (14.65, .98), (14.4, .85)], [B1, OC, B3], 8, bands=[0, 0, 1, 1, 2], sharp=25, caps=False) + ball((.92, .92, .25), LAVA, (0, 0, 14.4), seg=10) + flame(2.3, .72, sx, 220).at((0, 0, 14.3)); g += p.at((sx * 12.25, 0, 0))
    n = 9
    for i in range(n): x = (i - (n - 1) / 2) * 2.62; zc = 12.75 - .009 * x * x; g += box((2.56, 1.7 + .15 * (i % 2), 1.35 + .2 * (i % 2)), (B1, B2, satin('#4f8f95'))[i % 3], (x, 0, zc), (0, x * .55, 0), .16, 1) + extrude([(-.42, -.32), (.42, -.32), (0, .42)], .12, HOT if i % 2 else LAVA, 0, 1).at((x, -.95, zc), (90, 0, 180 if i % 2 == 9 else 0))
    g += box((9.0, .3, 1.8), PANEL, (0, -1.2, 9.95), bevel=0) + box((9.7, .4, 2.5), WOODD, (0, -.95, 9.95), bevel=.12, seg=1)
    for z in (8.86, 11.04): g += tube([(-5.15, -1.25, z), (0, -1.27, z + .02), (5.15, -1.25, z)], .15, WOOD, 7, 2)
    for s in (-1, 1): g += tube([(s * 4.72, -1.25, 8.6), (s * 4.7, -1.25, 11.3)], .15, WOOD, 7, 1) + sum((torus(.2, .06, ROPE, (s * 4.7, -1.25, z), (0, 45, 0), 10, 5) for z in (8.86, 11.04)), Geo()) + chain((s * 3.6, -.75, 11.05), (s * 3.6, -.75, 12.2), 0, 2, .36) + chain((s * 4.75, -1.0, 9.15), (s * 11.1, -.8, 10.9), .5, 8, .38)
    sk = both_of(join(chunk((1.75, 1.1, 1.5), 16, 4, .1, .12, (0, 0, 1.45)), ell((.75, .6, .55), (0, -1.05, 1.15)), path([(1.3, .1, 2.0), (2.5, .1, 2.5), (2.9, .1, 3.6)], [.5, .38, .08]), path([(-1.3, .1, 2.0), (-2.5, .1, 2.5), (-2.9, .1, 3.6)], [.5, .38, .08]), k=.18), ground)
    m = sculpt(sk, B2, 560, [(region(lambda p: 2.15 - np.abs(p[..., 0]) + .0 * p[..., 2]), BONE), (region(lambda p: 2.25 - p[..., 2] + .15 * np.abs(np.sin(p[..., 0] * 3)) + 9 * (np.abs(p[..., 0]) > 1.7)), TEAL)], res=64)
    for s in (-1, 1): y = drop_to(sk, s * .85, 1.75, -5.); m += ball((.4, .14, .3), HOT, (s * .85, y - .02, 1.75), (0, s * -12, s * 14), 12) + box((1.15, .5, .3), BD, (s * .82, y - .12, 2.12), (0, s * -16, s * 12), .1, 1)
    m += tube([(-.75, -1.12, .55), (-.4, -1.28, .72), (0, -1.32, .76), (.4, -1.28, .72), (.75, -1.12, .55)], .07, HOT, 6, 2); g += m.at((0, -.1, 13.2)); a.node('body', g); clear_check(a, 21, 8); a.save(ao_dist=1.2, ground=True)

if __name__ == '__main__':
    ALL = dict(basalt_a=basalt_a, basalt_b=basalt_b, basalt_c=basalt_c, rock_a=rock_a, rock_b=rock_b, rock_c=rock_c, stalactite=stalactite, spire=spire, vent=vent, torch=torch, crystal=crystal, tree=tree,
        face=face, ribs=ribs, salamander=salamander, arch=arch)
    for n, f in ALL.items():
        if want(n) or want('vo_' + n): f()
    if len(sys.argv) < 2: write_blend('props_volcano', 1.2)
