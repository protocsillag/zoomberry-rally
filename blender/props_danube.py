"""Danube bank for the Ferencváros track: our own glass whale to race through, brick warehouses, river wall.
The whale is an original design: honeycomb glass, a grinning mouth as the way in, a raised tail over the way out."""
from props_market import *
from props_budapest import _at
AQ = [glass(c) for c in ('#2fb6d2', '#1f9cc8', '#5fd6d2', '#38a8e0')]; PK = Mat('#ff86b6', .18); VI = Mat('#8f6cf0', .18); PRL = Mat('#fdf4ff', .2); RIB = Mat('#fbfdff', .3); LIP = paint('#ff6f8f'); AQS = Mat('#41b9cf', .15); AQD = Mat('#2796b8', .15); BEL = satin('#fdeed6'); DROP = Mat('#bdf0ff', .1, 0, .25)
STW = [soft(c) for c in ('#cfc4ae', '#bdb199', '#ddd3bf', '#a99e89')]
LEN, WID, TOP = 62., 13.2, 16.5
def sec(y):
    """Half width, top and bottom of the whale at y."""
    y = np.asarray(y, float); u = np.clip(y / 15, 0, 1); nose = np.clip(1 - (1 - u) ** 2.7, 0, 1) ** (1 / 2.7); v = np.clip((y - 26) / (LEN - 26), 0, 1); sm = v * v * (3 - 2 * v)
    w = WID * nose * (1 - sm) + 1.0 * sm; top = 1.5 + (TOP - 1.5) * nose * (1 - .42 * sm) + 7.5 * np.clip((y - 44) / 18, 0, 1) ** 1.7 + (0 - 1.5) * 0; h = 1.0 * sm + (TOP * 1.0) * nose * (1 - sm); bot = top - 2 * h * (1 - sm * .15) - .2; bot = np.where(y < 24, -top, bot); return w, top, bot
def surf(y, a):
    """Point on the shell. a runs from 0 (right waterline) over the back (90) to 180 and round the belly."""
    w, t, b = sec(y); c = (t + b) / 2; h = (t - b) / 2; ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a)); e = 2 / 2.3; return np.stack([w * np.sign(ca) * np.abs(ca) ** e, np.asarray(y, float) + 0 * w, c + h * np.sign(sa) * np.abs(sa) ** e], -1)
def on_head(x, z):
    """y where the head reaches the point (x, z)."""
    lo, hi = 0., 15.
    for _ in range(40):
        m = (lo + hi) / 2; w, t, b = sec(m); c = (t + b) / 2; h = (t - b) / 2; f = (abs(x) / max(w, 1e-3)) ** 2.3 + (abs(z - c) / max(h, 1e-3)) ** 2.3
        if f > 1: lo = m
        else: hi = m
    return hi
def whale():
    a = Asset('bp_whale'); rng = random.Random(8); g = Geo(); NA = 32; da = 360 / NA; ny = 21; ys = lambda i: .25 + (LEN - .5) * i / ny
    MW, MH = 7.3, 8.3; inmouth = lambda p: p[1] < 9 and (abs(p[0]) / (MW + .2)) ** 2.4 + (max(p[2], 0) / (MH + .1)) ** 2.4 < 1; inexit = lambda p: p[1] > 30 and abs(p[0]) < 7.6 and p[2] < 8.2
    edges = {}; by = {}
    for i in range(0, ny + 1):                                          # honeycomb laid over the shell
        for k in range(NA // 2):
            A = (2 * k + (i % 2)) * da; q = [(i - .667, 0), (i - .333, 1), (i + .333, 1), (i + .667, 0), (i + .333, -1), (i - .333, -1)]; P = [surf(np.clip(ys(yy), .02, LEN), A + s * da) for yy, s in q]; c = np.mean(P, 0)
            if max(p[2] for p in P) < .05 or inmouth(c) or inexit(c) or (c[1] > 30 and any(inexit(p) for p in P)): continue
            if sum(inmouth(p) for p in P) > 2: continue
            P = [np.array([p[0], p[1], max(p[2], 0)]) for p in P]; r = rng.random(); solid = c[2] < 2.6 and c[1] < 40
            m = BEL if solid else PK if (i * 5 + k * 3) % 13 == 0 else VI if (i * 3 + k * 7) % 11 == 0 else PRL if c[2] < 4.4 and c[1] < 40 else AQS if c[1] > 50 else AQ[(i + k) % 4]
            cx = np.array([0, c[1], min(5, c[2])]); o = c - cx
            for j in range(6): by.setdefault(m, []).append((P[j], P[(j + 1) % 6], c, o))
            for j in range(6):
                e = tuple(sorted((tuple(np.round(P[j], 2)), tuple(np.round(P[(j + 1) % 6], 2)))))
                if e[0] != e[1]: edges[e] = 1
    for m, q in by.items(): g += flat(np.array([[x[0], x[1], x[2]] for x in q]), m, np.array([x[3] for x in q]))
    for p, q in edges:
        if p[2] <= .01 and q[2] <= .01: continue
        g += strut(p, q, .2 if p[1] < 48 else .14, RIB)
    # lips, smile and baleen
    M = [(MW * math.copysign(abs(math.cos(t)) ** (2/2.4), math.cos(t)), MH * math.sin(t) ** (2/2.4)) for t in np.linspace(0, pi, 21)]; g += tube([(x, on_head(x, z) - .1, max(z, .1)) for x, z in M], .62, LIP, 8, 1)
    for s in (-1, 1):
        g += tube([(s * x, on_head(x, z) - .05, z) for x, z in ((7.1, 3.4), (8.8, 3.0), (10.3, 3.5), (11.4, 4.6), (11.9, 5.8))], [.5, .42, .36, .3, .22], LIP, 8, 4)
        ex, ez = 9.6, 9.0; y = on_head(ex, ez); n = np.array([s * .72, -.66, .2]); n /= np.linalg.norm(n); rot = Vector(n).to_track_quat('-Y', 'Z').to_matrix().to_4x4()
        eye = ball((1.75, .7, 2.0), WHITE, seg=20) + ball((1.0, .4, 1.25), paint('#3a2a6a'), (.1 * s * -1, -.48, .05), seg=16) + ball((.36, .2, .42), glow('#ffffff', .6), (.3, -.82, .6), seg=10) + tube([(-1.5, -.3, 2.5), (0, -.45, 3.1), (1.5, -.3, 2.5)], .2, AQD, 7, 4)
        g += eye.xf(Matrix.Translation((s * ex, y, ez)) @ rot) + ball((1.0, .3, .6), Mat('#ffb0c8', .5), seg=12).xf(Matrix.Translation((s * 10.9, on_head(10.9, 6.6) - .1, 6.6)) @ rot)
        fin = [(0, 0), (2.4, -2.6), (6.2, -4.0), (9.4, -3.2), (8.6, -.6), (5.4, 1.6), (1.6, 2.4)]; g += extrude(fin, .8, AQD, .3, 3, smooth=True).at((0, 0, 0), (0, 14, 0)).at(rot=(0, 0, 38)).at((12.4, 19, 2.6)).xf(Matrix.Diagonal((s, 1, 1, 1)))
    for i in range(13):
        x = -6 + i; z = MH * (1 - (abs(x) / MW) ** 2.4) ** (1/2.4); L = 1.3 + .25 * math.cos(i * 1.7); g += box((.62, .3, L), BEL, (x, on_head(x, z) + .5, z - L/2 + .1), bevel=.12, seg=1, taper=(1, 1))
    # tail flukes, a raised heart-shaped pair, and the arch of the way out
    _, t, b = sec(LEN); zt = float((t + b) / 2); fl = [(0, -1.0), (2.2, -1.2), (5.8, .2), (9.2, 3.4), (10.6, 7.2), (7.6, 6.6), (4.2, 5.4), (1.6, 4.9), (0, 3.6)]; F = fl + [(-x, y) for x, y in fl[1:-1]][::-1]
    g += extrude(F, 1.0, AQD, .35, 3, smooth=True, res=3).at(rot=(38, 0, 0)).at((0, LEN - .4, zt)) + extrude([(x * .72, y * .72 + .7) for x, y in F], 1.12, PK, .3, 2, smooth=True, res=3).at(rot=(38, 0, 0)).at((0, LEN - .4, zt))
    # blowhole; the fountain is a part of its own so that the game can make it dribble, stop and spout
    yb = 17.; zb = float(sec(yb)[1]); body_ = g + torus(1.3, .32, LIP, (0, yb, zb + .05), seg=20, seg2=8)
    g = Geo(); yb0, zb0, yb, zb = yb, zb, 0., 0.
    for i in range(7):
        t = 2 * pi * i / 7; P = [(math.cos(t) * r, yb + math.sin(t) * r, zb + z) for r, z in ((.3, 0), (.7, 2.8), (1.7, 4.8), (3.0, 4.9), (3.9, 3.6))]; g += tube(P, [.3, .28, .26, .22, .1], DROP, 7, 4) + blob(.34, DROP, (P[-1][0] * 1.04, P[-1][1], P[-1][2] - .8), 8)
    g += tube([(0, yb, zb), (0, yb, zb + 6)], [.42, .3], DROP, 8, 1) + blob(.7, DROP, (0, yb, zb + 6.3), 10)
    a.node('body', clean(body_)); a.node('spout', clean(g), (0, yb0, zb0)); a.save(ao=.6, ao_dist=1.6)

def ware():
    """Old riverside warehouse: banded brick, arched windows, dark hipped roof. 28 m long, front on y=0."""
    a = Asset('bp_ware'); W, D, H = 28, 10, 8.4; BR = satin('#cf6a48'); g = body(W, D, H, CRM, Mat('#47454f', .6), 4.2)
    def f(L, n):
        q = slab(-L/2, L/2, 0, .8, .2, STN2, c=.05) + slab(-L/2, L/2, 4.3, 4.6, .22, STN, c=.05) + slab(-L/2, L/2, H - .6, H, .5, STN, c=.08) + dentils(-L/2, L/2, H - .8, BR, .3, .36, .3, .7)
        for z in (1.4, 2.4, 3.4, 5.2, 6.2, 7.1): q += slab(-L/2, L/2, z, z + .42, .06, BR, top=False)
        for i in range(n + 1): x = -L/2 + .5 + (L - 1) * i / n; q += slab(x - .5, x + .5, 0, H - .6, .22, BR, top=False) + sum((slab(x - .5, x + .5, z, z + .3, .27, CRM, top=False) for z in (1.6, 3.0, 5.4, 6.8)), Geo())
        for i in range(n):
            x = -L/2 + .5 + (L - 1) * (i + .5) / n; dr = i % 3 == 1; q += (pane(ol(0, 0, 1.9, 3.3), NIGHTG).at((x, -.08, .6 if not dr else .1)) + grid(x, .6 if not dr else .1, 1.9, 3.3, GT2, 2, 3, .1, -.08) + wedges(.95, 1.4, 5, (BRI2, CRM), .3).at((x, 0, 2.95 if not dr else 2.45)) + pane(ol(0, 0, 1.6, 2.0), NIGHTG).at((x, -.08, 4.9)) + grid(x, 4.9, 1.6, 2.0, WHT, 2, 2, .1, -.08) + wedges(.8, 1.15, 5, (BRI2, CRM), .28).at((x, 0, 6.1)))
        return q
    g += f(W, 7) + f(W, 7).at(rot=(0, 0, 180)).at((0, D, 0)) + f(D, 2).at(rot=(0, 0, 90)).at((W/2, D/2, 0)) + f(D, 2).at(rot=(0, 0, -90)).at((-W/2, D/2, 0)) + awn(7.5, 2.4, .8, CANV, 4.2, mat2=satin('#4a9fd8')).at((-7.8, 0, 0)) + awn(7.5, 2.4, .8, satin('#ff8f6b'), 4.2, mat2=CANV).at((7.8, 0, 0))
    for x in (-8, 0, 8): g += box((1.6, .2, .9), Mat('#9cc8dd', .1), (x, 1.75, H + 1.95), (45, 0, 0), bevel=.03, seg=1)
    a.node('body', clean(g)); a.save(ao=.45, ao_dist=1.2, ground=True)
def quay():
    """12 m of river wall: rough stone blocks, a pale coping and a railing. The river side faces -Y; top at z=0, foot at z=-5."""
    a = Asset('bp_quay'); rng = random.Random(5); g = flat(np.array([[(-6, 0, -5.4), (6, 0, -5.4), (6, 0, 0), (-6, 0, 0)]]), STW[3], (0, -1, 0))
    for r in range(6):
        x = -6. - (.7 if r % 2 else 0)
        while x < 5.9: w = rng.uniform(1.1, 2.0); x1 = min(6, x + w); x0 = max(-6, x); g += tile(x1 - x0 - .06, .82, rng.uniform(.14, .3), rng.choice(STW), (x0 + x1) / 2, -4.95 + r * .88, 0, .09) if x1 - x0 > .3 else Geo(); x += w
    g += box((12, 1.3, .4), STN, (0, .3, .05), bevel=.08, seg=1) + box((12, .1, .1), LGREEN, (0, .35, 1.3), bevel=0) + box((12, .07, .07), LGREEN, (0, .35, .8), bevel=0)
    for i in range(6): g += lathe([(.2, .14), (.35, .1), (1.2, .08), (1.4, .13), (1.5, 0)], LGREEN, 8).at((-5 + 2 * i, .35, 0))
    g += torus(.32, .06, IRON, (0, -.34, -1.6), (90, 0, 0), 12, 5) + sum((box((.7, .16, .1), IRON, (4.6, -.3, -.7 - .6 * k), bevel=0) for k in range(8)), Geo())
    a.node('body', clean(g)); a.save(ground=False)
def boat():
    """Little white river boat, bow towards -Y."""
    a = Asset('bp_boat'); hull = [(-.02, -9), (1.5, -6.4), (2.4, -3), (2.5, 5), (2.1, 8), (-2.1, 8), (-2.5, 5), (-2.4, -3), (-1.5, -6.4)]
    g = extrude(hull, 1.6, WHITE, .15, 2, loc=(0, 0, .6)) + extrude([(x * .985, y * .985) for x, y in hull], .5, P_CORAL, .05, 1, loc=(0, 0, .05)) + box((3.9, 8.6, 1.9), WHITE, (0, 1.8, 2.3), bevel=.2, seg=2) + box((4.3, 9.4, .2), P_TEAL, (0, 1.8, 3.35), bevel=.08, seg=1) + box((2.4, 2.4, 1.5), WHITE, (0, -.4, 4.1), bevel=.15, seg=2) + box((2.5, 1.7, .7), GLS, (0, -.8, 4.3), bevel=.08, seg=1)
    for s in (-1, 1): g += sum((tile(1.2, 1.0, .08, GLS, 0, 0, 0, .03).at(rot=(0, 0, 90 * s)).at((s * 1.93, -1.5 + 1.6 * i, 2.45)) for i in range(5)), Geo()) + torus(.4, .13, P_CORAL, (s * 2.52, -2, 1.0), (0, 90, 0), 14, 6)
    a.node('body', clean(g)); a.save(ground=False)
ALLD = {f.__name__: f for f in (whale, ware, quay, boat)}
if __name__ == '__main__':
    kit.LIB.clear()
    for n, f in ALLD.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('danube', 1.2)
