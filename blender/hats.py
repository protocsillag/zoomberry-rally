"""Ten silly hats. Node 'hat' has its origin at the centre of the opening's bottom, for a head opening of .2 m radius. Front faces -Y."""
from kit import *

def hat(key, geo, extra=()):
    a = Asset('hat_' + key); a.node('hat', geo)
    for n, g, loc, rot in extra: a.node(n, g, loc, 'hat', rot)
    a.save(ground=False)
def on(g, p, n): return g.xf(Matrix.Translation(p) @ Vector(n).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())      # stand +Z geometry on point p facing n
def ringpos(r, z, az): t = math.radians(az); return Vector((r * math.sin(t), -r * math.cos(t), z))      # az 0 is the front
def oval(prof, mat, seg=32, bands=None, k=1.12, sharp=50): return lathe(prof, mat, seg, bands=bands, sharp=sharp).at(scale=(1, k, 1))
def flower(r, petal, heart, n=6): return ring_of(n, lambda i: ball((r * .42, r * .32, r * .16), petal, (r * .58, 0, r * .05), (0, -16, 0), 7)) + ball((r * .32, r * .32, r * .24), heart, (0, 0, r * .08), seg=8)

def party():
    A = paint('#ff4f9a'); B = paint('#ffe14a'); C = paint('#23c2d6'); H = .46; R = .195; n = 36; m = 9; v = []; f = []; idx = []
    rad = lambda t: R * (1 - t) + .012
    for i in range(m + 1):
        for j in range(n): t = i / m; an = 2 * pi * j / n + t * 1.5; v.append((rad(t) * math.cos(an), rad(t) * math.sin(an), .01 + H * t))
    for i in range(m):
        for j in range(n): f.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); idx.append((j // 3) % 4 if (j // 3) % 2 == 0 else 1)
    idx = [{0: 0, 1: 1, 2: 2}[k] for k in idx]; g = from_poly(v, f, [A, B, C], idx)
    rng = np.random.default_rng(2); pom = Geo()
    for i in range(20): z = 1 - 2 * (i + .5) / 20; t = i * 2.4; q = math.sqrt(1 - z*z); d = Vector((q * math.cos(t), q * math.sin(t), z)); pom += on(lathe([(0, .024), (.052, .027), (.074, 0)], [soft('#fff8ec'), soft('#ff86bb'), soft('#fff8ec')][i % 3], 6, sharp=180, caps=False), d * .006, d)
    g += pom.at((0, 0, H + .045)); g += ring_of(16, lambda i: ball((.034, .024, .026), soft('#fff8ec'), (R + .004, 0, .014), seg=6))
    hat('party', g.at(rot=(-3, 5, 0)))
def crown():
    G = Mat('#ffbf24', .24, .6); V = soft('#a3204d'); n = 40; N = 5; v = []; f = []; h = lambda t: .135 + .105 * (abs(((t * N) % 1) - .5) * 2) ** 1.25
    for j in range(n):
        t = j / n; an = 2 * pi * t - pi / 2; c, s = math.cos(an), math.sin(an); z = h(t); o = .035 * z / .24
        for r, zz in ((.212, 0), (.212 + o, z), (.180 + o, z), (.184, 0)): v.append((r * c, r * s, zz))
    for j in range(n):
        a, b = j * 4, ((j + 1) % n) * 4
        for k in range(4): f.append((a + k, b + k, b + (k + 1) % 4, a + (k + 1) % 4))
    g = from_poly(v, f, G); g += torus(.206, .024, G, (0, 0, .022), seg=26, seg2=5) + torus(.213, .010, G, (0, 0, .088), seg=26, seg2=4)
    cols = ['#e8274b', '#1f8fe8', '#19b36b']
    for i in range(N):
        az = 360 * i / N; g += ball(.028, G, ringpos(.232, .262, az), seg=8); q = ringpos(.224, .125, az); d = Vector((q.x, q.y, .1 * .2)); c = Mat(cols[i % 3], .08)
        g += on(lathe([(-.01, .036), (.010, .036), (.014, .030)], G, 14, caps=False) + lathe([(.006, .031), (.018, .024), (.024, .012), (.024, 0)], c, 8, sharp=20), q, d)
        q = ringpos(.216, .055, az + 180 / N); g += on(lathe([(0, .016), (.010, .012), (.014, 0)], Mat('#fff6ea', .1), 8), q, (q.x, q.y, 0))
    g += lathe([(.03, .182), (.10, .178), (.155, .14), (.185, .075), (.195, 0)], V, 18, sharp=180); hat('crown', g)
def wizard():
    P = satin('#4b35c9'); Y = glow('#ffd84a', .35); B = paint('#ffb52e')
    pr = [(.00, .205), (.05, .20), (.12, .172), (.20, .140), (.28, .108), (.36, .078), (.43, .052), (.50, .030), (.55, .010), (.555, 0)]
    def bend(q):
        q = q.copy(); z = np.clip(q[:, 2] - .16, 0, None); q[:, 0] += 1.25 * z**2; q[:, 1] += .35 * z**2; q[:, 2] -= 1.0 * z**2 * (z > 0) * .9; q[:, 0] += .018 * np.sin(q[:, 2] * 40) * (z > 0); return q
    brim = [(.004, .19), (-.004, .28), (.000, .345), (.012, .362), (.022, .350), (.020, .28), (.03, .19)]
    st = lambda R: extrude(star(5, R, R * .46), .014, Y, .004, 1); g = oval(brim, P, 25, k=1.04).bend(lambda q: q + np.stack([0 * q[:, 0], 0 * q[:, 0], .018 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3) * (np.hypot(q[:, 0], q[:, 1]) / .36) ** 2], 1))
    c = lathe(pr, P, 24, sharp=60); c += lathe([(.022, .206), (.030, .214), (.068, .204), (.074, .194)], B, 30, caps=False)
    c += extrude(rrect_(.078, .066, .014), .018, metal('#fff0c0', .25), .005, 1, holes=()).at((0, -.212, .048), (78, 0, 0)) + extrude(rrect_(.046, .034, .008), .022, B, .003, 1).at((0, -.213, .048), (78, 0, 0))
    for az, z, R in ((-32, .15, .034), (28, .20, .028), (100, .14, .036), (165, .20, .036), (215, .12, .030), (-80, .21, .026), (62, .11, .02), (190, .30, .024), (-10, .30, .024)):
        r = float(np.interp(z, [p[0] for p in pr], [p[1] for p in pr])); q = ringpos(r + .001, z, az); c += on(st(R), q, (q.x, q.y, r * .38))
    g += c.bend(bend); tip = bend(np.array([[0, 0, .553]]))[0]; g += ball(.026, B, tuple(tip), seg=10); hat('wizard', g)
def rrect_(w, h, r, n=3): return [(sx * (w / 2 - r) + r * math.cos(t), sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for t in np.linspace(a0, a0 + pi / 2, n + 1)]
def propeller():
    cs = [paint(c) for c in ('#ef3f4e', '#ffd02e', '#2f8df0', '#35c46a')]; n = 32; k = 7; v = []; f = []; idx = []; R = .212
    for i in range(k + 1):
        e = pi / 2 * i / k
        for j in range(n): t = 2 * pi * j / n; r = R * math.cos(e) * (1 + .018 * abs(math.cos(t * 4)) * math.sin(2 * e)) if i < k else 0; v.append((r * math.cos(t), r * math.sin(t), .02 + .172 * math.sin(e)))
    for i in range(k):
        for j in range(n): f.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); idx.append((j // 4) % 4)
    g = from_poly(v, f, cs, idx, sharp=50) + torus(.208, .020, cs[2], (0, 0, .018), seg=32, seg2=8)
    peak = [Vector((r * math.sin(t), -r * math.cos(t) * 1.0, .020 - .10 * max(0, r - .2) - .02 * (abs(math.sin(t))) ** 2 * (r > .21))) for r in (.19, .25, .31, .335) for t in np.linspace(-.95, .95, 11) for r in [.19 + (r - .19) * math.cos(t / .95 * pi / 2 * .97) ** .6]]
    g += from_poly(peak, [(i*11+j, i*11+j+1, (i+1)*11+j+1, (i+1)*11+j) for i in range(3) for j in range(10)], cs[0], solidify=.018, bevel=.006, seg=1)
    g += cyl((0, 0, .18), (0, 0, .215), .030, cs[0], .022, 14) + cyl((0, 0, .20), (0, 0, .262), .009, CHROME, seg=8)
    bl = sculpt(ell((.088, .036, .009), (.092, 0, 0)), cs[1], 170, [(half(0, .125, -1), cs[0])], res=40).at(rot=(18, 0, 0)); p = bl + bl.at(rot=(0, 0, 180)) + ball((.026, .026, .022), cs[2], seg=12)
    hat('propeller', g, [('spin_prop', p, (0, 0, .268), (0, 0, 0))])
def top():
    K = Mat('#2b2350', .32); R = satin('#ff5a4d'); g = oval([(.010, .19), (.0, .24), (.004, .292), (.018, .304), (.030, .294), (.024, .25), (.022, .212), (.04, .200), (.16, .196), (.28, .214), (.318, .222), (.334, .214), (.336, .19), (.328, 0)], K, 34, k=1.05)
    g = g.bend(lambda q: q + np.stack([0*q[:, 0], 0*q[:, 0], np.where(np.hypot(q[:, 0], q[:, 1]) > .215, 1, 0) * (q[:, 2] < .05) * np.abs(q[:, 0]) ** 2 * .55], 1))
    g += oval([(.030, .202), (.036, .2085), (.092, .2065), (.098, .198)], R, 34, k=1.05); q = ringpos(.214, .078, 38); g += on(flower(.078, soft('#fff3df'), satin('#ffc52e'), 7), q + Vector((q.x, q.y, 0)) * .05, (q.x, q.y, .06))
    for a in (-24, 28): g += on(ball((.022, .058, .008), soft('#4fae3a'), (.048 if a > 0 else -.048, .052, .004), (0, 0, -a * 1.7), 8), q, (q.x, q.y, .02))
    hat('top', g.at(rot=(0, 4, 0)))
def chef():
    W = soft('#fffaf0'); W2 = soft('#efe6da'); g = lathe([(.0, .196), (.004, .206), (.10, .210), (.135, .214), (.14, .20)], W, 32, caps=False) + torus(.208, .010, satin('#ff5a4d'), (0, 0, .020), seg=32, seg2=6)
    puff = join(ell((.225, .225, .11), (0, 0, .235)), *[ell((.092, .092, .10), (.185 * math.cos(t), .185 * math.sin(t), .225 + .012 * math.sin(3 * t))) for t in np.linspace(0, 2 * pi, 9)[:-1]], *[ell((.085, .085, .075), (.085 * math.cos(t + .3), .085 * math.sin(t + .3), .315)) for t in np.linspace(0, 2 * pi, 5)[:-1]], k=.018)
    g += sculpt(join(puff, ell((.20, .20, .06), (0, 0, .15)), k=.03), W, 1160, res=64); g += ring_of(16, lambda i: box((.010, .012, .085), W2, (.211, 0, .082), bevel=0), off=11); hat('chef', g.at(rot=(-2, -5, 0)))
def viking():
    S = metal('#aeb8c6', .3); G = metal('#e9b04a', .28); I = Mat('#fff0d2', .4); T = Mat('#8a5a34', .6); g = lathe([(0, .212), (.03, .212), (.08, .205), (.13, .180), (.17, .138), (.195, .085), (.205, .03), (.206, 0)], S, 24, sharp=180)
    g += lathe([(-.012, .205), (-.008, .222), (.040, .222), (.046, .212)], G, 26) + ball((.028, .028, .030), G, (0, 0, .208), seg=8)
    arc = lambda d: tube([Vector((d.x * .214 * math.cos(e), d.y * .214 * math.cos(e), .006 + .204 * math.sin(e))) for e in np.linspace(.18, pi - .18, 11)], .016, G, 5, 1)
    g += arc(Vector((1, 0, 0))) + arc(Vector((0, 1, 0))) + ring_of(8, lambda i: lathe([(0, .013), (.008, .009), (.010, 0)], S, 6, caps=False).at((.220, 0, .017), (0, 90, 0)), off=22.5) + box((.050, .024, .085), G, (0, -.214, -.028), (4, 0, 0), .010, 2, (1.25, 1))
    for s in (-1, 1):
        q = _curve([(s*.19, 0, .085), (s*.27, -.005, .095), (s*.335, -.01, .155), (s*.35, -.015, .245), (s*.325, -.02, .32)], 3); n = len(q) - 1; g += tube(q, [.060 * (1 - (i / n) ** 1.5) + .004 for i in range(n + 1)], I, 9, 1) + on(lathe([(-.012, .066), (.020, .068), (.026, .058)], G, 13), (s*.198, 0, .086), (s, 0, .1)) + on(torus(.054, .008, T, seg=14, seg2=5), (s*.262, -.005, .094), (s, 0, .25))
    hat('viking', g)
def _curve(p, k):
    from kit import _spline
    return _spline(p, k, False)
def cowboy():
    B = soft('#b5713a'); D = Mat('#6b3517', .5); G = metal('#ffcf4a', .25)
    cr = cut(join(ell((.205, .235, .10), (0, 0, .055)), ell((.165, .205, .13), (0, .005, .13)), k=.05), join(cap((0, -.12, .292), (0, .14, .280), .062), cap((.155, -.20, .20), (.125, -.06, .265), .058), cap((-.155, -.20, .20), (-.125, -.06, .265), .058), k=.02), .03)
    g = sculpt(both_of(cr, half(2, .004, -1)), B, 800, res=60)
    n = 32; ring = [(.012, .17), (.0, .205), (-.004, .27), (.000, .33), (.010, .352), (.022, .346), (.020, .27), (.026, .19)]
    g += lathe(ring, B, n, caps=False, sharp=60).bend(lambda q: np.stack([q[:, 0] * (1 - .10 * np.clip((np.hypot(q[:, 0], q[:, 1]) - .2) / .15, 0, 1)), q[:, 1] * 1.14, q[:, 2] + 1.05 * np.clip(np.abs(q[:, 0]) - .185, 0, 1) ** 1.35 * 2.0 - .35 * np.clip(np.abs(q[:, 1]) - .2, 0, 1) ** 1.5], 1))
    bd = join(ell((.205, .235, .10), (0, 0, .055)), ell((.165, .205, .13), (0, .005, .13)), k=.05); Q = []
    for i in range(30):
        d = np.array([math.cos(2*pi*i/30), math.sin(2*pi*i/30), 0]); t = .5
        for _ in range(50): t -= float(bd((np.array([0, 0, .058]) + d*t)[None])[0]) * .8
        Q.append(tuple(np.array([0, 0, .058]) + d * (t + .001)))
    g += tube(Q, .019, D, 6, 1, closed=True); y = min(q[1] for q in Q); g += extrude(star(5, .046, .022), .016, G, .005, 1, (0, y - .020, .066), (82, 0, 0)) + ring_of(5, lambda i: ball(.009, G, (0, .046, 0), seg=6)).at((0, y - .020, .066), (82, 0, 0)); hat('cowboy', g)
def pineapple():
    Y = Mat('#ffb81f', .42); O = Mat('#d9821a', .5); G = soft('#3fa63a'); G2 = soft('#6cc84a'); H = .40; rad = lambda z: .222 * (1 - (abs(z - .15) / .27) ** 2.6 * .55 if z > .15 else 1 - .10 * ((.15 - z) / .15) ** 2)
    pr = [(z, rad(z) - .012) for z in np.linspace(0, .345, 9)] + [(.375, .075), (.38, 0)]; g = lathe(pr, O, 24, sharp=180); rows = 7; n = 13
    for i in range(rows):
        z = .028 + i * .050; r = rad(z)
        m = n if i < 5 else (11 if i == 5 else 9); dz = (rad(z + .01) - rad(z - .01)) / .02; w = 2 * pi * r / m
        for j in range(m):
            q = ringpos(r - .010, z, 360 * (j + .5 * (i % 2)) / m); nn = Vector((q.x / r, q.y / r, -dz)).normalized()
            X = Vector((0, 0, 1)).cross(nn).normalized(); U = nn.cross(X); M4 = Matrix.Translation(q) @ Matrix((X, U, nn)).transposed().to_4x4(); g += from_poly([(w*.49, 0, 0), (0, .033, 0), (-w*.49, 0, 0), (0, -.033, 0), (w*.17, 0, .022), (0, .012, .022), (-w*.17, 0, .022), (0, -.012, .022)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], Y, sharp=25).xf(M4)
    def leaf(L, w, out, col):
        P = [(0, 0, 0), (0, -out * .25, L * .40), (0, -out * .65, L * .78), (0, -out * 1.15, L)]; v = []
        for (x, y, z), k in zip(P, (.8, 1, .62, .06)): v += [(-w * k, y - .012 * k, z), (0, y + .010 * k, z), (w * k, y - .012 * k, z), (0, y - .022 * k, z)]
        return from_poly(v, [(i*4+a, i*4+(a+1) % 4, (i+1)*4+(a+1) % 4, (i+1)*4+a) for i in range(3) for a in range(4)] + [(12, 13, 14, 15), (0, 1, 2, 3)], col, sharp=40)
    for k, (m, L, o, r, col) in enumerate(((8, .15, .16, .060, G), (7, .20, .11, .042, G2), (5, .25, .05, .022, G))): g += ring_of(m, lambda i: leaf(L, .030, o, col).at((0, -r, .362)), off=k * 23)
    hat('pineapple', g)
def headphones():
    A = paint('#ff4d8d'); D = Mat('#262a3a', .5); C = paint('#fff4e2'); Y = glow('#4df0ff', .7); g = Geo(); R = .245
    pts = [(R * math.cos(t), 0, -.01 + .160 * max(0, math.sin(t)) ** .8) for t in np.linspace(0, pi, 15)]; g += tube(pts, .026, A, 9, 1, flat=.62); g += tube([(.222 * math.cos(t), 0, -.006 + .128 * math.sin(t) ** .8) for t in np.linspace(.65, pi - .65, 9)], [.020, .034] + [.036] * 5 + [.034, .020], D, 10, 1, flat=.6)
    cup = lathe([(-.045, .045), (-.040, .082), (-.020, .094), (.004, .090), (.008, .080)], D, 20, 'X', sharp=60) + lathe([(.0, .084), (.010, .094), (.034, .094), (.050, .080), (.054, .066)], A, 20, 'X') + lathe([(.050, .068), (.060, .064), (.060, .048), (.052, .044)], C, 18, 'X', caps=False) + lathe([(.050, .046), (.056, .040), (.058, 0)], D, 16, 'X') + extrude([(0, -.030), (.030, .004), (.030, .018), (.018, .027), (.006, .024), (0, .014), (-.006, .024), (-.018, .027), (-.030, .018), (-.030, .004)], .010, Y, .003, 1, (.060, 0, 0), (90, 0, 90))
    for s in (-1, 1): g += cup.at((s*.225, 0, -.08), (0, s*4, 0), (s, 1, 1)) + tube([(s*.246, 0, .0), (s*.262, 0, -.03), (s*.262, 0, -.08)], [.022, .020, .016], C, 8, 3)
    hat('headphones', g)

if __name__ == '__main__':
    ALL = dict(party=party, crown=crown, wizard=wizard, propeller=propeller, top=top, chef=chef, viking=viking, cowboy=cowboy, pineapple=pineapple, headphones=headphones)
    for n, f in ALL.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('hats', .8)
