"""Central Market Hall for the Ferencváros track: a toy version you can race through. Base at z=0, metres.
Front: facade on y=0 facing -Y, gate 13.4 m wide. Hall: 10 m bays running towards +Y, floor clear for |x| < 7."""
from props_budapest import *
from props_budapest import _at
CRM = satin('#f0d9a4'); CRM2 = satin('#e2c283'); BRI = satin('#cf6f4a'); BRI2 = satin('#b9573a'); BRI3 = satin('#e08c62'); STN = satin('#efe9dc'); STN2 = satin('#d6cdbb'); GT = Mat('#1f8f5f', .3); GT2 = Mat('#157049', .3); YT = Mat('#f3c02e', .3); RT = Mat('#cf5a34', .35); OCH = satin('#e0a02c')
ORG = satin('#f08a2e'); ORG2 = satin('#dd7422'); STL = Mat('#4b4550', .5, .25); STL2 = Mat('#5f5864', .5, .25); SKYG = Mat('#dff0fb', .2, 0, .55); MBL = Mat('#2f78ad', .4); MBL2 = Mat('#235c8a', .4); YEL = satin('#f7b733'); NIGHTG = Mat('#31425c', .1)

def clean(g):
    """Drop slivers and repair empty normals left over from filling outlines with holes."""
    n = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0]); L = np.linalg.norm(n, axis=1); k = L > 1e-7; P = g.P[k]; N = g.N[k].copy(); n = n[k] / L[k][:, None]; bad = ~(np.linalg.norm(N, axis=2) > .5); N[bad] = np.repeat(n[:, None], 3, 1)[bad]
    return Geo(P, N, [m for m, q in zip(g.M, k) if q])
def wedges(R0, R1, n, mats, d, t0=0., t1=180., y=0., key=0, gap=.012):
    """Fan of arch stones around the origin, standing in the XZ plane."""
    g = Geo()
    for q in range(n):
        a = math.radians(t0 + (t1 - t0) * q / n) + gap; b = math.radians(t0 + (t1 - t0) * (q + 1) / n) - gap; r1 = R1 + (key if q == n // 2 else 0); m = mats[q % len(mats)]
        P = np.array([(R0*math.cos(a), R0*math.sin(a)), (r1*math.cos(a), r1*math.sin(a)), (r1*math.cos(b), r1*math.sin(b)), (R0*math.cos(b), R0*math.sin(b))]); F = _at(P, y - d); B = _at(P, y); c = F.mean(0); o = (F + np.roll(F, -1, 0)) / 2 - c
        S = np.stack([B, np.roll(B, -1, 0), np.roll(F, -1, 0), F], 1); g += flat(F[None], m, (0, -1, 0)) + (flat(S, m, o) if r1 > R1 else flat(S[[1, 3]], m, o[[1, 3]]))       # joints between stones stay open
    return g
def wall(poly, holes, d, mat, y=0): return stand(extrude(poly, d, mat, 0, 1, holes=holes)).at((0, y + d / 2, 0))
def ol(x, z, w, h, arch=1, seg=10): return [(p + x, q + z) for p, q in outline(w, h, arch, seg)]
def circ(x, z, r, n=16): return [(x + p, z + q) for p, q in ngon(n, r)]
def grid(x, z, w, h, mat, nx, nz, d=.1, y=0, arch=1):
    """Iron glazing grid inside an arched window."""
    g = Geo(); top = lambda u: h - w/2 + math.sqrt(max(0, (w/2) ** 2 - u * u)) if arch else h
    for i in range(1, nx): u = -w/2 + w * i / nx; L = top(u); g += bar(.09, L, d, mat, x + u, z + L/2, y)
    for k in range(1, nz):
        q = h * k / nz; hw = w/2 if not arch or q < h - w/2 else math.sqrt(max(0, (w/2) ** 2 - (q - h + w/2) ** 2)); g += bar(2 * hw, .09, d * .9, mat, x, z + q, y)
    return g
def tiles(A, B, C, D, nu, nv, f):
    """Patterned roof over the quad A-B (eaves) and D-C (ridge)."""
    A, B, C, D = [np.array(p, float) for p in (A, B, C, D)]; n = np.cross(B - A, D - A); n = n if n[2] > 0 else -n; by = {}
    pt = lambda u, v: (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v
    for i in range(nu):
        for j in range(nv): by.setdefault(f(i, j), []).append((pt(i/nu, j/nv), pt((i+1)/nu, j/nv), pt((i+1)/nu, (j+1)/nv), pt(i/nu, (j+1)/nv)))
    return sum((flat(np.array(q), m, n) for m, q in by.items()), Geo())
def zig(i, j): k = (j + abs(i % 6 - 3)) % 6; return (GT, YT, GT2, GT, YT, RT)[k]
def dia(i, j): a = abs(i % 8 - 4) + abs(j % 8 - 4); return YT if a == 4 else RT if a < 2 else GT if a < 4 else GT2
def rake(x0, z0, x1, z1, prof):
    """Mouldings along a sloping edge. prof: (offset up, height, depth, mat)."""
    L = math.hypot(x1 - x0, z1 - z0); a = math.degrees(math.atan2(z1 - z0, x1 - x0)); g = Geo()
    for o, h, d, m in prof: g += slab(-L/2, L/2, o, o + h, d, m)
    n = int(L / .9); g += sum((tile(.42, .42, .5, YT if i % 2 else GT, -L/2 + L * (i + .5) / n, -.55, 0, .06) for i in range(n)), Geo())
    return g.at(rot=(0, -a, 0)).at(((x0 + x1) / 2, 0, (z0 + z1) / 2))
def finial(h, m=STN): return lathe([(0, .5), (.35, .32), (h * .45, .3), (h * .5, .42), (h * .56, .3), (h, .03)], m, 6, sharp=30)
def redbase(x0, x1, z1, holes=()):
    """Red brick ground floor with cream bands and diamonds, kept clear of the arches in holes: (x, half width, top)."""
    g = Geo(); clear = lambda x, z, m=.5: all(abs(x - h[0]) > h[1] + m or z > h[2] + m for h in holes)
    for z in (1.5, 2.6, 3.7, 4.8):
        xs = [x0] + sum(([h[0] - h[1] - .55, h[0] + h[1] + .55] for h in holes if h[2] > z), []) + [x1]
        for a, b in zip(xs[::2], xs[1::2]):
            if b - a > .3: g += slab(a, b, z, z + .22, .05, CRM)
    n = int((x1 - x0) / 1.15)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        for k, z in enumerate((6.35, 7.5)):
            if clear(x, z, .75): g += dmd(.42, .1, CRM if (i + k) % 2 else BRI2, x, z)
    return g

def seg_arch(w, z0, z1, rise, n=10): return [(-w/2, z0), (w/2, z0)] + [(w/2 * math.cos(pi * i / n), z1 - rise + rise * math.sin(pi * i / n)) for i in range(n + 1)]
def front():
    a = Asset('bp_market_front'); g = Geo(); W, E, AP = 16, 19.5, 26.4; GW, GH = 6.7, 7.9; zc, R = 12.4, 8.9
    gate = [(GW * math.cos(pi * i / 12), 4.6 + (GH - 4.6) * math.sin(pi * i / 12)) for i in range(13)]
    # lower storey in red brick, upper storey in cream brick with the great arch cut out
    g += wall([(W, 0), (W, 9), (-W, 9), (-W, 0), (-GW, 0)] + gate[::-1] + [(GW, 0)], [ol(s * 11, 0, 2.8, 5.2) for s in (-1, 1)], 1.3, BRI)
    gr = [(R * math.cos(pi * i / 24), zc + R * math.sin(pi * i / 24)) for i in range(25)] + [(-R, 9.6), (R, 9.6)]
    g += wall([(-W, 9), (W, 9), (W, E), (4, AP), (4, AP + 1.6), (-4, AP + 1.6), (-4, AP), (-W, E)], [gr], 1.3, CRM)
    # recessed arch field with three tall windows and two round ones
    wins = [(0, 10.9, 5.0, 9.4, 6, 9), (-5.6, 10.9, 3.1, 6.1, 4, 6), (5.6, 10.9, 3.1, 6.1, 4, 6)]
    g += wall([(p * .999, q) for p, q in gr], [ol(x, z, w, h) for x, z, w, h, _, _ in wins] + [circ(s * 4.35, 18.75, .8) for s in (-1, 1)], .5, BRI3, .55)
    for x, z, w, h, nx, nz in wins:
        g += pane(ol(0, 0, w, h), NIGHTG).at((x, .95, z)) + grid(x, z, w, h, STL, nx, nz, .12, .9) + slab(x - w/2 - .3, x + w/2 + .3, z - .35, z, .6, STN, y=.55, c=.05)
        g += wedges(w/2, w/2 + .5, 15 if w > 4 else 11, (BRI, BRI2), .2, y=.55).at((x, 0, z + h - w/2)) + sum((bar(.45, h - w/2, .2, BRI, x + s * (w/2 + .22), z + (h - w/2) / 2, .55) for s in (-1, 1)), Geo())
    for s in (-1, 1): g += pane(circ(0, 0, .8), NIGHTG).at((s * 4.35, .95, 18.75)) + wedges(.8, 1.12, 14, (BRI, CRM), .2, 0, 360, .55).at((s * 4.35, 0, 18.75))
    g += clock_face(.85, STN, WHITE, NIGHT, NIGHT).at((0, .75, 17.7))
    g += wedges(R, R + .55, 36, (BRI2, BRI), .3).at((0, 0, zc)) + wedges(R + .55, R + 2.0, 45, (BRI3, CRM), .16, 0, 180, 0, 0, .0).at((0, 0, zc)) + wedges(R + 2.0, R + 2.3, 36, (BRI,), .24, gap=0).at((0, 0, zc))
    for s in (-1, 1):
        for z in (9.9, 10.9, 11.9): g += tile(1.9, .3, .16, BRI if z != 10.9 else BRI3, s * (R + 1.05), z + .2, 0, .03)
        g += disc(.95, OCH, .3, 18).at((s * 12.4, 0, 18.4)) + disc(.74, NIGHT, .36, 16).at((s * 12.4, 0, 18.4)) + sign('18' if s < 0 else '97', .72, YT, 18.4, -.38, s * 12.4, .06, 2)
        for i in range(17): g += tile(1.9 if i % 2 else 1.5, .98, .42, STN if i % 2 else STN2, s * (W - (.95 if i % 2 else .75)), 1.0 + i * 1.08, 0, .06)
        g += dmd(.5, .12, BRI, s * 12.6, 12.9) + dmd(.5, .12, BRI, s * 12.6, 14.6)
        g += rake(s * -W if s > 0 else 4, E if s > 0 else AP, -4 if s > 0 else W, AP if s > 0 else E, [(-.95, .16, .3, OCH), (-.2, .3, .6, STN2), (.1, .4, .95, STN)])
        # corner pedestals with acorn finials
        g += box((3.0, 2.6, 1.0), STN, (s * (W - .8), .2, E + .55), bevel=.1, seg=1) + box((2.2, 2.0, 1.5), STN2, (s * (W - .8), .2, E + 1.75), bevel=.1, seg=1, taper=(.7, .7)) + finial(2.6).at((s * (W - .8), .2, E + 2.4), scale=1.3)
        # side doors
        g += pane(ol(0, 0, 2.8, 5.2), NIGHT).at((s * 11, 1.15, 0)) + wedges(1.4, 2.1, 11, (BRI2, CRM), .22, key=.25).at((s * 11, 0, 3.8)) + grid(s * 11, 0, 2.8, 5.2, MBL2, 4, 3, .12, 1.1)
        g += cyl((s * 8.4, -.1, 7.0), (s * 8.4, -1.0, 7.2), .07, IRON, seg=6) + box((.5, .5, .8), WARM2, (s * 8.4, -1.0, 6.6), bevel=.06, seg=1) + box((.65, .65, .16), IRON, (s * 8.4, -1.0, 7.08), bevel=.04, seg=1)
        for x, zz in ((s * 7.6, 0),): g += box((1.5, 1.2, 1.1), STN2, (x, -.3, .55), bevel=.08, seg=1) + lathe([(1.1, .5), (1.4, .42), (5.6, .38), (5.9, .55), (6.2, .6)], STN, 12).at((x, -.45, 0))
    # attic with the berry crest
    g += box((9.2, 2.2, .7), STN, (0, .2, AP + 1.9), bevel=.08, seg=1) + slab(-4, 4, AP + .1, AP + 1.4, .3, OCH, c=.05) + sum((tile(.6, .6, .5, YT if i % 2 else GT, -3.5 + i, AP + .75, 0, .06) for i in range(8)), Geo()) + box((4.4, 1.6, 2.6), STN2, (0, .2, AP + 3.4), bevel=.15, seg=1) + stand(extrude([(-1.2, 1.2), (1.2, 1.2), (1.2, -.2), (0, -1.5), (-1.2, -.2)], .4, OCH, .08, 1)).at((0, -.7, AP + 3.5)) + berry(.85, 11, 7).at((0, -.8, AP + 3.4))
    for s in (-1, 1): g += finial(3.6).at((s * 1.9, .2, AP + 4.5)) + finial(2.6).at((s * 3.7, .2, AP + 2.2))
    # portal
    for i in range(17):
        t0, t1 = pi * i / 17, pi * (i + 1) / 17; e = lambda t, k: ((GW + k) * math.cos(t), 4.6 + (GH - 4.6 + k * .8) * math.sin(t)); P = [e(t0 + .008, 0), e(t0 + .008, .95), e(t1 - .008, .95), e(t1 - .008, 0)]; g += stand(extrude(P, .5, STN if i % 2 else BRI2, .01, 1)).at((0, -.1, 0))
    g += slab(-8.8, 8.8, 9.0, 9.5, .7, STN, c=.08) + box((9.6, .5, 1.5), BRI2, (0, -.35, 10.2), bevel=.06, seg=1) + sign('VÁSÁRCSARNOK', 1.05, CRM, 10.2, -.66, 0, .12, 2) + sum((finial(1.8).at((s * 5.3, -.3, 9.5)) for s in (-1, 1)), Geo())
    g += redbase(-W + 2, W - 2, 9, [(-11, 1.4, 5.2), (0, GW + .6, 9), (11, 1.4, 5.2)]) + slab(-W, W, 8.7, 9.05, .4, OCH, c=.05) + dentils(-W, W, 8.55, GT2, .3, .3, .3, .7)
    for s in (-1, 1): g += slab(*sorted((s * (GW + 1.6), s * W)), 0, .9, .3, STN2, c=.05)
    # wings with their patterned roofs
    for s in (-1, 1):
        w = Geo(); L = 16; cx = [-5.2, 0, 5.2]; op = s > 0; ga = seg_arch(9.8, 6.3, 12.5, 2.4); ah = 4.7 if op else 5.6
        w += wall([(-L/2, 0), (L/2, 0), (L/2, 13.4), (-L/2, 13.4)], [ol(x, 0, 3.4, ah) for x in cx] + ([ga] if op else [ol(x, 9.6, 2.0, 3.0) for x in cx]), 1.0, CRM) + flat(np.array([[(-L/2, 1.9, 0), (L/2, 1.9, 0), (L/2, 1.9, q), (-L/2, 1.9, q)] for q in ((5.8 if op else 13),)]), NIGHT, (0, -1, 0))
        if op: w += sum((stand(extrude([ga[i + 2], ga[i + 3], (ga[i + 3][0] * 1.13, ga[i + 3][1] + .75), (ga[i + 2][0] * 1.13, ga[i + 2][1] + .75)], .3, BRI2 if i % 2 else STN, 0, 1)).at((0, -.05, 0)) for i in range(len(ga) - 3)), Geo()) + sum((slab(*sorted((q * 4.95, q * 5.55)), 6.3, 10.1, .22, STN, c=.05) for q in (-1, 1)), Geo())
        up = Geo() + slab(-L/2, L/2, 0, 1, .28, STN2, c=.05) if False else Geo()
        for x in cx:
            w += wedges(1.7, 2.5, 13, (BRI2, BRI), .2, key=.1).at((x, 0, ah - 1.7))
            if not op: w += pane(ol(0, 0, 2, 3), NIGHTG).at((x, .7, 9.6)) + grid(x, 9.6, 2, 3, WHT, 2, 2, .1, .68) + wedges(1.0, 1.7, 11, (BRI, CRM), .16).at((x, 0, 11.6))
        for x in () if op else (-2.6, 2.6): w += wedges(1.0, 1.5, 9, (BRI3, CRM2), .12).at((x, 0, 11.6)) + tile(1.8, 2.0, .06, CRM2, x, 10.7, 0, .02)
        for x0, x1 in ((-8, -6.9), (-3.5, -1.7), (1.7, 3.5), (6.9, 8)): w += slab(x0, x1, 0, 3.9, .08, BRI) + slab(x0, x1, 0, .9, .3, STN2, c=.05) + sum((slab(x0, x1, z, z + .22, .12, CRM) for z in (1.6, 2.6, 3.5)), Geo())
        for i in range(14):
            x = -L/2 + .55 + 14.9 * i / 13
            for k, z in enumerate((6.9, 7.9)):
                if not op or abs(x) > 6.1: w += dmd(.42, .1, BRI if (i + k) % 2 else BRI3, x, z)
        w += sum((slab(a, b, 8.7, 9.1, .4, STN, c=.05) + dentils(a, b, 8.55, OCH, .3, .3, .3, .7) for a, b in (((-8, -5.6), (5.6, 8)) if op else ((-8, 8),))), Geo()) + slab(-L/2, L/2, 13.0, 13.4, .35, OCH, c=.05) + dentils(-L/2, L/2, 12.85, GT2, .32, .4, .35, .75) + slab(-L/2, L/2, 13.4, 13.8, .85, STN, c=.06)
        w += tiles((-L/2, -.8, 13.8), (L/2, -.8, 13.8), (L/2, 6, 20.4), (-L/2, 6, 20.4), 28, 14, zig) + box((L, .4, .4), OCH, (0, 6, 20.5), bevel=.05, seg=1) + sum((blob(.2, YT, (-L/2 + 1.6 * i + .8, 6, 20.85), 6) for i in range(10)), Geo())
        for x in (-4, 3.6): w += box((1.3, 1.6, 1.5), CRM, (x, 1.7, 16.7), bevel=.04, seg=1) + pane(ol(0, 0, .7, 1.0, 1, 5), NIGHT).at((x, .88, 16.2)) + from_poly([(x + p, y, z) for y in (.6, 3.0) for p, z in ((-.9, 17.4), (.9, 17.4), (0, 18.9))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], OCH, sharp=20) + blob(.16, YT, (x, .7, 19.0), 6)
        g += w.at((s * (W + L/2), .6, 0))
        # corner tower, a model of its own that stands at both ends
        if s < 0: continue
        t = Geo(); T = 8.4; t += body(T, T, 16.6, CRM, SLATE, 0)
        for k in (0, 1, 3):
            f = redbase(-T/2 + .8, T/2 - .8, 9, [(0, 1.6, 5.4)]) + pane(ol(0, 0, 3.0, 5.2), NIGHT, -.02) + wedges(1.5, 2.2, 11, (BRI2, CRM), .2).at((0, 0, 3.7)) + slab(-T/2, T/2, 0, .9, .25, STN2, c=.05) + slab(-T/2 - .3, T/2 + .3, 8.7, 9.1, .35, STN, c=.05)
            for x in (-1.5, 1.5): f += win(1.5, 3.4, BRI, NIGHTG, 1, 1, None, .3, .18, 6).at((x, 0, 10.4))
            f += slab(-T/2, T/2, 15.6, 16.1, .3, OCH, c=.05) + dentils(-T/2, T/2, 15.3, GT2, .34, .5, .4, .8) + slab(-T/2 - .7, T/2 + .7, 16.3, 16.8, .75, STN, c=.06)
            for q in (-1, 1): f += sum((tile(.9 if i % 2 else .65, .74, .16, STN, q * (T/2 - .42), 1.5 + i * .84, 0, .04) for i in range(17)), Geo())
            t += f.at((0, -T/2, 0)).at(rot=(0, 0, 90 * k)).at((0, T/2, 0))
        e, r = T/2 + .75, 1.3; z0, z1 = 16.8, 28.5; C = np.array([(-e, -e), (e, -e), (e, e), (-e, e)]); D = np.array([(-r, -.25), (r, -.25), (r, .25), (-r, .25)])
        for k in range(4): j = (k + 1) % 4; t += tiles((*C[k], z0), (*C[j], z0), (*D[j], z1), (*D[k], z1), 12, 16, dia).at((0, T/2, 0)) + tube([(*C[k], z0), (*D[k], z1)], .16, OCH, 5, 1).at((0, T/2, 0))
        for q in (-1, 1): t += finial(2.2, OCH).at((q * r, T/2, z1 - .2)) + blob(.24, GOLD, (q * r, T/2, z1 + 2.1), 7)
        b = Asset('bp_market_tower'); b.node('body', clean(t)); b.save(ao=.45, ao_dist=1.6, ground=True)
    a.node('body', clean(g)); a.save(ao=.45, ao_dist=1.6, ground=True)

def hall():
    """One 10 m bay of the hall: steel columns and trusses, orange ceiling, gallery, big side windows, patterned roof outside."""
    a = Asset('bp_market_bay'); g = Geo(); L, X, C, EV, RG = 10., 16., 11.6, 18.6, 25.6; roof = lambda x: RG - (RG - EV) * abs(x) / X; Y0, Y1 = 31., 13.8; fl = lambda P, m, want: flat(np.array([[P[0], (P[0][0], L, P[0][2]), (P[1][0], L, P[1][2]), P[1]]], float), m, want)
    for s in (-1, 1):
        g += tiles((s*(X+.6), 0, roof(X+.6) + .5), (s*(X+.6), L, roof(X+.6) + .5), (0, L, RG + .5), (0, 0, RG + .5), 10, 14, zig)
        Q = np.array([[(s*X, 0, EV), (s*X, L, EV), (0, L, RG), (0, 0, RG)]]); g += flat(Q, ORG, (-s*.4, 0, -1))
        for i in range(1, 7): x = s * X * i / 7; g += box((.2, L, .28), ORG2 if i % 2 else STL2, (x, L/2, roof(x) - .16), bevel=0)
        # side wall: brick, light, window grid
        def side(P, m): return flat(np.array([[(s*X, 0, P[0]), (s*X, L, P[0]), (s*X, L, P[1]), (s*X, 0, P[1])]]), m, (-s, 0, 0))
        g += side((0, 6.2), CRM) + side((17.6, EV), ORG)
        if s > 0:
            g += fl([(16, 0, 6.02), (Y0, 0, 6.02)], STN2, (0, 0, 1)) + fl([(16, 0, 17.8), (Y0, 0, Y1)], ORG, (-.2, 0, -1)) + tiles((Y0 + .7, 0, Y1 + .2), (Y0 + .7, L, Y1 + .2), (16.4, L, 18.6), (16.4, 0, 18.6), 10, 12, zig) + fl([(Y0, 0, 6), (Y0, 0, 8.6)], YEL, (-1, 0, 0)) + fl([(Y0, 0, 8.6), (Y0, 0, 12.8)], SKYG, (-1, 0, 0)) + fl([(Y0, 0, 12.8), (Y0, 0, Y1)], BRI, (-1, 0, 0)) + fl([(Y0 + .3, 0, 0), (Y0 + .3, 0, Y1 + .3)], CRM, (1, 0, 0))
            for i in range(6): g += box((.14, .14 if i % 3 else .4, 5.2), STL, (Y0 - .1, L * i / 6, 11.2), bevel=0)
            for z in (8.6, 10.7, 12.8): g += box((.16, L, .16), STL, (Y0 - .1, L/2, z), bevel=0)
            for i in range(1, 4): x = 16 + 15 * i / 4; g += box((.2, L, .26), ORG2, (x, L/2, 17.8 - 4 * i / 4 - .14), bevel=0)
            g += strut((16, 0, 17.6), (Y0, 0, 13.6), .3, STL) + tube([(16.2, 0, 13.4), (18, 0, 15.6), (21, 0, 16.2)], .12, STL, 5, 3) + tube([(Y0 - .2, 0, 9.4), (Y0 - 1.6, 0, 11.8), (27, 0, 14.4)], .12, STL, 5, 3) + box((.5, .5, 11.6), MBL2, (16.1, 0, 11.9), bevel=0) + box((.5, .5, 7.6), MBL2, (Y0 - .2, 0, 9.8), bevel=0)
            g += box((.12, L, .12), MBL, (16.1, L/2, 7.3), bevel=0) + sum((box((.05, .05, 1.2), STL, (16.1, .5 + i, 6.6), bevel=0) for i in range(10)), Geo())
            # souvenir counters: embroidered cloths, jars and dolls
            for k in range(2):
                y = 2.6 + 4.9 * k; g += box((1.5, 4.0, .95), WOOD if k else MBL, (30, y, 6.48), bevel=0) + box((1.8, 4.3, .12), CANV, (29.95, y, 7.0), bevel=0)
                e = Geo()
                for q in range(3): e += tile(1.2, 1.5, .08, (CANV, RT, CANV)[(q + k) % 3], -1.4 + 1.4 * q, 8.6) + dmd(.42, .06, (RT, CANV, MBL)[(q + k) % 3], -1.4 + 1.4 * q, 8.6, -.08) + dmd(.18, .05, YT, -1.4 + 1.4 * q, 8.6, -.13) + sum((dmd(.13, .05, GT, -1.4 + 1.4 * q + dx, 8.6 + dz, -.08) for dx in (-.42, .42) for dz in (-.55, .55)), Geo())
                g += e.at(rot=(0, 0, -90)).at((Y0 - .3, y, 0)) + sum((blob(1, (RT, GT, MBL, YT, PINK)[(q + k) % 5], (29.6, y - 1.6 + .8 * q, 7.36), 6, k=4).at((0, 0, 0)) for q in ()), Geo())
                for q in range(5): c = (RT, GT, MBL, YT, PINK)[(q + 2 * k) % 5]; yy = y - 1.6 + .8 * q; g += lathe([(0, .3), (.55, .1)], c, 7, caps=False).at((29.6, yy, 7.06)) + blob(.17, WARM2 if q % 2 else CANV, (29.6, yy, 7.72), 6)
            f = pane(ol(0, 0, 3.0, 4.6), NIGHT) + wedges(1.5, 2.2, 9, (BRI2, BRI), .2).at((0, 0, 3.1)) + pane(ol(0, 0, 2.2, 3.6), NIGHTG).at((0, 0, 8.4)) + wedges(1.1, 1.7, 9, (BRI, STN), .16).at((0, 0, 10.9)) + slab(-2.5, 2.5, 6.6, 7.0, .3, STN)
            g += sum((f.at(rot=(0, 0, 90)).at((Y0 + .36, y, 0)) for y in (2.5, 7.5)), Geo())
        else: g += side((6.2, 8.4), YEL) + side((8.4, 17.6), SKYG)
        g += flat(np.array([[(s*(X+.3), 0, z0), (s*(X+.3), L, z0), (s*(X+.3), L, EV+.6), (s*(X+.3), 0, EV+.6)] for z0 in ((17.6,) if s > 0 else (0,))]), CRM2, (s, 0, 0))
        for i in range(8) if s < 0 else (): g += box((.12, .12 if i % 4 else .3, 9.2), STL, (s*(X-.08), L * i / 8, 13), bevel=0)
        for z in (8.4, 10.7, 13, 15.3, 17.6) if s < 0 else (17.6,): g += box((.14, L, .14 if z not in (13,) else .3), STL, (s*(X-.08), L/2, z), bevel=0)
        # gallery
        g += box((X - C + .5, L, .3), STL2, (s * (X + C - .5) / 2, L/2, 6.05), bevel=0) + box((.16, L, .5), YEL, (s * (C - .32), L/2, 6.05), bevel=0) + box((.1, L, .1), MBL2, (s * (C - .3), L/2, 7.3), bevel=0) + sum((box((.05, .05, 1.0), STL, (s * (C - .3), .25 + .5 * i, 6.8), bevel=0) for i in range(20)), Geo())
        n = 8; g += sum((strut((s * (C - .3), L * i / n, 5.8), (s * (C - .3), L * (i + .5) / n, 5.1), .1, STL) + strut((s * (C - .3), L * (i + .5) / n, 5.1), (s * (C - .3), L * (i + 1) / n, 5.8), .1, STL) for i in range(n)), Geo()) + box((.14, L, .14), STL, (s * (C - .3), L/2, 5.08), bevel=0)
        # lattice column and its brackets
        for dx in (-.32, .32):
            for dy in (-.32, .32): g += box((.14, .14, roof(C) - .2), STL, (s*C + dx, dy, roof(C) / 2), bevel=0)
        for i in range(17):
            z = .6 + i * 1.18; q = 1 if i % 2 else -1
            for dy in (-.34, .34): g += strut((s*C - .3*q, dy, z), (s*C + .3*q, dy, z + 1.15), .08, STL2)
            g += strut((s*C - .34*s, -.3*q, z), (s*C - .34*s, .3*q, z + 1.15), .08, STL2)
        g += box((1.1, 1.1, .7), STN2, (s*C, 0, .35), bevel=.06, seg=1)
        g += tube([(s*C, .3, 3.6), (s*C, .9, 4.6), (s*C, 2.2, 5.1)], .08, STL, 5, 3) + tube([(s*C, L - .3, 3.6), (s*C, L - .9, 4.6), (s*C, L - 2.2, 5.1)], .08, STL, 5, 3)
        # truss: arched lower chord, straight upper chord and web
        lo = lambda u: (s * C * (1 - u), 12.6 + 9.2 * math.sin(u * pi / 2) ** .8); P = [lo(u) for u in np.linspace(0, 1, 7)]
        for i in range(6):
            (x0, z0), (x1, z1) = P[i], P[i + 1]; g += strut((x0, 0, z0), (x1, 0, z1), .2, STL) + strut((x0, 0, z0), (x0, 0, roof(x0) - .3), .11, STL2) + strut((x0, 0, roof(x0) - .3), (x1, 0, z1), .1, STL2)
        g += strut((s*X, 0, EV - .3), (0, 0, RG - .3), .26, STL) + tube([(s*C, 0, 14.6), (s*(C+1.6), 0, 16.8), (s*(X-.2), 0, 18.0)], .09, STL, 5, 3)
        # double globe lamps on the gallery edge
        g += cyl((s*(C-.4), 5, 6.2), (s*(C-.4), 5, 8.5), .05, MBL, seg=5) + tube([(s*(C-.4), 4.4, 8.1), (s*(C-.4), 4.5, 8.7), (s*(C-.4), 5, 8.9), (s*(C-.4), 5.5, 8.7), (s*(C-.4), 5.6, 8.1)], .04, MBL, 5, 3) + sum((blob(.26, WARM2, (s*(C-.4), y, 8.0), 8) for y in (4.4, 5.6)), Geo())
    g += box((1.2, L, .3), STL, (0, L/2, RG - .3), bevel=0)
    a.node('body', clean(g)); a.save(ao=.7, ao_dist=1.6)

def back():
    """Far end wall, inside face towards -Y: orange wall, white arch with three windows, and the way out."""
    a = Asset('bp_market_back'); X = 16.4; GW, GH = 6.7, 7.6; gate = [(GW * math.cos(pi * i / 12), 4.4 + (GH - 4.4) * math.sin(pi * i / 12)) for i in range(13)]; W3 = [(0, 11, 4.4, 9), (-4.9, 11, 2.6, 5.4), (4.9, 11, 2.6, 5.4)]
    g = wall([(X, 0), (X, 18.9), (0, 26), (-X, 18.9), (-X, 0), (-GW, 0)] + gate[::-1] + [(GW, 0)], [ol(*w) for w in W3], 1, YEL)
    for x, z, w, h in W3: g += pane(ol(0, 0, w, h), SKYG).at((x, .6, z)) + grid(x, z, w, h, WHT, 4 if w > 4 else 3, 6 if w > 4 else 4, .12, .55) + wedges(w/2, w/2 + .4, 11, (WHT,), .14, gap=0).at((x, 0, z + h - w/2)) + sum((bar(.4, h - w/2, .14, WHT, x + s * (w/2 + .2), z + (h - w/2)/2) for s in (-1, 1)), Geo())
    g += wedges(8.6, 9.6, 30, (WHT, STN2), .3).at((0, 0, 12)) + sum((slab(*sorted((s*8.6, s*9.6)), 9.4, 12, .3, WHT) + slab(*sorted((s*GW, s*X)), 0, 1, .2, BRI, c=.04) + slab(*sorted((s*GW, s*X)), 5.8, 6.3, .4, STL2) for s in (-1, 1)), Geo()) + sum((disc(.5, WHT, .2, 14).at((s * 3.6, 0, 18.3)) for s in (-1, 1)), Geo()) + slab(-9.4, 9.4, 8.8, 9.3, .5, WHT, c=.06) + tile(5.6, .95, .3, GT2, 0, 8.25, 0, .05) + sign('KIJÁRAT', .72, WHT, 8.25, -.33, 0, .06, 2)
    ga = [(x + 23.7, z) for x, z in seg_arch(12.4, 6.1, 13, 3.4)]; g += wall([(16.4, 0), (31.4, 0), (31.4, 14), (16.4, 18.4)], [ga], 1, YEL) + sum((sum((stand(extrude([ga[i + 2], ga[i + 3], (23.7 + (ga[i + 3][0] - 23.7) * 1.12, ga[i + 3][1] + .7), (23.7 + (ga[i + 2][0] - 23.7) * 1.12, ga[i + 2][1] + .7)], .3, BRI2 if i % 2 else STN, 0, 1)).at((0, y, 0)) for i in range(len(ga) - 3)), Geo()) for y in (-.1, 1.1)), Geo())
    g += wall([(X, 0), (X, 18.9), (0, 26), (-X, 18.9), (-X, 0), (-GW, 0)] + gate[::-1] + [(GW, 0)], [], .05, CRM, 1.0) + sum((wedges(w/2, w/2 + .5, 11, (BRI, BRI2), .15).at(rot=(0, 0, 180)).at((x, 1.05, z + h - w/2)) + pane(ol(0, 0, w, h), NIGHTG).at(rot=(0, 0, 180)).at((x, 1.0, z)) for x, z, w, h in W3), Geo()) + sum((stand(extrude([(GW * math.cos(t0), 4.4 + 3.2 * math.sin(t0)), ((GW + .9) * math.cos(t0), 4.4 + 4 * math.sin(t0)), ((GW + .9) * math.cos(t1), 4.4 + 4 * math.sin(t1)), (GW * math.cos(t1), 4.4 + 3.2 * math.sin(t1))], .4, STN if i % 2 else BRI2, 0, 1)).at((0, 1.1, 0)) for i in range(15) for t0, t1 in ((pi * i / 15, pi * (i + 1) / 15),)), Geo()) + sum((slab(-1, 1, z, z + 1.0, .15, STN if k % 2 else STN2).at(rot=(0, 0, 180)).at((q * (X - 1), 1.05, 0)) for q in (-1, 1) for k, z in enumerate(range(0, 18))), Geo())
    a.node('body', clean(g)); a.save(ao=.4, ao_dist=1.6)

def fr(rng, xs, ys, z, slope, r, mats, n):
    """Heap of produce on a sloping crate."""
    g = Geo()
    for i in range(n[0]):
        for j in range(n[1]):
            x = xs[0] + (xs[1] - xs[0]) * (i + .5) / n[0]; v = (j + .5) / n[1]; y = ys[0] + (ys[1] - ys[0]) * v; g += blob(r * 1.22 * rng.uniform(.9, 1.12), rng.choice(mats), (x + rng.uniform(-.03, .03), y, z + slope * v + r * .5), 5, k=3)
    return g
def stall(name, label, band, kind):
    """Blue-framed market stall, 5.6 m wide, counter facing -Y."""
    a = Asset(name); rng = random.Random(len(name) + len(label)); W, D, H = 5.6, 3.0, 3.3; g = Geo()
    for x in (-W/2, 0, W/2): g += box((.16, .16, H), MBL, (x, -D/2, H/2), bevel=.02, seg=1)
    for x in (-W/2, W/2): g += box((.16, .16, H), MBL, (x, D/2, H/2), bevel=.02, seg=1) + box((.08, D, 1.1), MBL2, (x, 0, .55), bevel=0)
    g += box((W, .1, H), ORG2, (0, D/2, H/2), bevel=0) + box((W + .5, D + .7, .14), CANV, (0, 0, H + .72), bevel=.04, seg=1) + box((W - 1.4, D - 1.2, .2), ORG, (0, 0, H + .85), bevel=.05, seg=1)
    g += slab(-W/2 - .2, W/2 + .2, H, H + .66, .16, band, y=-D/2 - .1, c=.03) + sign(label, .52, CANV, H + .33, -D/2 - .28, 0, .06, 2) + sum((slab(-D/2 - .2, D/2 + .2, H, H + .66, .14, MBL, c=.03).at(rot=(0, 0, 90 * s)).at((s * (W/2 + .06), 0, 0)) for s in (-1, 1)), Geo())
    g += box((W - .2, .1, .9), MBL, (0, -D/2 - .5, .45), bevel=.02, seg=1) + slab(-W/2 + .1, W/2 - .1, .82, .95, .3, WOOD, y=-D/2 - .3, c=.02)
    cr = [('#e23b2e', '#c92a2a'), ('#ff9a1f', '#ffb13b'), ('#7fbf3a', '#5fa52e'), ('#f7d02c', '#f2b81f'), ('#7a3b8f', '#94489f')]; crp = [paint(c) for q in cr for c in q]
    for i in range(4):
        x0 = -W/2 + .2 + (W - .4) * i / 4; x1 = x0 + (W - .4) / 4 - .08; g += from_poly([(x, y, z) for x in (x0, x1) for y, z in ((-D/2 - .6, .75), (-D/2 - .6, 1.0), (.3, 1.72), (.3, .75))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], WOOD, sharp=20)
        if kind == 'fruit' or i in (1, 3): k = (i if kind == 'fruit' else 2 if i == 1 else 3) * 2; g += fr(rng, (x0 + .05, x1 - .05), (-D/2 - .5, .2), 1.02, .66, .15, crp[k:k + 2], (4, 5))
        elif kind == 'paprika': g += fr(rng, (x0 + .05, x1 - .05), (-D/2 - .5, .2), 1.02, .66, .14, crp[0:2], (4, 5))
        else: g += sum((cyl((x0 + .3 + .55 * p, -1.6 + .55 * q, 1.0 + .33 * q * .5), (x0 + .3 + .55 * p, -1.6 + .55 * q, 1.45 + .33 * q * .5), .2, crp[(p + q * 2 + i) % 10], seg=6) + cyl((x0 + .3 + .55 * p, -1.6 + .55 * q, 1.45 + .33 * q * .5), (x0 + .3 + .55 * p, -1.6 + .55 * q, 1.53 + .33 * q * .5), .21, GOLD, seg=6) for p in range(2) for q in range(4)), Geo())
    # strings hanging from the beam: peppers, garlic, sausages
    hang = {'paprika': (crp[0], crp[1]), 'fruit': (paint('#fbf3df'), paint('#f0e2bf')), 'jars': (satin('#b5402c'), satin('#97301f'))}[kind]
    for i in range(9):
        x = -W/2 + .35 + (W - .7) * i / 8
        if abs(x) < .2: continue
        n = 6 if kind == 'paprika' else 4
        for q in range(n): t = q * 2.4; g += blob(1, hang[q % 2], seg=5, k=3).at((.09 * math.cos(t), .09 * math.sin(t), 0), (18 * math.cos(t), 18 * math.sin(t), 0), (.07, .07, .17) if kind != 'fruit' else (.12, .12, .11)).at((x, -D/2 - .02, H - .22 - q * .16))
    g += sum((cyl((x, -.6, H), (x, -.6, H - .35), .02, IRON, seg=4) + blob(.16, WARM2, (x, -.6, H - .48), 8) for x in (-1.4, 1.4)), Geo())
    a.node('body', clean(g)); a.save(ground=True)
def stall_fruit(): stall('bp_stall_fruit', 'GYÜMÖLCS', GT, 'fruit')
def stall_paprika(): stall('bp_stall_paprika', 'PAPRIKA', satin('#c8322f'), 'paprika')
def stall_jars(): stall('bp_stall_jars', 'SAVANYÚSÁG', satin('#e39a1f'), 'jars')

def tram47():
    """Yellow and white articulated tram on line 47, 19 m long. Front faces -Y."""
    a = Asset('bp_tram47'); g = Geo(); W = 1.3; Y = paint('#ffb21c'); YD = paint('#e8940f'); C = paint('#fbf6ea'); G = Mat('#3a4652', .1)
    def car(y0, y1):
        c = (y0 + y1) / 2; L = (y1 - y0) / 2; b = rr([(.4, W - .06, L - .06, .3), (.5, W, L, .32), (1.55, W, L, .32), (1.57, W, L, .32), (1.68, W, L, .32), (1.7, W, L, .32), (3.0, W, L, .32), (3.22, W - .1, L - .1, .3), (3.4, W - .45, L - .4, .25)], [YD, Y, C, NIGHT], [3, 1, 1, 0, 0, 2, 2, 2], 3).at((0, c, 0)); n = 5
        for s in (-1, 1):
            for i in range(n):
                y = y0 + (y1 - y0) * (i + .5) / n; dr = i == 2; w = (y1 - y0) / n - .22
                b += tile(w, .95 if not dr else 2.15, .06, G if not dr else Y, 0, 0, 0, .03).at(rot=(0, 0, 90*s)).at((s*(W - .01), y, 2.3 if not dr else 1.72))
                if dr: b += sum((tile(w * .4, 1.5, .1, G, q * w * .24, 0, 0, .03).at(rot=(0, 0, 90*s)).at((s*(W - .01), y, 1.95)) for q in (-1, 1)), Geo())
        for y in (y0 + 1.2, y1 - 1.2):
            for s in (-1, 1): b += sum((lathe([(-.2, .34), (.08, .34), (.1, .2), (.12, 0)], [NIGHT, STEEL], 10, 'X', caps=False, bands=[0, 0, 1]).at((s*1.02, y + q*.55, .34), (0, 0, 0 if s > 0 else 180)) for q in (-1, 1)), Geo())
        return b
    for y0 in (-9.5, -3.05, 3.4): g += car(y0, y0 + 6.1)
    for y in (-3.225, 3.225): g += sum((block(2.2, .12, 2.6, NIGHT, .2, .04, .55, 2, 1, (0, y - .12 + .12 * i)) for i in range(3)), Geo())
    e = tile(2.0, 1.2, .08, G, 0, 2.28, 0, .04) + tile(1.1, .4, .12, NIGHT, 0, 3.05, .08, .03) + sign('47', .36, WARM2, 3.05, -.09, 0, .04, 2) + box((2.3, .24, .22), C, (0, -.02, .56), bevel=.05, seg=1) + sum((disc(.17, WARM2, .1, 10).at((q * .78, 0, 1.15)) + disc(.1, REDF, .1, 8).at((q * .4, 0, 1.12)) for q in (-1, 1)), Geo())
    g += e.at((0, -9.5, 0)) + e.at((0, -9.5, 0)).at(rot=(0, 0, 180)) + sum((strut((q*.5, -1, 3.4), (q*.5, .3, 4.2), .07, STEEL) + strut((q*.5, .3, 4.2), (q*.5, -.7, 5.0), .07, STEEL) for q in (-1, 1)), Geo()) + box((1.7, .16, .08), IRON, (0, -.7, 5.02), bevel=0) + box((1.2, 2.2, .25), C, (0, -6, 3.45), bevel=.05, seg=1)
    a.node('body', clean(g)); a.save(ao_dist=.8, ground=True)
ALLM = {f.__name__: f for f in (front, hall, back, stall_fruit, stall_paprika, stall_jars, tram47)}
if __name__ == '__main__':
    kit.LIB.clear()
    for n, f in ALLM.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('market', 1.2)
