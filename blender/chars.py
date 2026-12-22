"""The eight drivers. Each sits with its hips at the origin, facing -Y, hands near (0, -.36, .27)."""
from kit import *
from kit import _spline, sculpt as _sculpt

def sculpt(*a, **k):
    """kit.sculpt without the hair-thin triangles that paint borders can leave; they collapse on export and crash the .blend writer."""
    g = _sculpt(*a, **k); e = np.linalg.norm(g.P - np.roll(g.P, 1, 1), axis=2).min(1) > 4e-5; return Geo(g.P[e], g.N[e], [m for m, x in zip(g.M, e) if x])

def eyes(a, x, y, z, w=.052, h=.075, gap=None, parent='head', col='#17151d', tilt=0, shine=True, yaw=14):
    """Glossy oval eyes with a highlight; the node is squashed vertically to blink."""
    g = Geo()
    for s in (-1, 1):
        e = ball((w, .03, h), Mat(col, .12), seg=16)
        if shine: e += ball((w*.34, .012, h*.28), glow('#ffffff', .6), (-.32*w, -.027, h*.36), seg=8) + ball((w*.18, .01, h*.14), glow('#ffffff', .5), (.35*w, -.027, -h*.35), seg=6)
        g += e.at((s*x, 0, 0), (0, s*tilt, s*yaw))
    a.node('eyes', g, (0, y, z), parent)
def limb(a, name, mat, hand_mat, s, shoulder, hand, r=.062, hr=.078, elbow=None, hand_geo=None):
    """Arm with its pivot at the shoulder."""
    sh = Vector(shoulder); h = Vector(hand) - sh; e = (Vector(elbow) - sh) if elbow else h * .5 + Vector((s*.07, .02, -.05))
    g = sculpt(join(cap((0, 0, 0), e, r*1.05, r*.95), cap(e, h, r*.95, r*.85), k=.03), mat, 260, res=30)
    g += hand_geo.at(h) if hand_geo else sculpt(join(ell((hr*.9, hr, hr*.85), h), ell((hr*.32, hr*.4, hr*.5), h + Vector((-s*hr*.55, -.01, hr*.62))), k=.02), hand_mat, 300, res=26)
    a.node(name, g, shoulder, 'body')
def shoes(mat, sole, x=.15, y=-.50, z=.02, r=.085):
    f = sculpt(join(ell((r, r*1.45, r*.9), (0, -.02, .02)), ell((r*.8, r*.8, r), (0, .06, .06)), k=.05), mat, 360, [(half(2, -.035), sole)], res=26)
    return f.at((x, y, z), (-38, 0, 8)) + f.at((-x, y, z), (-38, 0, -8))
def legs(mat, x=.13, r=.082, knee=(.17, -.29, .12), foot=(.15, -.46, .02)):
    return sculpt(join(cap((x*.8, -.02, .06), knee, r*1.1, r), cap(knee, foot, r, r*.85), k=.03), mat, 340, res=30).both()

def fennel():
    """Fennel, a quick-witted desert fox with enormous ears and a flight scarf."""
    a = Asset('fennel'); F = soft('#f4a34d'); C = soft('#fff1d8'); D = soft('#7a3f22'); J = satin('#1f7f8c'); JT = satin('#f7d154'); P = soft('#ffb3a1')
    torso = join(ell((.185, .15, .2), (0, .01, .16)), ell((.15, .125, .15), (0, 0, .34)), k=.08)
    g = sculpt(torso, J, 900, [(both_of(ell((.03, .3, .4), (0, -.15, .24)), half(1, 0)), JT), (half(2, .045), JT)])
    g += legs(J) + shoes(D, WHITE) + torus(.115, .055, paint('#e8503a'), (0, -.005, .455), (8, 0, 0), 22, 9)
    g += sculpt(path([(.06, .1, .45), (.12, .24, .47), (.10, .38, .43)], [.045, .055, .03], .02), paint('#e8503a'), 260, res=26)
    a.node('body', g); 
    head = join(ell((.245, .215, .2), (0, 0, .16)), ell((.13, .12, .1), (.13, -.06, .1)).sym(.05), k=.08); muz = join(ell((.095, .13, .075), (0, -.2, .1)), ell((.05, .06, .045), (0, -.3, .115)), k=.05); H = join(head, muz, k=.07)
    cheek = join(ell((.15, .2, .125), (.135, -.17, .055)).sym(0), ell((.1, .3, .085), (0, -.25, .06)), k=.03)
    h = sculpt(H, F, 2300, [(cheek, C)], res=72) + ball((.04, .032, .03), BLACK, (0, -.345, .145), seg=14)
    h += tube([(-.05, -.292, .072), (0, -.318, .058), (.05, -.292, .072)], .0075, D, 6, 4) 
    for s in (-1, 1): h += sculpt(cap((-.032, 0, 0), (.032, 0, .012), .012, .008), D, 60, res=14).at((s*.1, -.186, .282), (0, -s*14, s*18), (s, 1, 1))
    h += sculpt(join(cap((0, -.12, .33), (0, -.06, .43), .045, .012), cap((.03, -.1, .33), (.07, -.05, .40), .035, .01), cap((-.03, -.1, .33), (-.06, -.04, .405), .035, .01), k=.03), F, 260, res=30)
    a.node('head', h, (0, -.01, .47), 'body'); eyes(a, .105, -.185, .185)
    ear = both_of(ell((.115, .06, .29), (0, 0, .2)), half(2, .5)); inner = ell((.07, .055, .2), (0, -.05, .19))
    e = sculpt(ear, F, 520, [(inner, P), (Sdf(lambda p: .37 - p[..., 2] + .04*np.sin(p[..., 0]*60)*.4, (-1,)*3, (1,)*3), D)], res=48)
    for s, n in ((-1, 'ear_R'), (1, 'ear_L')): a.node(n, e.at((0, 0, -.04), scale=(s, 1, 1)), (s*.155, .0, .30), 'head', (0, s*24, s*8))
    limb(a, 'arm_R', J, C, -1, (-.15, -.02, .37), (-.13, -.37, .28)); limb(a, 'arm_L', J, C, 1, (.15, -.02, .37), (.13, -.37, .28))
    t = sculpt(path([(0, 0, 0), (0, .16, .04), (.02, .30, .16), (.03, .36, .32)], [.05, .095, .12, .05], .06), F, 620, [(Sdf(lambda p: .235 - p[..., 2] + .02*np.sin(np.arctan2(p[..., 0], p[..., 1]-.33)*7), (-1,)*3, (1,)*3), C)], res=48)
    a.node('tail', t, (.06, .12, .1), 'body', (0, 0, -18)); a.node('hat', None, (0, .015, .32), 'head', (-6, 0, 0), .94); a.save()

# ------------------------------------------------------------------ helpers for the other drivers
FN = lambda f: Sdf(f, (-9,) * 3, (9,) * 3)                 # wrap a plain function as a paint mark
def hit(S, x, z, y0=-.9):
    """Where a ray from the front meets a solid: keeps faces and buttons exactly on the surface."""
    p = np.array([x, y0, z], float)
    for _ in range(90): p[1] += max(-.02, float(S(p[None])[0])) * .8
    return p[1]
def stroke(S, pts, r, mat, seg=6, res=4, sink=.3):
    """Line drawn on the front of a solid through (x, z) points."""
    P = _spline([(x, 0, z) for x, z in pts], res, False); rr = r if isinstance(r, (int, float)) else max(r)
    return tube([(p.x, hit(S, p.x, p.z) - rr * (1 - 2 * sink), p.z) for p in P], r, mat, seg, 1)
def smile(cz, w, h, c=.35, cx=0, y=-.02):
    """Open crescent mouth as a paint region: 2w wide, h deep, corners lifted by c*h."""
    def f(p):
        x = (p[..., 0] - cx) / w; z = (p[..., 2] - cz) / h; q = x * x
        return np.maximum(np.maximum(z - c * q, -1 + (1 + c) * q - z) * h * .7, p[..., 1] - y)
    return FN(f)
def dent(S, m, d=.02, w=.012):
    """Press the region m into the surface by d (negative d raises it)."""
    def f(p): t = np.clip(-m(p) / w + .5, 0, 1); return S(p) + d * t * t * (3 - 2 * t)
    e = max(0, -d); return Sdf(f, S.lo - e, S.hi + e)
def look(w, h, iris, ir, pr, ry=.05, aim=(0, 0), white='#ffffff', tris=420):
    """Cartoon eyeball: white, iris, pupil and two highlights, facing -Y."""
    d = lambda r, k=1.: FN(lambda p: np.maximum(np.hypot(p[..., 0] - aim[0], (p[..., 2] - aim[1]) / k) - r, p[..., 1] + .001))
    e = ell((w, ry, h)); G = lambda c: Mat(c, .12)
    at = lambda x, z: (x, hit(e, x, z, -.5) , z)
    g = sculpt(e, G(white), tris, [(d(ir, 1.08), G(iris)), (d(pr, 1.12), G('#17131f'))], res=44)
    return g + ball((pr*.5, .008, pr*.55), glow('#ffffff', .6), at(aim[0] - pr*.5, aim[1] + pr*.65), seg=10) + ball((pr*.24, .007, pr*.26), glow('#ffffff', .5), at(aim[0] + pr*.55, aim[1] - pr*.6), seg=8)
def shins(mat, marks=(), r=.082, x=.13, knee=(.17, -.29, .12), foot=(.15, -.46, .02), r2=None, tris=360):
    return sculpt(join(cap((x*.8, -.02, .06), knee, r*1.1, r), cap(knee, foot, r, r2 or r*.85), k=.03), mat, tris, marks, res=34).both()
def feet(mat, toe, n=3, x=.155, y=-.49, z=.03, r=.082, toe_r=.034, tilt=-48, tris=420, splay=8, claw=None):
    """Bare feet with round toes."""
    T = [((i - (n - 1) / 2) * r * 1.6 / n * 1.22, -r * (1.5 - .12 * abs(i - (n - 1) / 2)), r * .05) for i in range(n)]
    f = sculpt(join(ell((r, r * 1.45, r * .78)), *[ell((toe_r, toe_r * 1.35, toe_r * 1.1), t) for t in T], k=.012), mat, tris, [(join(*[ell((toe_r * 1.25,) * 3, (t[0], t[1] - .012, t[2])) for t in T], k=0), toe)], res=36)
    if claw: f += sum(cyl((t[0], t[1] - toe_r * .8, t[2]), (t[0], t[1] - toe_r * 1.9, t[2] - .004), toe_r * .5, claw, 0, 7) for t in T)
    return f.at((x, y, z), (tilt, 0, splay)) + f.at((-x, y, z), (tilt, 0, -splay))
def belt(S, z, r, mat, flat=.55, n=22, c=(0, 0), tilt=0, seg=6):
    """Band hugging a solid at height z."""
    Q = []
    for i in range(n):
        d = np.array([math.cos(2 * pi * i / n), math.sin(2 * pi * i / n), 0.]); t = .6
        for _ in range(60): t -= float(S((np.array([*c, z]) + d * t + [0, 0, tilt * d[1] * t])[None])[0]) * .8
        Q.append((c[0] + d[0] * t, c[1] + d[1] * t, z + tilt * d[1] * t))
    return tube([Vector((c[0], c[1], q[2])).lerp(Vector(q), 1 - .55 * r / math.hypot(q[0] - c[0], q[1] - c[1])) for q in Q], r, mat, seg, 1, closed=True)
def squash(S, k): k = np.array(k, float); return Sdf(lambda p: S(p * k) / k.max(), S.lo / k, S.hi / k)

def patch(S, frm, r, mat, n=12, lift=.003):
    """Round spot laid on a solid. frm is a point outside it; the ray goes straight in along the longest horizontal axis."""
    p = np.array(frm, float); k = 0 if abs(p[0]) > .55 else 1; d = np.zeros(3); d[k] = -np.sign(p[k])
    for _ in range(90): p += d * max(-.02, float(S(p[None])[0])) * .8
    gr = lambda q: np.array([float(S((q + e)[None])[0] - S((q - e)[None])[0]) for e in np.eye(3) * 2e-3]); N = gr(p); N /= np.linalg.norm(N); u = np.cross(N, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(N, u); v = []
    for R, l in ((0, lift), (.55, lift), (.9, lift), (1., -.004)):
        for i in range(n if R else 1):
            q = p + (u * math.cos(2 * pi * i / n) + w * math.sin(2 * pi * i / n)) * r * R; m = gr(q); m /= np.linalg.norm(m); q = q - m * float(S(q[None])[0]); v.append(q + m * l)
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in (0, 1) for i in range(n)]
    g = from_poly(v, f, mat, sharp=180); c = (g.N.mean((0, 1)) @ N); return g if c > 0 else Geo(g.P[:, ::-1].copy(), -g.N[:, ::-1], g.M)
def patch_flat(mat, r, loc): return lathe([(0, r), (.004, r * .9), (.006, 0)], mat, 12).at(loc, (90, 0, 0))
def fur(c, r, rows, L, w, lean, seed=1, keep=lambda b: True):
    """Clumps growing out of an ellipsoid and hanging down. rows: (elevation in degrees, count, length factor)."""
    rng = np.random.default_rng(seed); out = []; c = np.array(c); r = np.array(r)
    for j, (el, n, k) in enumerate(rows):
        for i in range(n):
            az = 2 * pi * (i + .5 * (j % 2) + rng.uniform(-.16, .16)) / n; e = math.radians(el + rng.uniform(-5, 5)); d = np.array([math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e)]); b = c + r * d * .90
            if not keep(b): continue
            v = d / r; v /= np.linalg.norm(v); v = v * (1 - lean) + np.array([0, 0, -1.]) * lean * math.cos(e) + v * .3 * abs(math.sin(e)); v /= np.linalg.norm(v); t = b + v * L * k * rng.uniform(.9, 1.15); out.append(cap(tuple(b), tuple(t), w, w * .2))
    return out
def from_tube(Q, rs, mats, seg=9, closed=False, flat=1.):
    """Pipe with one radius per ring and one material per step (repeating)."""
    g = tube(Q, 1., mats[0], seg, 1, closed); n = len(Q); Q = [Vector(q) for q in Q]
    T = [((Q[(i + 1) % n] - Q[i - 1]) if closed else (Q[min(n - 1, i + 1)] - Q[max(0, i - 1)])).normalized() for i in range(n)]; up = Vector((0, 0, 1)) if closed or abs(T[0].z) < .7 else Vector((0, 1, 0)); v = []; f = []; idx = []; nr = (up - T[0] * up.dot(T[0])).normalized()
    for i in range(n):
        nr = (nr - T[i] * nr.dot(T[i])).normalized(); B = T[i].cross(nr)
        for j in range(seg): t = 2 * pi * j / seg; v.append(Q[i] + (nr * math.cos(t) * flat + B * math.sin(t)) * rs[i])
    for i in range(n if closed else n - 1):
        for j in range(seg): p, q = i * seg, ((i + 1) % n) * seg; f.append((p + j, p + (j + 1) % seg, q + (j + 1) % seg, q + j)); idx.append(i % len(mats))
    if not closed: f += [tuple(range(seg)), tuple((n - 1) * seg + j for j in range(seg))]; idx += [0, (n - 2) % len(mats)]
    return from_poly(v, f, list(mats), idx, sharp=50)
def ribs(pts, r, mats, closed=False, flat=1., n=None, seg=9):
    """Chunky knitted band: ribs all along, coloured in stripes of two ribs."""
    if closed: Q = pts
    else: P = _spline(pts, 12, False); n = n or 21; Q = [P[round(i * (len(P) - 1) / (n - 1))] for i in range(n)]
    return from_tube(Q, [r if i % 2 else r * .84 for i in range(len(Q))], [m for m in mats for _ in range(2)], seg, closed, flat)
def rock(size, mat, seed=0, ch=.24, bevel=.012, jit=.05):
    """Chiselled boulder: a box with uneven corners knocked off."""
    from scipy.spatial import ConvexHull
    rng = np.random.default_rng(seed); h = np.array(size) / 2; pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array([sx, sy, sz]); c = h * s * (1 - rng.uniform(0, jit * 2, 3))
                for k in range(3): q = c.copy(); q[k] -= s[k] * h.min() * 2 * ch * rng.uniform(.6, 1.25); pts.append(q)
    pts = np.array(pts); H = ConvexHull(pts); return from_poly(pts, [tuple(map(int, f)) for f in H.simplices], mat, bevel=bevel, seg=1, sharp=25)
def ghit(g, x, z, y0=-2):
    """Front surface of a mesh at (x, z)."""
    P = g.P.reshape(-1, 3); b = BVHTree.FromPolygons(P.tolist(), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(g.P))]); return b.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))[0].y
def rrect(w, h, r, n=4): return [(sx * (w / 2 - r) + r * math.cos(t), sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for t in np.linspace(a0, a0 + pi / 2, n + 1)]
def moss(B, mat, tris): return sculpt(join(*[ell(q[3:], q[:3]) for q in B], k=.02), mat, tris, res=34)
def daisy(petal, heart, r, n=6): return ring_of(n, lambda i: ball((r * .46, r * .30, r * .12), petal, (r * .60, 0, 0), (0, -14, 0), 6)) + ball((r * .30, r * .30, r * .20), heart, (0, 0, r * .04), seg=8)
def tentacle(P, R, side, mat, cup, n=7, seg=8, res=3):
    """Tapered arm with a row of suckers underneath. side is the axis it curls about."""
    Q = _spline(P, 12, False); m = len(Q); g = tube(P, R, mat, seg, res) + ball(R[-1] * 1.0, mat, P[-1], seg=8); side = Vector(side)
    for i in range(n):
        u = .24 + .74 * (i / (n - 1)) ** .9; k = min(m - 2, int(u * (m - 1))); T = (Q[k + 1] - Q[k - 1]).normalized(); N = side.cross(T).normalized(); w = u * (len(R) - 1); j = min(len(R) - 2, int(w)); f = w - j; r = R[j] + (R[j + 1] - R[j]) * f * f * (3 - 2 * f); c = r * .52
        g += lathe([(-.006, c), (.009, c * .92), (.003, c * .5), (.003, 0)], cup, 8, caps=False, sharp=60).xf(Matrix.Translation(Q[k] + N * (r - .002)) @ N.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    return g

def lotl():
    """Lotl, a sunny pink axolotl who never goes anywhere without a swim ring."""
    a = Asset('lotl'); K = soft('#ff93bb'); B = soft('#ffe0e8'); M = soft('#e3266f'); M2 = soft('#ff5d95'); S = soft('#f2669d'); T = satin('#14a3b8'); Y = paint('#ffcf33'); W = WHITE
    torso = join(ell((.17, .14, .19), (0, .01, .15)), ell((.125, .11, .14), (0, 0, .35)), k=.09)
    g = sculpt(torso, K, 460, [(both_of(ell((.105, .3, .3), (0, -.16, .3)), half(1, 0)), B), (half(2, .115), T)])
    g += shins(K, [(half(1, -.255, -1), T)], .078, r2=.06, tris=260) + feet(K, M2, 3, r=.078, toe_r=.030, tris=240)
    ring = sculpt(tor(.205, .066), Y, 400, [(FN(lambda p: np.sin(np.arctan2(p[..., 1], p[..., 0]) * 5 + .4) * .1 - .012), W)], res=60).at((0, -.045, .235), (-7, 0, 0), (1.02, .86, .95))
    g += ring + lathe([(0, .02), (.018, .018), (.022, .013), (.036, .013), (.04, 0)], T, 10, loc=(.125, -.215, .315), rot=(28, 20, 0))
    a.node('body', g)
    H = join(ell((.285, .2, .182), (0, .01, .185)), ell((.205, .14, .1), (0, -.10, .115)), k=.09); mouth = smile(.138, .135, .088, .42, y=-.1)
    H2 = dent(H, mouth, .022); face = both_of(ell((.26, .3, .125), (0, -.2, .075)), half(1, .02))
    SP = [(.07, -.5, .325, .026), (-.05, -.5, .325, .018), (-.115, -.5, .305, .022), (.03, .5, .30, .038), (.14, .5, .24, .032), (-.11, .5, .27, .036), (.02, .5, .2, .028), (-.17, .5, .19, .024), (-.05, .5, .13, .022), (.1, .5, .14, .018)]
    h = sculpt(H2, K, 1270, [(face, B), (mouth, Mat('#8c1440', .5)), (both_of(mouth, ell((.08, .3, .05), (0, -.2, .056))), Mat('#ff6f86', .45))], res=84) + sum(patch(H, q[:3], q[3], S) for q in SP)
    for s in (-1, 1):
        x, z = s*.045, .205; h += ball((.009, .007, .006), M, (x, hit(H, x, z) + .002, z), seg=8)
        x, z = s*.205, .135; h += patch(H, (x, -.9, z), .030, M2)
        h += tube([(s*.125, hit(H, s*.125, .303) - .003, .303), (s*.165, hit(H, s*.165, .304) - .003, .304), (s*.20, hit(H, s*.20, .283) - .003, .283)], [.006, .009, .005], M, 6, 4)
    a.node('head', h, (0, -.01, .45), 'body'); ex, ez = .168, .218; eyes(a, ex, hit(H, ex, ez) + .004, ez, .04, .054, yaw=32)
    def frond(L, ang, back):
        d = Vector((math.cos(math.radians(ang)), back, math.sin(math.radians(ang)))).normalized(); up = Vector((-d.z, 0, d.x)).normalized(); C = [d * (L * t) + up * (L * .20 * math.sin(t * 2.4) * (1 if ang > 10 else -.2)) for t in np.linspace(0, 1, 6)]
        q = tube(C, [.034, .031, .027, .022, .017, .010], M2, 7, 1)
        for i in range(8):
            t = .14 + .86 * i / 7; k = t * 5; j = min(4, int(k)); p = C[j].lerp(C[j + 1], k - j); e = (C[j + 1] - C[j]).normalized(); n = Vector((-e.z, 0, e.x)).normalized(); l = .088 * (1 - .45 * t)
            for s in ((-1, 1) if i < 7 else (0,)):
                v = (e * (.75 if s else 1) + n * s).normalized(); q += tube([p, p + v * l * .55 + e * .004, p + v * l + e * .02], [.013, .019, .005], M, 4, 1)
        return q
    gill = frond(.235, 58, .28) + frond(.25, 20, .42).at((.01, .0, -.045)) + frond(.19, -16, .4).at((-.005, 0, -.095))
    for s, n in ((-1, 'ear_R'), (1, 'ear_L')): a.node(n, gill.at((0, 0, 0), scale=(s, 1, 1)), (s*.245, .05, .245), 'head')
    limb(a, 'arm_R', K, K, -1, (-.115, -.02, .37), (-.13, -.37, .28), .05, .07); limb(a, 'arm_L', K, K, 1, (.115, -.02, .37), (.13, -.37, .28), .05, .07)
    pts = [(0, 0, 0), (.17, .10, -.02), (.29, .13, .09), (.33, .13, .27)]; core = path(pts, [.075, .062, .045, .02], .05); q = [(x, y * 3.2, z) for x, y, z in pts]
    fin = squash(path(q + [(.31, .13*3.2, .36)], [.07, .10, .115, .085, .02], .06), (1, 3.2, 1)); a.node('tail', sculpt(join(core, fin, k=.02), M2, 460, [(core.grow(.022), K)], res=48), (.1, .08, .05), 'body')
    a.node('hat', None, (0, .02, .315), 'head', (-5, 0, 0), 1.02); a.save()

def bellows(pts, r, mat, n=12, seg=9, dip=.68):
    P = _spline(pts, 10, False); m = 2 * n + 1; Q = [P[round(i * (len(P) - 1) / (m - 1))] for i in range(m)]; return tube(Q, [r if i % 2 == 0 else r * dip for i in range(m)], mat, seg, 1)
def hexbolt(r, mat): return (extrude(ngon(6, r), r*.7, mat, r*.12, 1, loc=(0, 0, r*.3)) + lathe([(0, r*1.35), (r*.18, r*1.35), (r*.28, r*1.2), (r*.28, 0)], mat, 14))

def bolt():
    """Bolt, a cheerful pocket robot with a glass face and a light-bulb idea on top."""
    a = Asset('bolt'); U = paint('#2563eb'); C = paint('#fff1d6'); Y = paint('#ffc21f'); D = DARK; G = glow('#5ff4ff', .95); O = paint('#ff7a2f')
    g = box((.40, .30, .33), U, (0, 0, .195), bevel=.085, seg=4) + box((.405, .305, .15), C, (0, 0, .015), bevel=.055, seg=3) + belt(rbox((.39, .29, .3), .085, (0, 0, .1)), .083, .010, D, n=32, seg=5)
    g += box((.27, .03, .20), C, (0, -.145, .215), bevel=.014, seg=2) + extrude([(.015, .07), (-.045, -.012), (-.008, -.012), (-.02, -.075), (.045, .014), (.008, .014), (.035, .07)], .02, Mat('#ffb300', .3, 0, .3), .005, 1, loc=(0, -.163, .215), rot=(90, 0, 0))
    for x in (-.115, .115):
        for z in (.135, .295): g += lathe([(0, .013), (.006, .013), (.011, .008), (.012, 0)], CHROME, 8, loc=(x, -.158, z), rot=(90, 0, 0))
    g += cyl((0, 0, .32), (0, 0, .375), .13, C, .12, 20, .012) + bellows([(0, 0, .36), (0, 0, .46)], .085, D, 3, 14)
    for s in (-1, 1):
        g += bellows([(s*.11, -.10, .05), (s*.15, -.2, .095), (s*.17, -.32, .10), (s*.155, -.42, .04)], .06, D, 9); g += ball((.074, .06, .074), Y, (s*.172, -.295, .13), seg=14)
        boot = sculpt(join(rbox((.165, .24, .13), .055, (0, -.03, 0)), ell((.075, .075, .10), (0, .05, .05)), k=.04), U, 300, [(half(2, -.032), C)], res=34); g += boot.at((s*.155, -.49, .025), (-40, 0, s*8))
        g += lathe([(-.03, .085), (0, .09), (.03, .08), (.04, .06), (.04, 0)], Y, 18, 'X', bands=[0]*4).at((s*.185, -.01, .275), scale=(s, 1, 1))
    a.node('body', g)
    sq_ = rbox((.54, .40, .41), .125); h = box((.53, .40, .39), U, (0, 0, .205), bevel=.115, seg=5) + belt(sq_, 0, .0085, D, n=36, seg=5).at((0, .045, .205), (90, 0, 0))
    h += extrude(rrect(.47, .325, .085, 5), .07, C, .02, 3, (0, -.185, .205), (90, 0, 0)) + extrude(rrect(.41, .265, .06, 5), .06, Mat('#0e1530', .06), .012, 2, (0, -.200, .205), (90, 0, 0))
    h += tube([(-.062, -.2325, .148), (-.035, -.2325, .118), (0, -.2325, .108), (.035, -.2325, .118), (.062, -.2325, .148)], .0095, G, 8, 4)
    for s in (-1, 1):
        h += ball((.026, .006, .014), glow('#ff6fa8', .7), (s*.148, -.229, .138), seg=10)
        h += (lathe([(-.02, .095), (.02, .095), (.034, .082), (.034, .055)], C, 22, 'X') + lathe([(.02, .06), (.045, .06), (.056, .046), (.056, 0)], Y, 18, 'X') + hexbolt(.02, CHROME).at((.054, 0, 0), (0, 90, 0))).at((s*.262, .0, .205), scale=(s, 1, 1))
        for z in (.09, .32): h += lathe([(0, .017), (.007, .017), (.013, .01), (.014, 0)], CHROME, 10, loc=(s*.262, .115, z), rot=(0, s*90, 0))
    for i in range(3): h += box((.15, .02, .024), D, (0, .197, .15 + i*.05), bevel=.008)
    h += box((.036, .02, .026), glow('#ff5a4a', .8), (.12, .195, .25), bevel=.008) + box((.036, .02, .026), glow('#6dff8a', .8), (.12, .195, .20), bevel=.008)
    a.node('head', h, (0, -.01, .44), 'body')
    e = Geo()
    for s in (-1, 1): e += sculpt(ell((.033, .009, .054)), G, 160, res=26).at((s*.092, 0, 0)) + ball((.011, .004, .016), glow('#ffffff', 1), (s*.092 - .010, -.0065, .024), seg=8)
    a.node('eyes', e, (0, -.232, .235), 'head')
    an = lathe([(0, .03), (.012, .03), (.02, .02), (.03, .016), (.03, 0)], Y, 14) + tube([(0, 0, .02), (.012, .005, .08), (.02, .01, .155)], .009, CHROME, 8, 4) + lathe([(-.03, .02), (-.012, .027), (0, .027)], CHROME, 12, loc=(.022, .01, .175)) + ball((.048, .048, .052), glow('#ff7a00', .4), (.024, .01, .218), seg=16)
    a.node('wob_antenna', an, (.225, .03, .345), 'head', (0, 22, 0))
    def hand(s):
        q = lathe([(-.045, .055), (-.035, .062), (0, .062), (.012, .05)], Y, 16, 'Y', loc=(0, .05, -.005)); return q + sculpt(join(ell((.062, .062, .066)), cap((-s*.02, -.045, .02), (-s*.055, -.05, .035), .026, .024), cap((0, -.03, .045), (-s*.03, -.01, .085), .024, .022), k=.018), C, 320, res=30)
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        sh = Vector((s*.215, -.01, .275)); hd = Vector((s*.13, -.37, .28)) - sh; q = ball(.062, U, (s*.012, 0, 0), seg=14) + bellows([(0, 0, 0), (s*.045, -.09, -.05), (s*.045, -.20, -.06), (s*.0, -.28, -.03), tuple(hd + Vector((0, .05, -.005)))], .045, D, 11, 8) + hand(s).at(hd)
        a.node(n, q, tuple(sh), 'body')
    a.node('hat', None, (0, .01, .372), 'head', (-3, 0, 0), 1.06); a.save()

def zizi():
    """Zizi, a one-eyed stargazer on a gap year from a very small moon."""
    a = Asset('zizi'); V = soft('#a066f5'); V2 = soft('#7a3fd6'); V3 = soft('#c9a2ff'); L = satin('#b9ee2f'); W = paint('#fff6e6'); O = paint('#ff8a2a'); G = glow('#d6ff4a', .9)
    t = join(ell((.175, .145, .19), (0, .01, .15)), ell((.135, .115, .14), (0, 0, .34)), k=.08); 
    g = sculpt(t, L, 560, res=60) + belt(t, .155, .02, O) + box((.075, .03, .055), W, (0, hit(t, 0, .155) - .014, .155), bevel=.012)
    g += shins(L, (), .08); boot = sculpt(join(ell((.088, .125, .078), (0, -.02, .02)), cap((0, .06, .05), (0, .075, .10), .07, .075), k=.04), W, 330, [(half(2, -.022), O)], res=36) + torus(.073, .02, O, (0, .079, .118), (-12, 0, 0), 14, 6)
    for s in (-1, 1): g += boot.at((s*.155, -.49, .02), (-42, 0, s*8))
    g += torus(.135, .042, W, (0, -.005, .445), (6, 0, 0), 24, 9) + ring_of(8, lambda i: lathe([(0, .016), (.009, .013), (.014, 0)], O, 8).at((0, -.173, 0), (90, 0, 0)), off=22.5).at((0, -.005, .449), (6, 0, 0))
    y = hit(t, 0, .29); g += box((.15, .035, .105), W, (0, y - .004, .285), (14, 0, 0), .014) 
    for x, c in ((-.045, '#ff4f7b'), (0, '#ffd028'), (.045, '#35d6ff')): g += lathe([(0, .015), (.008, .015), (.014, .008), (.015, 0)], glow(c, .8), 10, loc=(x, y - .024, .305), rot=(104, 0, 0))
    g += box((.10, .012, .018), Mat('#2b2540', .3), (0, y - .017, .262), (14, 0, 0), .005)
    a.node('body', g)
    E = (0, -.145, .262); H0 = join(ell((.275, .215, .19), (0, .01, .25)), ell((.165, .15, .13), (0, -.02, .10)), k=.12); H1 = join(H0, ell((.143, .10, .143), (0, -.13, .262)), k=.03)
    mouth = smile(.098, .07, .056, .45, y=-.05); H = dent(H1, mouth, .016)
    SP = [(.185, -.5, .345, .018), (.215, -.5, .30, .013), (-.195, -.5, .335, .02), (.02, .5, .29, .042), (.12, .5, .33, .028), (-.09, .5, .35, .034), (-.12, .5, .21, .030), (.08, .5, .2, .024), (.02, .5, .395, .026), (-.19, .5, .28, .022), (.2, .5, .25, .022), (-.02, .5, .14, .020)]
    h = sculpt(H, V, 1750, [ (mouth, Mat('#4a1670', .5)), (both_of(mouth, ell((.042, .3, .03), (0, -.2, .046))), Mat('#ff7aa8', .45))], res=84) + sculpt(both_of(ell((.139, .124, .139), E), FN(lambda p: (.366 - p[..., 2] - 2.6 * p[..., 0]**2) * .8)), V2, 300, res=44) + sum(patch(H, q[:3], q[3], V2) for q in SP)
    for s in (-1, 1): h += patch(H, (s*.132, -.6, .122), .024, Mat('#ff7ad1', .7))
    a.node('head', h, (0, -.01, .455), 'body'); a.node('eyes', look(.128, .128, '#19c7a4', .078, .046, .115, (0, -.012), tris=520), E, 'head')
    an = tube([(0, 0, -.02), (.035, .0, .08), (.055, .01, .16), (.10, .0, .225)], [.024, .017, .013, .012], V, 8, 4) + ball(.052, glow('#c4f22a', .55), (.115, -.002, .25), seg=16)
    for s, n in ((-1, 'ear_R'), (1, 'ear_L')): a.node(n, an.at(scale=(s, 1, 1)), (s*.185, .03, .375), 'head', (0, s*8, 0))
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        q = Vector((s*.13, -.37, .28)) - Vector((s*.145, -.02, .365)); limb(a, n, L, W, s, (s*.145, -.02, .365), (s*.13, -.37, .28), .06, .078)
        d = Vector((-s*.32, -.85, .22)).normalized(); a.nodes[-1]['geo'] += torus(.052, .016, O, rot=(0, 0, 0), seg=14, seg2=6).xf(Matrix.Translation(q - d*.062) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    a.node('hat', None, (0, .03, .385), 'head', (-10, 0, 0), .98); a.save()

def nimbus():
    """Nimbus, a shy yeti who knits. The scarf is his fourth this winter."""
    a = Asset('nimbus'); F = soft('#cfe6ff'); F2 = soft('#b4d3f3'); K = soft('#7793b5'); K2 = soft('#5f7b9f'); H1 = satin('#fff0cf'); R = soft('#f2a01e'); R2 = soft('#d9395f')
    T0 = ell((.255, .165, .225), (0, -.005, .165)); keep = lambda b: b[1] < .11 and not (b[1] < -.05 and abs(b[0]) < .15 and b[2] < .22)
    tf = join(join(T0, ell((.17, .13, .12), (0, 0, .37)), k=.06), *fur((0, -.005, .165), (.255, .165, .225), [(48, 9, .8), (20, 12, 1), (-8, 12, 1), (-34, 10, .8)], .115, .042, .72, 3, keep), k=.022)
    g = sculpt(tf, F, 1500, [(ell((.125, .2, .125), (0, -.17, .13)), F2)], res=76)
    lg = join(cap((.12, -.04, .05), (.19, -.26, .10), .105, .095), cap((.19, -.26, .10), (.17, -.41, .035), .095, .09), *[cap((.18 + .085 * math.cos(t), -.38, .05 + .085 * math.sin(t)), (.18 + .125 * math.cos(t), -.455, .045 + .115 * math.sin(t)), .034, .008) for t in np.linspace(0, 2 * pi, 8)[:-1]], k=.022)
    g += sculpt(lg, F, 560, res=46).both() + feet(K, K2, 3, x=.175, y=-.50, z=.025, r=.092, toe_r=.034, tris=260)
    nk = ell((.175, .15, .12), (0, -.005, .40)); g += ribs([(.185 * math.cos(t), -.01 + .155 * math.sin(t), .415 + .018 * math.sin(t)) for t in np.linspace(0, 2 * pi, 37)[:-1]], .058, [R, R, R2], closed=True)
    g += ribs([(.075, -.165, .41), (.095, -.215, .36), (.105, -.232, .30), (.11, -.237, .24), (.115, -.235, .185)], .052, [R, R, R2], flat=.42, n=17)
    for i in range(4): g += tube([(.079 + i*.024, -.235, .19), (.077 + i*.026, -.243, .155)], [.012, .009], R2, 5, 1)
    a.node('body', g)
    c = (0, .015, .225); r = (.245, .20, .225); hb = join(ell(r, c), ell((.17, .10, .155), (0, -.115, .185)), k=.05)
    nof = lambda b: not (b[1] < -.07 and abs(b[0]) < .15 and b[2] < .345)
    tuft = [cap((.0, -.10, .40), (.035, -.165, .455), .045, .010), cap((-.06, -.10, .39), (-.10, -.175, .425), .040, .009), cap((.065, -.09, .39), (.125, -.155, .415), .040, .009), cap((-.02, -.02, .43), (-.035, -.05, .51), .045, .010), cap((.05, .0, .42), (.095, .01, .485), .040, .009)]
    side = [cap((s*.19, -.075, z), (s*(.275 + .02*k), -.115, z - .075), .044, .009) for s in (-1, 1) for k, z in enumerate((.27, .19, .115))]
    hf = join(hb, *fur(c, r, [(55, 8, .75), (28, 11, 1), (2, 12, 1.05), (-24, 11, 1)], .115, .044, .66, 7, nof), *tuft, *side, k=.022)
    face = join(ell((.088, .3, .088), (.062, -.2, .235)).sym(0), ell((.15, .3, .10), (0, -.2, .145)), k=.03); face = both_of(face, half(1, -.06)); mouth = smile(.125, .088, .05, .5, y=-.1)
    h = sculpt(dent(hf, mouth, .018), F, 2550, [(face, K), (mouth, Mat('#2c3557', .5))], res=88)
    h += ball((.034, .024, .022), Mat('#3d5273', .3), (0, hit(hb, 0, .19) - .008, .19), seg=12) + box((.030, .022, .036), Mat('#fffdf2', .25), (.034, hit(hb, .034, .10) + .004, .108), (0, 6, 0), .009, 2, (.8, .8))
    for s in (-1, 1):
        h += sculpt(join(*[cap((x - .012, 0, 0), (x + .02, -.012, .022 - abs(x) * .3), .018, .007) for x in (-.03, 0, .028)], k=.012), F, 130, res=24).at((s*.084, hit(hb, .084, .322) - .010, .322), (0, s*14, s*10), (s, 1, 1))
        h += patch(hb, (s*.128, -.9, .155), .026, Mat('#a78bc0', .8))
        q = _spline([(0, 0, -.03), (.04, -.005, .04), (.065, -.02, .10), (.055, -.045, .155)], 3, False); h += from_tube(q, [.052 * (1 - .84 * (i / 9) ** 1.2) * (1 + (.05 if i % 2 else -.05)) for i in range(10)], [H1, H1, H1, H1, H1, soft('#c98f4a')], 9).at((s*.175, .02, .375), (0, s*14, 0), (s, 1, 1))
    a.node('head', h, (0, -.01, .43), 'body'); eyes(a, .082, hit(hb, .082, .245) + .004, .245, .040, .052, yaw=16)
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        sh = Vector((s*.215, -.02, .325)); hd = Vector((s*.13, -.37, .28)) - sh; el = Vector((s*.085, -.13, -.10)); w = el.lerp(hd, .66)
        af = join(cap((0, 0, 0), el, .085, .078), cap(el, w, .078, .068), *[cap(tuple(el.lerp(w, t) + Vector((s*.045, 0, -.02))), tuple(el.lerp(w, t) + Vector((s*.075, .055, -.09))), .034, .008) for t in (0, .45, .9)], cap((s*.04, 0, 0), (s*.10, .03, -.10), .045, .010), cap((s*.03, -.05, -.01), (s*.105, -.05, -.115), .042, .010), k=.022)
        a.node(n, sculpt(af, F, 560, res=44) + sculpt(join(ell((.072, .078, .07)), cap((0, -.02, .04), (-s*.045, -.03, .07), .028, .025), k=.02), K, 260, res=26).at(hd), tuple(sh), 'body')
    a.node('hat', None, (0, .03, .375), 'head', (-6, 0, 0), 1.02); a.save()

def honk():
    """Honk, a decorated flying ace. Ask about the medals; everyone else has."""
    a = Asset('honk'); W = soft('#fbfaf5'); W2 = soft('#dfe6ee'); O = satin('#ff8f1c'); O2 = satin('#e8701a'); J = Mat('#8b4a26', .42); J2 = Mat('#6d3519', .45); CR = soft('#ffe9c4'); BR = metal('#e8b64a', .25); SC = satin('#2fa4e7')
    t = join(ell((.195, .155, .19), (0, .0, .15)), ell((.13, .115, .13), (0, .0, .33)), k=.09); g = sculpt(t, J, 520, [(half(2, .045), W)], res=56) + belt(t, .055, .026, J2, n=26)
    g += stroke(t, [(0, .10), (0, .2), (0, .32), (0, .40)], .009, BR, 5, 3)
    for s in (-1, 1):
        g += box((.075, .022, .07), J2, (s*.095, hit(t, s*.095, .15) - .002, .15), (0, 0, s*24), .01) + lathe([(0, .009), (.006, .009), (.008, 0)], BR, 8).at((s*.095, hit(t, s*.095, .165) - .013, .165), (90, 0, s*24))
        kn, ft = (s*.15, -.27, .115), (s*.15, -.42, .02); g += sculpt(join(cap((s*.09, -.04, .055), kn, .085, .055), k=0), W, 200, res=28) + tube([(s*.135, -.24, .105), kn, (s*.15, -.35, .07), ft], [.034, .036, .030, .032], O, 8, 3)
        web = join(*[cap((0, .02, 0), (x, -.17 + abs(x) * .35, 0), .030, .022) for x in (-.085, 0, .085)], k=.02); web = join(web, squash(ell((.075, .10, .075), (0, -.07, 0)), (1, 1, 5)), k=.02); g += sculpt(web, O, 250, res=40).at((s*.155, -.435, .015), (-52, 0, s*10))
    # medal and wing badge on the chest
    x = .085; g += lathe([(0, .024), (.006, .024), (.010, .017), (.010, 0)], BR, 12).at((x, hit(t, x, .275) - .004, .262), (80, 0, 22)) + box((.022, .008, .04), paint('#e8413a'), (x, hit(t, x, .30) - .003, .302), (14, 0, 22), .003, 1)
    g += ring_of(11, lambda i: ball((.054, .050, .048), CR, (.112, 0, 0), seg=7)).at((0, .002, .412), (3, 0, 0), (1.12, 1.06, 1.1)); a.node('body', g)
    hd = join(ell((.148, .16, .138), (0, -.03, .435)), ell((.10, .09, .085), (0, -.10, .39)), k=.05); S = join(path([(0, 0, -.05), (0, .035, .10), (0, .035, .24), (0, -.01, .38)], [.098, .080, .074, .085], .05), hd, k=.06)
    h = sculpt(S, W, 1000, res=80); cp = hd.grow(.018); edge = FN(lambda p: np.minimum(.515 - p[..., 2] - .25 * (p[..., 1] + .1), np.maximum(-.035 - p[..., 1], .33 + .35 * np.maximum(p[..., 1], 0) - p[..., 2])))
    h += sculpt(both_of(cp, edge), J, 640, res=70)
    for s in (-1, 1):
        ear = [(-.045, .525), (-.045, .46), (-.045, .39), (-.02, .335), (.03, .335), (.07, .37)]; Q = []
        for y, z in ear:
            u = .4
            for _ in range(60): u -= max(-.02, float(cp(np.array([[u, y, z]]))[0])) * .8
            Q.append((s*u, y, z))
        h += tube(Q, .015, CR, 6, 2) + lathe([(-.012, .05), (.008, .05), (.016, .04), (.016, 0)], J2, 16, 'X').at((s*.158, .015, .415), (0, 0, s*4), (s, 1, 1))
    top = [(x, hit(cp, x, .535 - x*x*1.2), .535 - x*x*1.2) for x in np.linspace(-.118, .118, 7)]; h += tube(top, .015, CR, 6, 2)
    h += belt(cp, .535, .013, J2, 1, 26, (0, -.0), .10, 6)
    for s in (-1, 1): h += (lathe([(-.02, .058), (.012, .060), (.022, .054), (.020, .046), (.010, .045)], BR, 20, caps=False) + lathe([(.006, .046), (.014, .034), (.018, 0)], Mat('#1c5f78', .06), 18) + ball((.012, .02, .004), glow('#dff7ff', .5), (-.016, .016, .0165), (0, 0, 40), 8)).at((s*.062, hit(cp, .062, .535) + .004, .545), (52, 0, s*18))
    h += cyl((-.02, hit(cp, 0, .535) - .02, .548), (.02, hit(cp, 0, .535) - .02, .548), .010, BR, seg=8)
    bk = join(ell((.066, .125, .030), (0, -.255, .405), (-4, 0, 0)), ell((.056, .06, .046), (0, -.18, .415)), ell((.05, .03, .022), (0, -.36, .408)), k=.04); lo = ell((.05, .105, .018), (0, -.235, .355), (14, 0, 0))
    h += sculpt(bk, O, 380, res=44) + sculpt(lo, O2, 180, res=30) + ball((.030, .07, .012), Mat('#e8486a', .5), (0, -.23, .372), (12, 0, 0), 10)
    for s in (-1, 1): h += ball((.004, .012, .005), O2, (s*.036, -.245, .428), (0, s*35, 0), 6)
    Z = 1.13; a.node('head', h.at(scale=Z), (0, 0, .40), 'body'); eyes(a, .088*Z, (hit(S, .088, .452) + .003)*Z, .452*Z, .040, .056, yaw=34)
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        sh = Vector((s*.15, -.01, .345)); hh = Vector((s*.13, -.37, .28)) - sh; e = Vector((s*.10, -.13, -.09)); d = (hh - e).normalized()
        q = sculpt(join(cap((0, 0, 0), e, .068, .068), cap(e, tuple(e.lerp(hh, .30)), .068, .070), k=.03), J, 260, res=30)
        cu = e.lerp(hh, .34); q += torus(.058, .026, CR, seg=14, seg2=7).xf(Matrix.Translation(cu) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
        fe = [cap(tuple(hh + Vector((0, .05, 0))), tuple(hh + Vector(v)), .040, .022) for v in ((-s*.050, -.055, .065), (-s*.045, -.085, .015), (-s*.02, -.075, -.045))]; tr = [cap(tuple(e.lerp(hh, u)), tuple(e.lerp(hh, u) + Vector((s*(.075 - .02*k), .06, -.105 + .012*k))), .036, .016) for k, u in enumerate((.50, .70, .92))]
        q += sculpt(join(cap(tuple(cu), tuple(hh), .055, .058), *fe, *tr, k=.018), W, 520, res=44); a.node(n, q, tuple(sh), 'body')
    sc = tube([(0, 0, 0), (.05, .07, .03), (.12, .13, .0), (.20, .17, .05), (.27, .19, .02)], [.030, .045, .052, .056, .048], SC, 9, 3, flat=.32) + tube([(0, 0, 0), (.03, .06, -.02), (.10, .11, -.07), (.15, .14, -.05)], [.028, .038, .045, .040], SC, 9, 3, flat=.32)
    a.node('wob_scarf', sc, (.07, .10, .44), 'body'); a.node('hat', None, (0, .02, .59), 'head', (-12, 0, 0), .90); a.save()

def tuk():
    """Tuk, a hillside that stood up one morning. Very gentle, very good at corners."""
    a = Asset('tuk'); S1 = Mat('#a39c92', .85); S2 = Mat('#8a837b', .85); S3 = Mat('#bab3a6', .85); DK = Mat('#3a3633', .8); M = soft('#5fa832'); M2 = soft('#427f24'); M3 = soft('#8cc84a'); G = glow('#ffa100', .45); PK = soft('#ff8fb0'); Y = satin('#ffd23e')
    b = rock((.50, .29, .33), S1, 3).at((0, 0, .245)); g = b + rock((.42, .28, .17), S2, 5).at((0, 0, .02))
    fy = lambda G_, x, z: ghit(G_, x, z)
    sp = [(.075 * math.cos(t) * (1 - t / 8.6), .235 + .075 * math.sin(t) * (1 - t / 8.6)) for t in np.linspace(.6, 7.4, 16)]; g += tube([(x, fy(b, x, z) - .002, z) for x, z in sp], [.014] * 14 + [.012, .010], G, 6, 1)
    for x, z in ((.13, .20), (-.13, .25), (.12, .31), (-.12, .17)): g += ball((.014, .008, .014), G, (x, fy(b, x, z), z), seg=8)
    for s in (-1, 1):
        g += rock((.18, .26, .165), S1, 11 + s).at((s*.15, -.16, .085), (12, 0, s*8)) + rock((.165, .20, .15), S2, 21 + s).at((s*.175, -.345, .085), (-26, 0, s*4)) + rock((.20, .13, .215), S3, 31 + s).at((s*.165, -.475, .055), (-24, 0, s*6))
        g += moss([(s*.17, -.30, .165, .055, .06, .022), (s*.19, -.36, .155, .045, .045, .02), (s*.14, -.27, .155, .035, .04, .018)], M2, 170)
    a.node('body', g)
    hd = rock((.48, .36, .30), S1, 8, .22).at((0, .005, .215)); jw = rock((.40, .32, .13), S3, 14).at((0, -.035, .075)); h = hd + jw
    h += rock((.43, .085, .085), S2, 17, .3).at((0, -.185, .325), (8, 0, 0))
    ex, ez = .108, .222; ey = min(ghit(hd, ex, ez), ghit(hd, -ex, ez), ghit(hd, .06, ez), ghit(hd, .15, ez))
    for s in (-1, 1): h += extrude(rrect(.115, .115, .034), .02, DK, .004, 1, (s*ex, ey - .002, ez), (90, 0, 0)) + patch_flat(PK, .024, (s*.150, ghit(jw, s*.150, .100) - .003, .100))
    ms = [(-.075, .105), (-.045, .080), (0, .070), (.045, .080), (.075, .105)]; my = min(ghit(jw, x, z) for x, z in ms); h += tube([(x, my + .001, z) for x, z in ms], [.011, .012, .013, .012, .011], DK, 6, 3)
    cr = [(.20, .33), (.185, .29), (.205, .265), (.19, .235)]; h += tube([(x, ghit(hd, x, z) + .002, z) for x, z in cr], [.007, .006, .005, .002], DK, 5, 1)
    B = [(0, .02, .355, .20, .16, .060), (-.15, .02, .345, .10, .13, .055), (.15, .03, .345, .10, .13, .055), (-.19, -.09, .335, .07, .07, .045), (-.07, -.145, .372, .085, .065, .040), (.07, -.15, .368, .080, .06, .038), (.18, -.10, .338, .07, .07, .045), (-.235, .02, .29, .035, .09, .07), (.235, .04, .285, .035, .10, .08), (-.24, -.04, .235, .028, .04, .045), (.24, .09, .20, .028, .045, .05), (0, .18, .30, .17, .035, .075), (-.13, .185, .235, .06, .03, .06), (.10, .185, .20, .055, .03, .075), (.03, .185, .14, .035, .025, .05), (-.12, -.215, .345, .04, .03, .035), (.02, -.225, .345, .045, .03, .032), (.13, -.215, .335, .035, .028, .040)]
    rng = np.random.default_rng(4); base = join(*[ell(q[3:], q[:3]) for q in B], k=.03); tufts = []
    while len(tufts) < 72:
        q = B[rng.choice(len(B), p=MW)] if (MW := np.array([b[3] * b[4] + b[3] * b[5] + b[4] * b[5] for b in B]) / sum(b[3] * b[4] + b[3] * b[5] + b[4] * b[5] for b in B)) is not None else 0
        d = rng.normal(size=3); d[2] = abs(d[2]) * .8; d /= np.linalg.norm(d); c = np.array(q[:3]) + np.array(q[3:]) * d * .9
        if abs(float(base(c[None])[0])) < .02: tufts.append((tuple(c), rng.uniform(.026, .040)))
    h += sculpt(join(base, *[ell(r_, c) for c, r_ in tufts], k=.010), M, 2300, [(join(*[ell(r_ * .98, (c[0], c[1], c[2] + .012)) for c, r_ in tufts[::4]], k=0), M3)], res=88)
    for x, y, z, k in ((-.17, .135, .40, 1), (-.205, -.055, .385, .8), (.06, .213, .30, .9)): 
        n = Vector((x * .8, y * (3 if y > .2 else .8), .25 if y < .2 else .05)).normalized(); h += daisy(Mat('#fff7ea', .7), Y, .036 * k).xf(Matrix.Translation((x, y, z)) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    h += rock((.26, .22, .12), S2, 91).at((0, 0, .0)); a.node('head', h, (0, -.01, .435), 'body')
    e = Geo()
    for s in (-1, 1): e += extrude(rrect(.070, .080, .026), .018, G, .006, 2, (s*ex, 0, 0), (90, 0, 0)) + ball((.010, .004, .012), glow('#ffffff', .9), (s*ex - .013, -.010, .018), seg=8)
    a.node('eyes', e, (0, ey - .016, ez), 'head')
    lf = lambda s: sculpt(both_of(squash(ell((.075, .045, .045), (.07, 0, 0)), (1, 1, 3.6)), half(2, 1)), M, 130, res=30).at(rot=(0, -28, 0)).at(rot=(0, 0, 0 if s > 0 else 180))
    sprout = tube([(0, 0, -.03), (.006, 0, .05), (-.004, -.005, .12), (.012, -.012, .175)], [.014, .011, .010, .009], M2, 7, 3) + lf(1).at((0, 0, .055)) + lf(-1).at((0, 0, .075), (0, 0, 15)) + daisy(PK, Y, .062, 6).at((.014, -.018, .182), (38, 10, 0))
    a.node('wob_sprout', sprout, (.13, .03, .40), 'head', (0, 10, 0))
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        sh = Vector((s*.265, -.01, .335)); hh = Vector((s*.13, -.37, .28)) - sh; q = rock((.185, .22, .19), S2, 41 + s, .3).at((s*.02, 0, .005), (0, s*12, 0)) + rock((.135, .15, .14), S1, 51 + s).at((s*.045, -.125, -.075), (30, 0, 0)) + rock((.155, .185, .15), S3, 61 + s, .28).at((s*.0, -.235, -.07), (-8, 0, -s*28))
        q += rock((.125, .115, .12), S1, 71 + s, .3).at(tuple(hh + Vector((s*.0, .01, 0))), (0, 0, -s*12)) + rock((.05, .075, .055), S3, 81 + s, .3).at(tuple(hh + Vector((-s*.055, -.02, .045))), (0, 0, s*15))
        q += moss([(s*.02, .0, .095, .075, .08, .024), (s*.07, .01, .075, .045, .07, .035), (s*.0, -.06, .080, .045, .05, .024)], M, 230); a.node(n, q, tuple(sh), 'body')
    a.node('hat', None, (0, .01, .375), 'head', (-3, 0, 0), 1.12); a.save()

def olive():
    """Olive, an octopus with eight arms and one speed: flat out, but politely dressed."""
    a = Asset('olive'); K = Mat('#f2503f', .55); K2 = Mat('#c4313a', .55); SK = soft('#ffd3b0'); T = satin('#12a594'); Y = satin('#ffd23e')
    t = join(ell((.185, .15, .13), (0, 0, .09)), cap((0, 0, .15), (0, 0, .36), .145, .125), k=.08); g = sculpt(t, K, 400, res=46)
    legs_ = [([(.07, -.06, .05), (.125, -.22, .115), (.13, -.38, .055), (.125, -.50, .015), (.115, -.575, .085), (.115, -.53, .165), (.115, -.475, .145)], [.085, .078, .066, .054, .042, .030, .018], (1, 0, 0), 8), ([(.12, -.01, .05), (.24, -.13, .11), (.315, -.27, .06), (.34, -.39, -.005), (.350, -.47, .055), (.345, -.43, .13), (.340, -.375, .115)], [.08, .072, .060, .048, .036, .026, .016], (.93, -.37, 0), 7), ([(.13, .03, .06), (.26, .04, .03), (.325, .055, .08), (.350, .07, .19), (.330, .075, .285), (.295, .075, .29), (.285, .075, .235)], [.08, .070, .058, .048, .036, .025, .015], (0, -1, 0), 7)]
    for P, R, side, n in legs_: g += tentacle(P, R, side, K, SK, n).both()
    bow = join(cap((.025, 0, 0), (.095, -.004, .012), .020, .046), cap((.03, 0, 0), (.095, -.004, -.018), .018, .036), k=.02); by = hit(t, 0, .285) - .022
    g += sculpt(squash(bow, (1, 1.7, 1)), T, 220, res=36).both().at((0, by, .285), (6, 0, 0)) + sculpt(rbox((.045, .045, .055), .018), Y, 120, res=20).at((0, by - .010, .285))
    for x, z in ((.075, .025), (.105, -.012), (.06, -.022)):
        for s in (-1, 1): g += lathe([(0, .0085), (.003, .0075), (.004, 0)], Y, 7).at((s*x, by - .026 + (x-.1)*.05, .285 + z), (90, 0, 0))
    a.node('body', g)
    H0 = join(ell((.272, .238, .275), (0, .025, .385)), ell((.205, .175, .135), (0, -.03, .115)), k=.13); EX, EZ = .098, .228; H1 = join(H0, ell((.098, .08, .112), (EX, -.135, EZ)).sym(0), k=.035); mouth = smile(.100, .072, .048, .5, y=-.05); H = dent(H1, mouth, .014)
    h = sculpt(H, K, 1440, [(mouth, Mat('#6b1230', .5)), (both_of(mouth, ell((.034, .3, .024), (0, -.2, .060))), Mat('#ff8a9a', .45))], res=84)
    for x, y, z, r in ((.12, -.5, .50, .034), (-.07, -.5, .54, .026), (-.15, -.5, .47, .020), (.05, -.5, .60, .018), (.12, .5, .45, .044), (-.05, .5, .52, .052), (-.14, .5, .38, .036), (.03, .5, .36, .032), (.17, .5, .33, .024), (-.06, .5, .27, .024), (-.6, .06, .46, .040), (-.6, .0, .36, .024), (.6, .07, .42, .034), (.6, -.01, .50, .022)): h += patch(H, (x, y, z), r, K2)
    for s in (-1, 1): h += patch(H, (s*.152, -.6, .112), .026, Mat('#ff9d86', .7))
    for s in (-1, 1): h += sculpt(both_of(ell((.088, .075, .1025), (0, 0, 0)), FN(lambda p: (.068 - p[..., 2] - p[..., 0] * s * .10 - 2.2 * p[..., 0]**2) * .9)), K2, 230, res=36).at((s*EX, -.166, EZ), (0, 0, s*9))
    a.node('head', h, (0, -.005, .335), 'body')
    e = Geo()
    for s in (-1, 1): e += look(.080, .094, '#2bb673', .052, .034, .068, (-s*.010, -.004), tris=280).at((s*EX, 0, 0), (0, 0, s*9))
    a.node('eyes', e, (0, -.166, EZ), 'head')
    for s, n in ((-1, 'arm_R'), (1, 'arm_L')):
        P = [(0, 0, 0), (.085, -.07, -.06), (.085, -.20, -.10), (.02, -.30, -.075), (-.02, -.355, -.01), (-.045, -.33, .050), (-.045, -.28, .035)]; ar = tentacle(P, [.066, .060, .054, .050, .044, .030, .018], (1, .15, 0), K, SK, 6)
        a.node(n, ar if s > 0 else ar.mirror(), (s*.135, -.02, .275), 'body')
    a.node('hat', None, (0, .03, .555), 'head', (-5, 0, 0), 1.04); a.save()

if __name__ == '__main__':
    ALL = dict(fennel=fennel, lotl=lotl, bolt=bolt, zizi=zizi, nimbus=nimbus, honk=honk, tuk=tuk, olive=olive)
    for n, f in ALL.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('characters', 1.2)
