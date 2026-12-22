"""Budapest scenery for the Ferencváros track: houses and street furniture of Ráday utca and the boulevard. Base at z=0, metres.
Buildings: the facade is the plane y=0 facing -Y, centred on x. Street furniture is centred on the origin.
Modelled from scratch; every sign carries an invented or generic name."""
from props_city import *
from props_city import _at, tile as kit_tile
import kit
kit.COMPACT = True

# ------------------------------------------------------------------ palette
WHT = satin('#eceae4'); WHT2 = satin('#dfe2e4'); BLUE = paint('#5c93cf'); TERRA = satin('#e8713c'); PEACH = satin('#ff7a35'); VINE = satin('#6fa53c'); MOSA = satin('#8fb4d6')
SAND = satin('#ecd2a0'); SAND2 = satin('#d8b67e'); SAND3 = satin('#f6e4bf'); PLINTH = satin('#c9806a'); BRK = satin('#7d5a58'); BRK2 = satin('#92696a'); BRK3 = satin('#694a4c'); GOLDY = satin('#f2b933'); GOLDY2 = satin('#d99a22')
TIMBER = satin('#8a4b2a'); TIMBER2 = satin('#6b3720'); GREY = satin('#cfc8bb'); GREY2 = satin('#b3aa9b'); EAVE = satin('#4b4a52'); RED = satin('#d4623f'); RED2 = satin('#e27a55'); IVORY = satin('#f7ead0'); PINKW = satin('#f6cfd3'); PINKD = satin('#e3a3ab'); ROOF = satin('#b5452f'); SLATE = satin('#5c6270')
APRI = satin('#f3cf95'); APRI2 = satin('#e0b577'); IRON = Mat('#2b3038', .45, .3); LGREEN = Mat('#1f6b4c', .35, .15); LGREEN2 = Mat('#2f8560', .35, .15); COPPER = Mat('#f08a3c', .22, .75); COPR = satin('#5fb59a'); COPR2 = satin('#48998a'); MILK = Mat('#fdf6e6', .2, 0, .25)
GLS = Mat('#3e5a78', .12); GLS2 = Mat('#6f9cc0', .1); GLSW = Mat('#a87c4a', .16, 0, .12); DARKIN = Mat('#3b3440', .5)
CANV = satin('#fbf5e8'); CANV2 = satin('#6a4334'); PLUM = soft('#6a2c5c'); PLUM2 = soft('#8a3a6c'); LIME = soft('#a9d43a'); LEAFD = soft('#4b8a3a'); LEAFM = soft('#6cab45'); REDF = soft('#f0433a'); POT = satin('#c86a42'); STON = satin('#e6e1d6')
HX = [paint(c) for c in ('#c2263a', '#2459a8', '#ffd21f', '#ffab98', '#b9cbd8')]

# ------------------------------------------------------------------ helpers
# lighter versions of a few city helpers, because these houses stand in long rows
def tile(w, h, d, mat, x=0, z=0, y=0, c=.05):
    """Raised plate centred at (x, z), its back at y, facing -Y. Only plates over a metre get a soft rim."""
    if min(w, h) >= 1: return kit_tile(w, h, d, mat, x, z, y, c)
    a = lambda yy: _at(np.array([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]), yy); A, B = a(0), a(-d); o = np.array([(0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)], float)
    return (flat(np.stack([A, np.roll(A, -1, 0), np.roll(B, -1, 0), B], 1), mat, o) + flat(B[None], mat, (0, -1, 0))).at((x, y, z))
def dmd(r, d, mat, x=0, z=0, y=0):
    """Diamond set in a wall, a flat stud with sloping sides."""
    k = np.array([(-1, 0), (0, -1), (1, 0), (0, 1)], float); A, B = _at(k * r, 0), _at(k * r * .86, -d); return (flat(np.stack([A, np.roll(A, -1, 0), np.roll(B, -1, 0), B], 1), mat, (A + np.roll(A, -1, 0)) / 2 + (0, -r * .3, 0)) + flat(B[None], mat, (0, -1, 0))).at((x, y, z))
def quads(Q, mat, want): return flat(Q, mat, want)
def slab(x0, x1, z0, z1, d, mat, n=1, y=0., top=True, c=.0):
    """Band standing off the wall by d, cut in n pieces so it can follow a curved facade."""
    X = np.linspace(x0, x1, n + 1); a, b = X[:-1], X[1:]; o = np.ones(n); P = lambda x, yy, z: np.stack([x, o * yy, o * z], 1); Y = y - d
    g = quads(np.stack([P(a, Y, z0 + c), P(b, Y, z0 + c), P(b, Y, z1 - c), P(a, Y, z1 - c)], 1), mat, (0, -1, 0))
    if c: g += quads(np.stack([P(a, Y, z1 - c), P(b, Y, z1 - c), P(b, Y + c, z1), P(a, Y + c, z1)], 1), mat, (0, -1, 1)) + quads(np.stack([P(a, Y, z0 + c), P(b, Y, z0 + c), P(b, Y + c, z0), P(a, Y + c, z0)], 1), mat, (0, -1, -1))
    if top: g += quads(np.stack([P(a, y, z1), P(b, y, z1), P(b, Y + c, z1), P(a, Y + c, z1)], 1), mat, (0, 0, 1))
    g += quads(np.stack([P(a, y, z0), P(b, y, z0), P(b, Y + c, z0), P(a, Y + c, z0)], 1), mat, (0, 0, -1))
    e = lambda x, s: quads(np.array([[(x, y, z0), (x, Y + c, z0), (x, Y + c, z1), (x, y, z1)]]), mat, (s, 0, 0)); return g + e(x0, -1) + e(x1, 1)
def cornice(x0, x1, z, mat, d=.6, h=.8, n=1, steps=3):
    return sum((slab(x0 - d * (i + 1) / steps * .3, x1 + d * (i + 1) / steps * .3, z + h * i / steps, z + h * (i + 1) / steps, d * (i + 1) / steps, mat, n, c=.04) for i in range(steps)), Geo())
def dentils(x0, x1, z, mat, w=.28, h=.34, d=.4, gap=.62):
    n = max(1, int((x1 - x0) / gap)); return sum((bar(w, h, d, mat, x0 + (x1 - x0) * (i + .5) / n, z) for i in range(n)), Geo())
def body(w, d, h, mat, roof=SLATE, rh=2.2, z=0, side=0):
    """Plain box behind the facade with a low hipped roof. side: storeys of simple windows on the two end walls."""
    a = np.array([(-w/2, 0), (w/2, 0), (w/2, d), (-w/2, d)]); lo = np.c_[a, [z] * 4]; hi = np.c_[a, [h] * 4]; o = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)], float)
    g = quads(np.stack([lo, np.roll(lo, -1, 0), np.roll(hi, -1, 0), hi], 1), mat, o)
    if rh: k = min(2.6, d * .45); r = np.c_[a + np.array([(k, k), (-k, k), (-k, -k), (k, -k)]), [h + rh] * 4]; g += quads(np.stack([hi, np.roll(hi, -1, 0), np.roll(r, -1, 0), r], 1), roof, o + (0, 0, .5)) + quads(r[None], roof, (0, 0, 1))
    for k in range(side):
        for y in (d * .3, d * .72):
            for s in (-1, 1):
                for m, q, e in ((WHT, .18, .03), (GLS, 0, .06)): zz = 5.6 + (h - 6.6) / side * k; g += quads(np.array([[(s * (w/2 + e), y + a * (.6 + q), zz + b) for a, b in ((-1, -q), (1, -q), (1, 2.0 + q), (-1, 2.0 + q))]]), m, (s, 0, 0))
    return g
def lbl(t, size, mat, x, z, y, d=.1): return sign(t, size, mat, z, y, x, d, 1)
def awn(w, out, drop, mat, z, val=.42, y=0., mat2=None):
    """Straight café awning with a hanging valance."""
    m2 = mat2 or mat; v = [(-w/2, y, z), (w/2, y, z), (w/2, y - out, z - drop), (-w/2, y - out, z - drop), (w/2, y - out, z - drop - val), (-w/2, y - out, z - drop - val)]
    return from_poly(v, [(0, 1, 2, 3), (3, 2, 4, 5)], [mat, m2], [0, 1], 30, solidify=.07)
def rail(w, z, mat, y, n=0, h=1.0, t=.07):
    n = n or int(w / .32); g = bar(w, .1, .1, mat, 0, z + h, y) + bar(w, .08, .08, mat, 0, z + .08, y)
    for i in range(n + 1): g += bar(t, h, .06, mat, -w/2 + w * i / n, z + h / 2, y)
    return g
def balus(w, z, mat, y, h=1.0):
    n = int(w / .42); g = slab(-w/2, w/2, z + h - .16, z + h, .34, mat, y=y + .1, c=.03) + slab(-w/2, w/2, z, z + .14, .32, mat, y=y + .1)
    for i in range(n): g += lathe([(0, .07), (.18, .15), (.4, .06), (h - .3, .09)], mat, 6, caps=False).at((-w/2 + w * (i + .5) / n, y - .06, z + .14))
    return g
def disc(r, mat, d=.12, seg=14): seg = min(seg, 12); return lathe([(0, r), (d, r * .9), (d, 0)] if r < .8 else [(0, r), (d * .6, r), (d, r * .8), (d, 0)], mat, seg, sharp=30, caps=False).at(rot=(90, 0, 0))
def flowers(w, z, y, cols=(REDF, LEAFD), n=5, r=.2, seed=0):
    rng = random.Random(seed); m = int(w * 16); P = [(rng.uniform(-w/2, w/2), y + rng.uniform(-r, r), z + rng.uniform(-r * .8, r)) for _ in range(m)]; D = [(rng.uniform(-.5, .5), (p[1] - y) * 3 - .3, .5 + (p[2] - z) * 2) for p in P]
    g = leaves(P, D, .3, (LEAFD, LEAFM, LEAFM), rng); fl = [c for c in cols if c not in (LEAFD, LEAFM, LIME)] or [REDF]
    for i in range(int(w * 3)): g += blob(r * .55, fl[i % len(fl)], (-w/2 + w * (i + rng.random()) / int(w * 3), y - rng.uniform(0, r), z + rng.uniform(.1, r + .1)), 6)
    return g
def leaves(P, D, size, mats, rng, droop=.35, wide=.62):
    """One folded leaf at each point, facing outwards along D, shaded as part of the whole crown."""
    P = np.asarray(P, float); D = np.asarray(D, float); T = []; Nn = []; M = []
    for p, d in zip(P, D):
        d = d / (np.linalg.norm(d) + 1e-9); a = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, .2)]); a = a - d * (a @ d); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); k = size * rng.uniform(.75, 1.25)
        t0 = p - a * k * .45; t1 = p + a * k * .6 - d * k * droop * .5; l = p + b * k * wide * .5 - d * k * .12; r = p - b * k * wide * .5 - d * k * .12; c = p + d * k * .1; m = rng.choice(mats); up = d + np.array([0, 0, .25])
        for q in ((t0, r, c), (r, t1, c), (t1, l, c), (l, t0, c)):
            q = np.array(q); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n) + 1e-9
            if n @ d < 0: q = q[::-1]; n = -n
            v = n * .55 + up; T.append(q); Nn.append(np.repeat((v / np.linalg.norm(v))[None], 3, 0)); M.append(m)
    return Geo(np.array(T), np.array(Nn), M)
def crown(r, mats, n=70, size=.4, seed=0, sq=(1, 1, 1), core=None):
    """Leafy ball: a dark core inside a shell of leaves."""
    rng = random.Random(seed); i = np.arange(n) + .5; z = 1 - 2 * i / n; q = np.sqrt(1 - z * z); t = 2.39996 * i + seed; D = np.stack([q * np.cos(t), q * np.sin(t), z], 1); J = np.array([rng.uniform(.84, 1.12) for _ in range(n)])[:, None]
    return blob(r * .86, core or mats[0], seg=9).at(scale=sq) + leaves(D * J * r * np.array(sq), D, size, mats, rng)
def tuft(r, mats, n=9, seed=0, squash=.8, seg=7): return crown(r * .95, mats, 9 * n, r * .5, seed, (1, 1, squash), mats[0])
def tri_flag(L=1.7, H=1.25):
    """Red, white and green flag on a tilted pole, hanging from the wall."""
    g = cyl((0, 0, 0), (0, -2.0, 1.5), .05, IRON, seg=6)
    for k, m in enumerate((satin('#d8344a'), WHT, satin('#2f8f58'))):
        v = []; f = []
        for i in range(6):
            t = i / 5; y = -.55 - 1.35 * t; zt = -y * .75
            for q in (0, 1): u = (k + q) / 3; v.append((.12 * math.sin(3 * t + 5 * u), y + .12 * u, zt - L * u))
        f = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(5)]; g += from_poly(v, f, m, sharp=80, solidify=.03)
    return g

# ------------------------------------------------------------------ the white Art Nouveau house
def vpane(w, h, arch, mat, y=-.1, n=4):
    """Pane in upright strips, so it follows a curved wall."""
    X = np.linspace(-w/2, w/2, n + 1); T = np.full(n + 1, h) if not arch else h - w/2 * arch + w/2 * arch * np.sqrt(np.clip(1 - (2 * X / w) ** 2, 0, 1)); o = np.full(n, y); return flat(np.stack([np.c_[X[:-1], o, 0*o], np.c_[X[1:], o, 0*o], np.c_[X[1:], o, T[1:]], np.c_[X[:-1], o, T[:-1]]], 1), mat, (0, -1, 0))
def cframe(w, h, arch, mat, t=.2, d=.3):
    """Window surround cut finely enough for a curved wall."""
    g = slab(-w/2 - t, w/2 + t, -t, 0, d + .06, mat, 3) + sum((bar(t, h - (w/2 * arch), d, mat, s * (w/2 + t/2), (h - w/2 * arch) / 2) for s in (-1, 1)), Geo())
    if not arch: return g + slab(-w/2 - t, w/2 + t, h, h + t, d, mat, 3)
    p = np.array([(math.cos(pi * i / 6), math.sin(pi * i / 6)) for i in range(7)]); z = h - w/2; A = p * (w/2) + (0, z); B = p * (w/2 + t) + (0, z); q = lambda U, yu, V, yv: np.stack([_at(U[:-1], yu), _at(U[1:], yu), _at(V[1:], yv), _at(V[:-1], yv)], 1); m = np.c_[(p[:-1] + p[1:])[:, 0], np.zeros(6), (p[:-1] + p[1:])[:, 1]]
    return g + flat(q(A, -d, B, -d), mat, (0, -1, 0)) + flat(q(A, 0, A, -d), mat, -m) + flat(q(B, 0, B, -d), mat, m)
def white():
    a = Asset('bp_white'); W, H = 21, 19.4; rng = random.Random(2); BX = (-5.4, 5.4)
    bump = lambda x: sum(np.exp(-np.abs((x - b) / 2.75) ** 3.2) for b in BX)
    swell = lambda z: np.clip((z - 4.4) / 1.0, 0, 1) ** .8
    def curve(p): q = p.copy(); q[:, 1] -= 1.55 * bump(p[:, 0]) * swell(p[:, 2]) * (p[:, 1] < 2.2); return q
    crest = lambda x: H - 1.0 + 1.9 * bump(x) + .5 * np.exp(-(x / 1.7) ** 2)
    N = 42; X = np.linspace(-W/2, W/2, N + 1); g = Geo()
    zs = [4.5, 4.9, 5.4, 6.2, 8.6, 12.4, 16]
    for z0, z1 in zip(zs, zs[1:]): g += slab(-W/2, W/2, z0, z1, 0, WHT, N, top=False)
    T = crest(X); g += quads(np.stack([np.c_[X[:-1], 0*X[1:], 0*X[1:] + 16], np.c_[X[1:], 0*X[1:], 0*X[1:] + 16], np.c_[X[1:], 0*X[1:], T[1:]], np.c_[X[:-1], 0*X[1:], T[:-1]]], 1), WHT, (0, -1, 0))
    for d0, d1, z0, z1, m in ((-.22, -.22, -.42, 0, WHT2), (-.38, -.38, 0, .22, WHT)):      # moulding that rides along the wavy parapet
        P = lambda y, z: (np.c_[X[:-1], 0*X[1:] + y, T[:-1] + z], np.c_[X[1:], 0*X[1:] + y, T[1:] + z]); A, B = P(d0, z0), P(d1, z1); C = P(.5, z1); D = P(.0, z0)
        g += quads(np.stack([A[0], A[1], B[1], B[0]], 1), m, (0, -1, 0)) + quads(np.stack([B[0], B[1], C[1], C[0]], 1), m, (0, 0, 1)) + quads(np.stack([D[0], D[1], A[1], A[0]], 1), m, (0, 0, -1))
    F = [5.75, 9.35, 12.95]                                            # window sills
    g += slab(-W/2, W/2, 8.62, 8.86, .2, WHT, N, c=.05) + slab(-W/2, W/2, 12.2, 12.42, .16, WHT, N, c=.04)
    cols = [-9.1, -6.5, -4.3, -1.5, 1.5, 4.3, 6.5, 9.1]
    for k, z in enumerate(F):
        for i, x in enumerate(cols):
            w = 1.35 if i in (1, 2, 5, 6) else 1.5; h = 2.35 if k < 2 else 2.7; ar = int(k == 2); hs = h - w/2 * ar
            g += (vpane(w, h, ar, rng.choice((GLS, GLS2, GLS))) + cframe(w, h, ar, WHT) + bar(.1, h - .1, .2, BLUE, 0, h/2 - .05) + sum((bar(.1, hs, .19, BLUE, q * (w/2 - .05), hs/2) for q in (-1, 1)), Geo()) + slab(-w/2, w/2, 1.6, 1.7, .19, BLUE, 3, top=False)).at((x, 0, z))
        for b in BX:                                                   # terracotta stripes under and between the bay windows
            if k < 2: g += sum((tile(.17, .62, .09, TERRA if q % 2 == 0 else WHT, b - 2.0 + 4.0 * q / 18, z - .62, 0, .03) for q in range(0, 19, 2)), Geo())
        for x in (-9.1, -1.5, 1.5, 9.1):
            if k < 2: g += sum((tile(.17, .36, .08, TERRA, x - .6 + .3 * q, z + 2.86, 0, .03) for q in range(5)), Geo())
    for b in BX:                                                       # pierced balcony on the first floor bay
        g += slab(b - 2.75, b + 2.75, 8.86, 9.04, .85, WHT, 6, c=.04) + slab(b - 2.75, b + 2.75, 9.78, 9.94, .82, WHT, 6)
        for q in range(9): x = b - 2.5 + 5 * q / 8; g += tile(.16, .8, .12, WHT, x, 9.4, -.66, .03) + (disc(.2, WHT2, .1, 8).at((x + .31, -.68, 9.4)) if q < 8 else Geo())
        g += flowers(3.6, 10.0, -.7, (REDF, LEAFD, LEAFM), 9, .2, int(b * 10)).at((b, 0, 0))
    for x in (-7.95, -2.85, 2.85, 7.95):                               # orange suns with hanging green garlands
        for s in (-1, 1):
            c = x + s * .42; zt = float(crest(np.array([x]))[0]) - 1.35; g += disc(.46, VINE, .14, 16).at((c, 0, zt)) + disc(.36, PEACH, .24, 14).at((c, 0, zt)) + sum((tile(.15, L, .11, VINE, c + dx, zt - .3 - L/2, 0, .04) for dx, L in ((-.27, 1.5), (0, 2.1), (.27, 1.5))), Geo())
            g += sum((tile(.16, .16, .08, MOSA, c, zt - 2.65 - .28 * q, 0, .02) for q in range(5)), Geo())
    for b in BX: g += disc(.62, WHT, .14, 18).at((b, 0, 18.5)) + disc(.42, MOSA, .2, 16).at((b, 0, 18.5)) + disc(.2, GOLD, .28, 10).at((b, 0, 18.5)) + sum((tile(.5, .14, .12, WHT2, b + s * 1.25, 18.35, 0, .03) for s in (-1, 1)), Geo())
    g = warp(g, curve)
    g += body(W, 7, 16.6, WHT, SLATE, 0, side=3) + slab(-W/2, W/2, 4.3, 4.62, .35, WHT, 1, c=.06) + slab(-W/2, W/2, 0, .7, .16, WHT2)
    for x, w, k in ((-7.6, 4.2, 0), (-2.6, 3.8, 1), (2.7, 3.8, 0), (7.6, 4.2, 2)):
        g += frame(outline(w, 3.7, .35, 6), WHT, .26, .3, .08).at((x, 0, .3)) + pane(outline(w, 3.7, .35, 6), GLSW if k else GLS).at((x, 0, .3)) + sum((bar(.12, 3.2, .16, BLUE, x + s * w / 6, 1.95) for s in (-1, 1)), Geo()) + bar(w, .8, .2, BLUE, x, .7) + bar(w, .12, .16, BLUE, x, 2.95)
    g += awn(4.6, 1.9, .75, CANV, 4.1).at((-7.6, 0, 0)) + awn(4.6, 1.9, .75, satin('#4a9fd8'), 4.1, mat2=CANV).at((7.6, 0, 0)) + lbl('KÁVÉ', .62, BLUE, 2.7, 3.62, -.32) + lbl('FAGYI', .62, TERRA, -2.6, 3.62, -.32)
    a.node('body', g); a.save(ao=.42, ao_dist=1.6, ground=True)

# ------------------------------------------------------------------ dark brick house with yellow ornaments and a timber café
def brick():
    a = Asset('bp_brick'); W, H = 18, 17.6; rng = random.Random(5); g = body(W, 7, H, BRK, SLATE, 1.8, side=3)
    # brick courses: thin raised rows in two tones
    for r in range(38):
        z = 5.3 + r * .32
        for _ in range(5): x = rng.uniform(-W/2 + 1.2, W/2 - 1.6); g += bar(rng.choice((.5, .8, 1.1)), .2, .05, rng.choice((BRK2, BRK3, BRK2)), x, z)
    for s in (-1, 1):
        for i in range(20): g += tile(1.0 if i % 2 else .7, .54, .14, SAND, s * (W/2 - (.5 if i % 2 else .35)), 5.4 + i * .6, 0, .04)
    g += cornice(-W/2, W/2, 4.7, GOLDY2, .45, .6) + slab(-W/2, W/2, 11.0, 11.35, .22, GOLDY, c=.05) + dentils(-W/2, W/2, 10.85, GOLDY2, .2, .2, .18, .5) + cornice(-W/2, W/2, H - .5, GOLDY, .95, 1.0) + dentils(-W/2, W/2, H - .7, GOLDY2, .3, .5, .55, .8)
    for x in (-6.6, -3.3, 0, 3.3, 6.6):
        for k, z in enumerate((6.5, 12.3)):
            g += win(1.55, 3.0, GOLDY, rng.choice((GLS, GLS2)), 1, 0, None, .36, .3, 6, .08).at((x, 0, z)) + bar(.1, 2.8, .14, WHT, x, z + 1.4) + bar(1.5, .1, .14, WHT, x, z + 1.95) + sum((bar(.09, 2.3, .12, WHT, x + s * .72, z + 1.15) for s in (-1, 1)), Geo())
            g += tile(.42, .6, .5, GOLDY2, x, z + 3.22, 0, .08) + tile(2.1, .8, .16, GOLDY, x, z - .72, 0, .06) + disc(.24, GOLDY2, .26, 8).at((x, 0, z - .72)) + sum((tile(.5, .3, .24, GOLDY2, x + s * .62, z - .72, 0, .06) for s in (-1, 1)), Geo())
            if k == 0 and x == 0: g += from_poly([(x - 1.25, 0, z + 3.55), (x + 1.25, 0, z + 3.55), (x, 0, z + 4.2), (x - 1.25, -.42, z + 3.55), (x + 1.25, -.42, z + 3.55), (x, -.42, z + 4.2)], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], GOLDY, sharp=20)
    g += slab(-1.6, 1.6, 5.75, 6.05, 1.15, SAND3, c=.05) + balus(3.1, 6.05, SAND3, -.9) + sum((bar(.35, .8, .8, SAND, x, 5.45) for x in (-1.1, 1.1)), Geo())
    # timber shopfront
    g += slab(-W/2 + .4, W/2 - .4, 0, 4.7, .22, TIMBER) + slab(-W/2 + .3, W/2 - .3, 3.7, 4.6, .42, TIMBER2, c=.05) + slab(-W/2 + .4, W/2 - .4, 0, .75, .36, TIMBER2, c=.05)
    for i in range(6):
        x = -7.1 + 2.84 * i
        if i == 3: g += frame(outline(1.7, 3.0), TIMBER2, .16, .2).at((x, -.22, .1)) + pane(outline(1.7, 3.0), DARKIN).at((x, -.22, .1)) + tile(1.2, 1.7, .1, GLSW, x, 1.9, -.28, .03)
        else: g += frame(outline(2.2, 1.7), TIMBER2, .16, .2).at((x, -.22, .9)) + pane(outline(2.2, 1.7), GLSW if i % 2 else GLS).at((x, -.22, .9))
        g += frame(outline(2.2, .6), TIMBER2, .12, .16).at((x, -.22, 2.95)) + pane(outline(2.2, .6), GLS2).at((x, -.22, 2.95))
    for i in range(7): g += tile(.3, 3.6, .24, TIMBER, -8.5 + 2.84 * i, 1.95, -.22, .06) if i < 7 else Geo()
    g += awn(8.2, 2.3, .8, CANV, 3.6, y=-.3).at((-4.2, 0, 0)) + awn(8.2, 2.3, .8, CANV, 3.6, y=-.3).at((4.4, 0, 0)) + lbl('MÁLNA & MÓKUS', .74, SAND3, 0, 4.14, -.46)
    a.node('body', g); a.save(ao=.42, ao_dist=1.4, ground=True)

# ------------------------------------------------------------------ sandstone palace with rusticated arches
def sand():
    a = Asset('bp_sand'); W, H = 23, 17.4; rng = random.Random(9); g = body(W, 7, H, SAND, ROOF, 1.8, side=3); n = 5; P = W / n; aw, ah = 2.9, 4.5
    kinds = [('PÉKSÉG', satin('#8d7fd0')), ('LÁNGOS', satin('#2ba56b')), ('KÁVÉHÁZ', TIMBER), ('PAPRIKA', satin('#d63c36')), ('LEVES', satin('#2f8ea8'))]
    g += slab(-W/2, W/2, 0, .8, .34, PLINTH, c=.05) + slab(-W/2, W/2, 5.7, 6.1, .5, SAND3, c=.08) + dentils(-W/2, W/2, 5.55, SAND2, .22, .24, .34, .5)
    for i in range(n + 1):                                             # stone courses on the piers
        x = -W/2 + P * i; w = P - aw - .1; half_ = i in (0, n); xx = x + (w/4 if i == 0 else -w/4 if i == n else 0)
        for r in range(6): g += tile((w/2 if half_ else w) - .04, .56, .24, SAND if r % 2 else SAND3, xx, 1.1 + r * .62, 0, .09)
    for i in range(n):
        x = -W/2 + P * (i + .5); o = outline(aw, ah, 1, 8); nm, col = kinds[i]; g += pane(o, GLS).at((x, 0, .1)); R = aw / 2; zc = .1 + ah - R
        for q in range(9):                                             # fan of wedge stones
            t0 = pi * q / 9 + .02; t1 = pi * (q + 1) / 9 - .02; r1 = R + (1.05 if q == 4 else .78); r0 = R - .02
            pl = [(r0*math.cos(t0), r0*math.sin(t0)), (r1*math.cos(t0), r1*math.sin(t0)), (r1*math.cos(t1), r1*math.sin(t1)), (r0*math.cos(t1), r0*math.sin(t1))]; b = _at(np.array(pl), -.3); f0 = _at(np.array(pl), .0); m = SAND3 if q % 2 == 0 else SAND
            mid = b.mean(0); oo = (b + np.roll(b, -1, 0)) / 2 - mid; g += (quads(b[None], m, (0, -1, 0)) + quads(np.stack([f0, np.roll(f0, -1, 0), np.roll(b, -1, 0), b], 1), m, oo)).at((x, 0, zc))
        # shop inside the arch
        g += slab(-R, R, 2.75, 3.4, .22, col, c=.04).at((x, 0, 0)) + lbl(nm, .5, CANV, x, 3.07, -.24, .1) + tile(aw - .1, .5, .12, col, x, .5, -.02, .03)
        for s in (-1, 0, 1): g += bar(.12, 2.6, .16, col, x + s * (R - .08), 1.45)
        g += tile(1.0, 1.6, .06, GLSW, x - .7, 1.7, -.05, .02) + bar(.1, 1.1, .14, col, x, 3.9)
        if i % 2 == 0: g += slab(-1.2, 1.2, 0, .32, 1.0, STON, c=.03).at((x, 0, 0)) + slab(-1.0, 1.0, .32, .6, .62, STON, c=.03).at((x, 0, 0))
        else: g += awn(3.4, 1.5, .6, col, 3.9, mat2=CANV, y=-.28).at((x, 0, 0))
        # upper floors
        for k, z in enumerate((7.3, 11.9)):
            g += win(1.7, 2.9, SAND3, rng.choice((GLS, GLS2)), 0, 0, SAND2, .3, .26, 4, .07).at((x, 0, z)) + bar(.1, 2.9, .14, WHT, x, z + 1.45) + bar(1.7, .1, .14, WHT, x, z + 2.0)
            if k == 0: g += from_poly([(x - 1.5, 0, z + 3.4), (x + 1.5, 0, z + 3.4), (x, 0, z + 4.15), (x - 1.5, -.5, z + 3.4), (x + 1.5, -.5, z + 3.4), (x, -.5, z + 4.15)], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], SAND3, sharp=20)
            else: g += slab(-1.35, 1.35, z + 3.3, z + 3.6, .42, SAND3, c=.05).at((x, 0, 0))
    for r in range(16): g += slab(-W/2, W/2, 6.55 + r * .62, 6.62 + r * .62, .03, SAND2, top=False) if abs(6.55 + r * .62 - 11.35) > .3 else Geo()
    g += slab(-W/2, W/2, 11.25, 11.5, .26, SAND3, c=.05) + cornice(-W/2, W/2, H - .6, SAND3, 1.2, 1.2) + dentils(-W/2, W/2, H - .95, SAND2, .34, .62, .8, .9)
    g += (slab(-1.9, 1.9, 6.7, 7.0, 1.35, SAND3, c=.06) + rail(3.7, 7.0, IRON, -1.25) + sum((slab(x - .22, x + .22, 6.0, 6.7, 1.0, SAND2, c=.1) for x in (-1.3, 1.3)), Geo()) + flowers(3.4, 7.25, -1.42, (REDF, LEAFD, REDF, LIME), 9, .2, 4)).at((0, 0, 0))
    for x in (-2.4, 2.4): g += tri_flag().at((x, -.1, 6.3))
    a.node('body', g); a.save(ao=.42, ao_dist=1.6, ground=True)

# ------------------------------------------------------------------ neighbours
def modern():
    """1960s infill house with long balconies."""
    a = Asset('bp_modern'); W, H = 13, 18.6; rng = random.Random(1); g = body(W, 7, H, APRI, SLATE, 0, side=3) + slab(-W/2, W/2, H, H + .5, .25, APRI2, c=.05)
    for k in range(4):
        z = 5.0 + k * 3.4; g += slab(-W/2, W/2, z - .22, z, .06, APRI2)
        g += slab(.4, W/2 - .3, z + .1, z + .34, 1.5, APRI2, c=.03) + slab(.4, W/2 - .3, z + .34, z + 1.25, .16, SAND3, y=-1.34, c=.04)
        for x, w in ((-4.2, 3.2), (3.3, 4.2)):
            zz = z + .95 if x < 0 else z + .5; h = 1.75 if x < 0 else 2.2; g += frame(outline(w, h), WHT, .12, .16).at((x, 0, zz)) + pane(outline(w, h), rng.choice((GLS, GLS2))).at((x, 0, zz)) + sum((bar(.1, h, .12, WHT, x + w * q, zz + h/2) for q in (-.17, .17)), Geo()) + bar(w, h * rng.choice((.22, .4, .3)), .14, CANV, x, zz + h * .86)
        if k != 1: g += flowers(3.4, z + 1.3, -1.42, (LEAFD, REDF, LEAFM, PINK), 7, .2, k)
        for q in range(2): g += tile(.24, .24, .3, WHT2, -1.5, z + 1.2 + q * .8, 0, .04)
    g += slab(-W/2, W/2, 3.9, 4.6, .3, CANV, c=.05) + lbl('REGGELI', .56, LGREEN2, 0, 4.25, -.32)
    for x in (-4.4, 0, 4.4): g += frame(outline(3.7, 3.3), IRON, .12, .18).at((x, 0, .3)) + pane(outline(3.7, 3.3), GLSW if x else GLS).at((x, 0, .3)) + bar(.1, 3.3, .14, IRON, x, 1.95)
    g += awn(12.4, 1.8, .6, LGREEN2, 3.85, mat2=CANV)
    a.node('body', g); a.save(ao=.42, ao_dist=1.4, ground=True)

def grey():
    """Stone house with an arcaded top floor under dark bracketed eaves."""
    a = Asset('bp_grey'); W, H = 16, 17.8; rng = random.Random(6); g = body(W, 7, H, GREY, SLATE, 1.6, side=3) + slab(-W/2, W/2, 0, .7, .2, GREY2) + slab(-W/2, W/2, 4.6, 5.0, .4, IVORY, c=.06) + slab(-W/2, W/2, 12.6, 12.9, .3, IVORY, c=.05)
    for r in range(6): g += slab(-W/2, W/2, .95 + r * .6, 1.0 + r * .6, .03, GREY2, top=False)
    for x in (-6, -3, 0, 3, 6):
        g += win(1.9, 3.1, IVORY, GLSW if x in (-3, 3) else GLS, 1, 1, None, .28, .3, 6, .06).at((x, 0, .75))
        for z in (5.9, 9.4): g += win(1.4, 2.3, IVORY, rng.choice((GLS, GLS2)), 0, 0, IVORY, .24, .24).at((x, 0, z)) + bar(.09, 2.3, .13, WHT, x, z + 1.15) + bar(1.4, .09, .13, WHT, x, z + 1.6) + slab(-1.05, 1.05, z + 2.62, z + 2.84, .4, IVORY, c=.05).at((x, 0, 0))
        for s in (-.62, .62): g += win(.85, 2.6, IVORY, GLS, 1, 0, None, .18, .24, 5).at((x + s, 0, 13.4)) + lathe([(0, .16), (.12, .1), (1.7, .09), (1.85, .17), (2.0, .17)], IVORY, 6).at((x + s * 2.0, -.22, 13.35))
        g += disc(.3, IVORY, .16, 10).at((x + 1.5 if x < 6 else x - 7.5, 0, 8.7))
    g += slab(-W/2 - .3, W/2 + .3, H, H + .28, 1.5, EAVE, c=.05)
    for i in range(17): x = -W/2 + .3 + (W - .6) * i / 16; g += from_poly([(x + s, y, z) for s in (-.1, .1) for y, z in ((0, H), (-1.25, H), (0, H - 1.0))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], EAVE, sharp=20)
    a.node('body', g); a.save(ao=.42, ao_dist=1.4, ground=True)

def redcream():
    """Newer house, half red brick and half cream."""
    a = Asset('bp_redcream'); W, H = 15, 19; rng = random.Random(12); g = body(W, 7, H, IVORY, SLATE, 0, side=3) + slab(-W/2, -W/2 + 5.6, 4.6, H + .9, .35, RED) + slab(-W/2 + 5.6, W/2, H, H + .5, .4, IVORY, c=.06) + slab(-W/2, W/2, 4.3, 4.6, .45, STON, c=.05)
    for _ in range(60): g += bar(rng.choice((.5, .9)), .16, .04, RED2, rng.uniform(-W/2 + .6, -W/2 + 5), rng.uniform(5, H), -.35)
    for k in range(4):
        z = 5.6 + k * 3.4
        for x in (-6.0, -3.4): g += win(1.2, 1.9, WHT, rng.choice((GLS, GLS2)), 0, 2, None, .12, .16).at((x, -.35, z))
        for x in (0, 2.8, 5.6): g += win(1.4, 2.0, WHT, rng.choice((GLS, GLS2)), 0, 2, STON, .14, .16).at((x, 0, z))
        g += slab(-W/2 + 5.6, W/2, z + 2.7, z + 2.84, .12, STON)
    for i, x in enumerate((-5, 0, 5)): g += frame(outline(4.0, 3.4), STON, .2, .24).at((x, 0, .3)) + pane(outline(4.0, 3.4), (GLS, GLSW, GLS2)[i]).at((x, 0, .3)) + bar(.1, 3.4, .16, RED, x, 2) + bar(4, .1, .16, RED, x, 2.9)
    g += awn(4.6, 1.6, .7, RED, 3.95, mat2=CANV).at((0, 0, 0)) + lbl('KÖNYV', .5, CANV, -5, 3.72, -.2)
    a.node('body', g); a.save(ao=.42, ao_dist=1.4, ground=True)

def pink():
    """Pale pink house with a stepped gable and a red roof."""
    a = Asset('bp_pink'); W, H = 13, 15.2; rng = random.Random(14); g = body(W, 7, H, PINKW, ROOF, 2.6, side=3) + slab(-W/2, W/2, 0, .7, .18, GREY2) + slab(-W/2, W/2, 4.5, 4.85, .35, WHT, c=.05) + slab(-W/2, W/2, H - .3, H, .3, WHT, c=.05)
    for i, (w, z) in enumerate(((7.4, H), (5.6, H + 1.15), (3.8, H + 2.3), (2.0, H + 3.45))): g += box((w, .7, 1.15), PINKW, (0, .15, z + .57), bevel=0) + box((w + .24, .95, .2), WHT, (0, .15, z + 1.2), bevel=.04, seg=1)
    g += blob(.35, GOLD, (0, .15, H + 5.05), 10) + win(1.3, 2.2, WHT, GLS2, 1, 1, None, .2, .2, 5).at((0, -.2, H + .9))
    for k, z in enumerate((5.7, 9.0, 12.1)):
        for x in (-4.6, -1.55, 1.55, 4.6): g += win(1.35, 2.1, WHT, rng.choice((GLS, GLS2)), .5 if k == 1 else 0, 1, PINKD, .2, .22, 4).at((x, 0, z))
        if k == 1: g += sum((bar(.5, 1.9, .1, COPR, x + s * 1.18, z + 1.05) for x in (-4.6, -1.55, 1.55, 4.6) for s in (-1, 1)), Geo())
    for x in (-4.2, 4.2): g += win(3.0, 3.2, WHT, GLSW, .4, 2, None, .22, .26, 6).at((x, 0, .75)) + awn(3.7, 1.6, .7, PINK, 4.35, mat2=CANV).at((x, 0, 0))
    g += door(1.9, 3.2, WHT, COPR2).at((0, 0, 0))
    a.node('body', g); a.save(ao=.42, ao_dist=1.4, ground=True)

def church():
    """The white church at Kálvin tér with its green copper onion spire (street-end view)."""
    a = Asset('bp_church'); W, H = 19, 15; C, S = WHT, WHT2; g = body(W, 24, H, C, ROOF, 2.4)
    for r in range(17): g += slab(-W/2, W/2, .9 + r * .78, .96 + r * .78, .03, GREY, top=False)
    g += slab(-W/2, W/2, 0, .8, .3, S) + cornice(-W/2, W/2, H - .3, C, 1.3, 1.3) + dentils(-W/2, W/2, H - .55, S, .5, .5, .8, 1.25) + frame(outline(4.6, 2.3, 1, 10), C, .5, .3, .1).at((0, 0, 9.4)) + pane(outline(4.6, 2.3, 1, 10), GLS).at((0, 0, 9.4)) + sum((bar(.1, 2.2, .1, WHT, x, 10.4) for x in (-1.1, 0, 1.1)), Geo()) + bar(4.4, .1, .1, WHT, 0, 10.3)
    for s in (-1, 1): g += balus(4.6, H + 1.0, C, .4, 1.2).at((s * 6.4, 0, 0)) + slab(-.6, .6, H + 1, H + 2.5, .9, C, y=.6, c=.05).at((s * 9.1, 0, 0)) + torus(.42, .11, S, (s * 3.1, -.02, 12.6), (90, 0, 0), 12, 5)
    # portico
    for x in (-4.6, -1.7, 1.7, 4.6): g += lathe([(.5, .62), (.75, .62), (.85, .48), (5.6, .42), (5.7, .5), (5.8, .44), (6.3, .7), (6.45, .72)], C, 14).at((x, -3.2, 0))
    g += box((12, 4.4, .5), STON, (0, -2.1, .25), bevel=.05, seg=1) + box((11.2, 3.9, .9), C, (0, -1.95, 6.9), bevel=.05, seg=1) + box((11.9, 4.3, .25), C, (0, -2.0, 7.45), bevel=.05, seg=1) + from_poly([(x, y, z) for y in (0, -4.0) for x, z in ((-5.9, 7.55), (5.9, 7.55), (0, 9.1))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], C, sharp=20) + sum((bar(6.35, .2, .4, COPR, 0, 0).at(rot=(0, s * 14.7, 0)).at((s * 3.0, -3.8, 8.42)) for s in (-1, 1)), Geo())
    g += door(2.4, 4.6, C, TIMBER, 0, TIMBER2).at((0, -.05, .3))
    # tower
    T = Geo(); b = lambda w, z0, z1, m=C: box((w, w, z1 - z0), m, (0, 4.2, (z0 + z1) / 2), bevel=.06, seg=1)
    T += b(7.6, H, H + 5.6) + b(8.6, H + 5.6, H + 6.0) + b(9.0, H + 6.0, H + 6.3) + b(7.0, H + 6.3, H + 17) + b(7.8, H + 17, H + 17.4) + b(8.4, H + 17.4, H + 17.8)
    side = Geo() + win(1.9, 2.2, C, TIMBER2, 0, 0, None, .22, .3).at((0, -3.8, H + 2)) + win(2.0, 4.2, C, TIMBER2, 0, 0, C, .2, .3).at((0, -3.5, H + 7.6)) + sum((bar(1.9, .08, .08, TIMBER, 0, H + 8 + .5 * q, -3.45) for q in range(8)), Geo())
    for s in (-1, 1): side += lathe([(0, .3), (.2, .24), (4.2, .2), (4.5, .34)], C, 8).at((s * 1.6, -3.7, H + 7.4)) + tile(1.0, .35, .3, S, s * 3.0, H + 13.1, -3.5, .06)
    side += slab(-2.2, 2.2, H + 12.0, H + 12.4, .5, C, y=-3.5, c=.05) + torus(2.3, .22, C, (0, -3.55, H + 14.3), (90, 0, 0), 18, 5, 180) + clock_face(1.25, C, Mat('#46566a', .3), WHT).at((0, -3.55, H + 14.3))
    T += sum((side.at(rot=(0, 0, 90 * k)).at((0, 4.2, 0)) for k in (0, 1, 3)), Geo())
    oct_ = lambda pr, m, bands=None: lathe(pr, m, 8, bands=bands, sharp=20).at((0, 0, 0), (0, 0, 22.5)).at((0, 4.2, H))
    T += oct_([(17.8, 4.0), (18.6, 3.5), (19.2, 3.1)], COPR2) + oct_([(19.2, 3.0), (20.6, 3.0)], TIMBER2) + oct_([(20.5, 3.3), (20.9, 4.3), (21.7, 4.75), (22.6, 4.5), (23.2, 3.6), (23.7, 2.0), (24.4, 1.45), (27, 1.0), (33, .16)], COPR) + blob(.4, GOLD, (0, 4.2, H + 33.2), 10) + star5(.95).at((0, 4.2, H + 34.4))
    a.node('body', g + T); a.save(ao=.42, ao_dist=2, ground=True)
def star5(r): return stand(extrude(star(8, r, r * .45), .16, GOLD, .03, 1))

# ------------------------------------------------------------------ street furniture
def lamp_g():
    """Curled green lamp post with a copper shade; the lantern hangs over -Y."""
    g = lathe([(0, .52), (.35, .52), (.42, .44), (1.05, .36), (1.12, .42), (1.25, .42), (1.32, .3), (1.55, .26), (1.62, .16), (4.6, .125), (4.65, .2), (4.8, .2), (4.86, .11), (7.0, .085)], LGREEN, 14) + sum((bar(.07, .62, .04, LGREEN2, 0, .74, -.4).at(rot=(0, 0, 45 * k)) for k in range(8)), Geo())
    P = lambda *p: [(0, -y, z) for y, z in p]
    g += tube(P((0, 6.9), (0, 7.6), (.12, 8.35), (.5, 8.95), (1.05, 9.15), (1.6, 8.95), (1.85, 8.45), (1.65, 8.0), (1.25, 7.95), (1.08, 8.25), (1.22, 8.5)), .075, LGREEN, 7, 4) + tube(P((0, 7.1), (-.16, 7.0), (-.12, 6.8)), .05, LGREEN, 5, 3)
    g += tube(P((.05, 7.75), (.42, 8.25), (.85, 8.5), (1.22, 8.5)), .05, LGREEN, 5, 3) + cyl((0, -1.48, 7.98), (0, -1.48, 7.6), .05, LGREEN, seg=6)
    L = lathe([(0, .1), (-.1, .24), (-.26, .28), (-.34, .3), (-.42, .56), (-.5, .62), (-.55, .6), (-.55, .3)], COPPER, 24, caps=False) + lathe([(-.5, .34), (-.7, .33), (-.92, .22), (-1.02, 0)], MILK, 16); g += L.at((0, -1.48, 7.62), scale=1.12)
    # flower basket
    g += lathe([(3.72, .2), (3.85, .62), (4.1, .74)], IRON, 10); rng = random.Random(3)
    g += crown(.92, (PLUM, PLUM2, PLUM), 120, .42, 3, (1, 1, .62), PLUM).at((0, 0, 4.32)); P = []; D = []
    for i in range(12):
        t = 2 * pi * i / 12 + rng.uniform(-.15, .15); L = rng.choice((.35, .6, 1.0, 1.35)); c = (math.cos(t), math.sin(t))
        for q in range(int(L / .13) + 2): e = .86 + rng.uniform(-.07, .09); P.append((c[0] * e, c[1] * e, 4.05 - q * .13)); D.append((c[0], c[1], .35))
    g += leaves(P, D, .32, (LIME, LIME, satin('#86bb2c')), rng)
    for i in range(13): t = 2 * pi * i / 13; e = rng.uniform(.45, .85); g += blob(.1, REDF, (e * math.cos(t), e * math.sin(t), 4.32 + .56 * math.sqrt(max(.1, 1 - (e / 1.0) ** 2)) + .06), 6)
    return g
def lamp(): a = Asset('bp_lamp'); a.node('body', lamp_g()); a.save(ground=True)
def bollard():
    a = Asset('bp_bollard'); a.node('body', lathe([(0, .16), (.06, .15), (.75, .13), (.77, .17), (.84, .17), (.86, .13), (1.02, .13), (1.04, .17), (1.1, .17), (1.2, .13), (1.26, .06), (1.28, 0)], LGREEN, 12)); a.save(ground=True)
def hexwall():
    """Honeycomb of coloured wooden hexagons with plants. Seen from both sides; 6 m long."""
    a = Asset('bp_hexwall'); g = Geo(); r = .56; rng = random.Random(21); dx = r * 1.5; dz = r * math.sqrt(3); hts = [2, 3, 3, 2, 2, 3, 3, 2]
    ring = np.array(ngon(6, r)); inn = np.array(ngon(6, r - .07))
    for c, h in enumerate(hts):
        for k in range(h):
            m = HX[(c * 2 + k * 3 + (c * k) % 2) % 5]; m2 = HX[(c + k * 2 + 1) % 5]; x = (c - 3.5) * dx; z = dz * (k + .5 + (.5 if c % 2 else 0)); shut = (k == 0 and c % 3 != 1) or rng.random() < .12; d = .34
            A, B, Ci, Di = _at(ring, -d), _at(ring, d), _at(inn, -d), _at(inn, d); mid = (A + np.roll(A, -1, 0)) / 2 * [1, 0, 1]; q = lambda U, V: np.stack([U, np.roll(U, -1, 0), np.roll(V, -1, 0), V], 1)
            h_ = quads(q(A, B), m, mid) + quads(q(A, Ci), m, (0, -1, 0)) + quads(q(B, Di), m, (0, 1, 0))
            if shut: h_ += pane([tuple(p) for p in inn], m2, -d + .06) + pane([tuple(p) for p in inn], m2, -d + .06).at(rot=(0, 0, 180))
            else: h_ += quads(q(Ci, Di), m2, -mid)
            g += h_.at((x, 0, z))
            if not shut and rng.random() < .75: g += tuft(.32, (LEAFD, LEAFM, LIME), 3, c * 7 + k, .7, 5).at((x, -.05, z - .16))
    g += sum((bar(r, .1, .5, IRON, (c - 3.5) * dx, .05, .25) for c in range(0, 8, 2)), Geo()) + sum((bar(r * .5, r * .86, .5, IRON, (c - 3.5) * dx, .24, .25) for c in range(1, 8, 2)), Geo())
    a.node('body', g); a.save(ground=True)
def canopy(name, fab, post, W=7.0, D=3.2):
    """Terrace roof on two posts, high side at +Y; bulbs hang along the edge."""
    a = Asset(name); z1, z0 = 3.55, 3.0; v = [(-W/2, D/2, z1), (W/2, D/2, z1), (W/2, -D/2, z0), (-W/2, -D/2, z0), (W/2, -D/2, z0 - .5), (-W/2, -D/2, z0 - .5), (W/2, D/2, z1 - .4), (-W/2, D/2, z1 - .4)]
    g = from_poly(v, [(0, 1, 2, 3), (3, 2, 4, 5), (0, 1, 6, 7)], fab, sharp=20, solidify=.06) + sum((from_poly([(s*W/2, D/2, z1), (s*W/2, -D/2, z0), (s*W/2, -D/2, z0-.35), (s*W/2, D/2, z1-.35)], [(0, 1, 2, 3)], fab, solidify=.05) for s in (-1, 1)), Geo())
    for x in (-W/2 + .5, W/2 - .5): g += box((.16, .16, 3.2), post, (x, 0, 1.6), bevel=.02, seg=1) + box((.3, 2.4, .1), post, (x, 0, .05), bevel=.02, seg=1) + bar(.1, .1, D - .2, post, x, 3.1, D/2 - .1)
    P = [(-W/2 + W * i / 8, -D/2 + .12, z0 - .06) for i in range(9)]
    for i in range(8): x = (P[i][0] + P[i+1][0]) / 2; g += tube([P[i], (x, P[i][1], z0 - .55), P[i+1]], .025, IRON, 4, 3) + cyl((x, P[i][1], z0 - .5), (x, P[i][1], z0 - .64), .06, IRON, seg=6) + blob(.12, WARM2, (x, P[i][1], z0 - .74), 7)
    a.node('body', g); a.save(ground=True)
def canopy_a(): canopy('bp_canopy_a', CANV, STON)
def canopy_b(): canopy('bp_canopy_b', CANV2, IRON)
def tableset():
    """Bistro table with two chairs, along X."""
    a = Asset('bp_table'); g = lathe([(.76, .46), (.8, .48), (.84, .46), (.84, 0)], CANV, 14) + cyl((0, 0, 0), (0, 0, .76), .05, IRON, seg=6) + lathe([(0, .28), (.05, .26), (.08, .05)], IRON, 10) + cyl((.1, .1, .84), (.1, .1, 1.0), .07, HX[2], seg=8) + blob(.1, REDF, (.1, .1, 1.06), 6)
    def chair(m):
        c = box((.5, .5, .08), m, (0, 0, .5), bevel=.03, seg=1) + sum((cyl((x * .8, y * .8, .48), (x, y, 0), .03, TIMBER, seg=5) for x in (-.24, .24) for y in (-.24, .24)), Geo())
        return c + tube([(.24, -.24, .5), (.3, -.24, .95), (.32, 0, 1.1), (.3, .24, .95), (.24, .24, .5)], .035, TIMBER, 5, 3) + box((.05, .36, .4), m, (.28, 0, .78), bevel=.02, seg=1)
    g += chair(HX[0]).at((.85, 0, 0)) + chair(HX[1]).at((-.85, 0, 0), (0, 0, 180)); a.node('body', g); a.save(ground=True)
def tree():
    """Loose street tree in a square of paving."""
    a = Asset('bp_tree'); g = tube([(0, 0, 0), (.06, 0, 1.2), (-.06, .05, 2.4), (.05, 0, 3.6)], [.2, .15, .13, .08], TIMBER2, 8, 3) + sum((tube([(0, 0, 2.2), (.6 * math.cos(t), .6 * math.sin(t), 3.0), (1.1 * math.cos(t), 1.1 * math.sin(t), 3.7)], [.09, .06, .04], TIMBER2, 5, 3) for t in (.4, 2.5, 4.6)), Geo())
    M = (LEAFD, LEAFM, soft('#5a9a3c'))
    for i, (x, y, z, r) in enumerate(((0, 0, 4.7, 1.45), (1.15, .3, 4.0, 1.05), (-1.1, .5, 4.1, 1.1), (-.2, -1.1, 4.0, 1.05), (.3, .2, 5.7, .95))): g += crown(r, M, 62, .62, i, (1, 1, .85), LEAFD).at((x, y, z))
    g += box((1.6, 1.6, .06), IRON, (0, 0, .03), bevel=0); a.node('body', g); a.save(ao_dist=.9, ground=True)
def potplant():
    a = Asset('bp_pot'); g = lathe([(0, .27), (.5, .36), (.52, .41), (.62, .41), (.62, .34), (.56, .3), (.56, 0)], POT, 12) + cyl((0, 0, .5), (0, 0, 1.1), .04, TIMBER2, seg=5) + tuft(.62, (LEAFM, LEAFD, LIME), 11, 5, 1.0, 6).at((0, 0, 1.4)); a.node('body', g); a.save(ground=True)
def umbrella():
    a = Asset('bp_umbrella'); g = cyl((0, 0, 0), (0, 0, 3.2), .05, TIMBER, seg=6) + box((.8, .8, .12), STON, (0, 0, .06), bevel=.03, seg=1) + lathe([(2.35, 1.75), (2.55, 1.78), (3.25, .1), (3.32, 0)], [CANV, CANV], 8, sharp=20, caps=False) + lathe([(2.5, 1.7), (3.2, .1)], CANV, 8, sharp=20, caps=False) + blob(.07, GOLD, (0, 0, 3.36), 6); a.node('body', g); a.save(ground=True)
def board():
    """Café A-board with a drawn cup."""
    a = Asset('bp_board'); f = box((.9, .08, 1.4), TIMBER, (0, 0, .72), bevel=.02, seg=1) + box((.74, .04, 1.2), DARKIN, (0, -.04, .74), bevel=0) + lbl('MA', .3, CANV, 0, 1.12, -.07, .03) + stand(extrude([(-.2, .12), (-.14, -.12), (.14, -.12), (.2, .12)], .04, CANV, .01, 1)).at((0, -.07, .66)) + torus(.08, .02, CANV, (.23, -.07, .68), (90, 0, 0), 10, 4); a.node('body', f.at(rot=(-9, 0, 0)).at((0, -.24, 0)) + f.at(rot=(-9, 0, 0)).at((0, -.24, 0)).at(rot=(0, 0, 180))); a.save(ground=True)
def stoneball():
    a = Asset('bp_ball'); a.node('body', blob(.42, STON, (0, 0, .4), 16)); a.save(ground=True)

ALL = {f.__name__: f for f in (white, brick, sand, modern, grey, redcream, pink, church, lamp, bollard, hexwall, canopy_a, canopy_b, tableset, tree, potplant, umbrella, board, stoneball)}
if __name__ == '__main__':
    import time
    for n, f in ALL.items():
        if want(n): t = time.time(); f()
    if len(sys.argv) < 2: write_blend('budapest', 1.2)
