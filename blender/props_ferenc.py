"""The rest of the Ferencváros loop: the Bakáts tér church, the start gate, the tram's depot, the green iron bridge and small things.
Base at z=0, metres, fronts facing -Y. Modelled from scratch; names on signs are generic."""
from props_danube import *
from props_budapest import _at, dmd
BST = satin('#c9c5b6'); BST2 = satin('#dedacb'); BST3 = satin('#aeaa9b'); BO = satin('#dd8558'); BO2 = satin('#cc7046'); BRN = Mat('#5d4544', .5); BRN2 = Mat('#4c3839', .5); IRG = Mat('#2f8a63', .45, .2); IRG2 = Mat('#256f50', .45, .2)

def gable(w, z, h, mat, d=.5, y=0): return from_poly([(x, yy, q) for yy in (y, y - d) for x, q in ((-w/2, z), (w/2, z), (0, z + h))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], mat, sharp=20)
def spire(r, z0, z1, mat, n=8, lip=.35): return lathe([(z0 - .3, r + lip), (z0, r + lip * .6), (z0 + (z1 - z0) * .1, r * .78), (z1, .1)], mat, n, sharp=20).at(rot=(0, 0, 180 / n))
def cross(z, s=1., x=0, y=0): return (box((.14, .14, 1.8), GOLD, (0, 0, .9), bevel=0) + box((1.0, .14, .14), GOLD, (0, 0, 1.2), bevel=0) + blob(.26, GOLD, (0, 0, 0), 8)).at((x, y, z), scale=s)
def bakats():
    """Church on Bakáts tér: tall square bell tower with a brown spire, a slim side turret and a long nave behind."""
    a = Asset('bp_bakats'); g = Geo(); T = 8.2; h = T / 2
    # nave, aisles and transept
    g += body(11, 27, 13.6, BST, BRN, 0).at((0, 6, 0)) + from_poly([(x, y, z) for y in (6, 33) for x, z in ((-6.1, 13.4), (6.1, 13.4), (0, 19.2))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 5, 3)], BRN, sharp=20)
    for s in (-1, 1):
        g += from_poly([(s * x, y, z) for y in (9, 31) for x, z in ((5.4, 0), (9.2, 0), (9.2, 6.4), (5.4, 9))], [(0, 1, 2, 3), (4, 5, 6, 7), (1, 2, 6, 5), (2, 3, 7, 6), (0, 3, 7, 4)], [BST2, BRN], [0, 0, 0, 1, 0], sharp=20)
        q = Geo()
        for i in range(5):
            y = -8.8 + 4.4 * i; q += slab(y - 1.6, y + 1.6, .9, 5.7, .06, BO, top=False) + wedges(.7, 1.05, 5, (BST2,), .16).at((y, 0, 3.6)) + pane(ol(0, 0, 1.4, 3), NIGHTG, -.1).at((y, 0, 1.3)) + slab(y + 1.85, y + 2.55, 0, 6.6, .55, BST2)
            q += pane(ol(0, 0, 1.3, 2.4), NIGHTG, -.08).at((y, 3.75, 9.7)) + wedges(.65, 1.0, 5, (BO, BST2), .14, y=3.75).at((y, 0, 11.45))
        g += (q + slab(-11, 11, 6.1, 6.5, .3, BST2) + slab(-13.5, 13.5, 12.9, 13.5, .45, BST2, y=3.75)).at(rot=(0, 0, 90 * s)).at((s * 9.2, 20, 0))
    # stages of the tower: brick panels between stone corner piers
    def stage(z0, z1, w, m=BO): return box((w - .5, w - .5, z1 - z0), m, (0, h, (z0 + z1) / 2), bevel=0)
    g += stage(0, 20, T) + stage(20, 23.6, T + .3, BST2) + stage(23.6, 33, T - .9) + stage(33, 38.4, T - 1.3)
    def ledge(z, w, e=.5, t=.45, m=BST2): return box((w + e, w + e, t), m, (0, h, z), bevel=.08, seg=1)
    for z, w in ((9.2, T + .2), (20, T + .5), (23.6, T + .5), (24.1, T + .1), (33, T + .1), (38.4, T - .6)): g += ledge(z, w)
    for x in (-1, 1):
        for y in (-1, 1):
            c = (x * (h - .55), h + y * (h - .55)); g += box((1.7, 1.7, 20), BST, (*c, 10), bevel=.1, seg=1) + box((2.1, 2.1, 1.2), BST3, (*c, .6), bevel=.1, seg=1) + lathe([(0, 1.0), (.2, 1.0), (1.5, .1)], BST2, 4, sharp=20).at((*c, 20.2), (0, 0, 45))
            c = (x * (h - .95), h + y * (h - .95)); g += box((1.3, 1.3, 9.4), BST2, (*c, 28.3), bevel=.06, seg=1) + box((1.0, 1.0, 5.2), BST2, (x * (h - 1.1), h + y * (h - 1.1), 35.8), bevel=.06, seg=1)
            g += lathe([(0, .55), (.5, .5), (2.6, .08)], BRN, 6, sharp=30).at((x * (h - .7), h + y * (h - .7), 38.5)) + blob(.2, BRN2, (x * (h - .7), h + y * (h - .7), 41.2), 5)
    f = Geo()
    for i in range(6): x = -2.75 + 1.1 * i; f += pane(ol(0, 0, .72, 1.7, 1, 4), BO2, 0).at((x, -.2, 21)) + lathe([(0, .1), (.2, .16), (1.6, .1), (1.8, .2)], BST, 5, caps=False).at((x + .55, -.25, 20.9)) + (tile(.5, .3, .5, BST, x, 20.5) if i % 2 else Geo())
    for x in (-1.6, 0, 1.6): f += pane(ol(0, 0, 1.05, 6, 1, 6), NIGHT, .3).at((x, 0, 25)) + sum((bar(1.0, .12, .2, BRN, x, 25.4 + .6 * k, .3) for k in range(9)), Geo()) + wedges(.55, .95, 7, (BST2, BST), .2, y=.45).at((x, 0, 30.45)) + sum((bar(.22, 5.4, .3, BST2, x + q * .65, 27.7, .45) for q in (-1, 1)), Geo())
    f += clock_face(1.15, BST2, WHITE, NIGHT, NIGHT).at((0, .65, 35.9)) + gable(6.6, 38.5, 5.2, BST2, .5, .9) + gable(5.0, 38.7, 3.6, BO, .12, .4) + disc(.42, NIGHT, .1, 8).at((0, .26, 40.2))
    f += slab(-2.6, 2.6, 24.3, 24.75, .3, BST2, y=.3)
    g += sum((f.at((0, -h, 0)).at(rot=(0, 0, 90 * k)).at((0, h, 0)) for k in (0, 1, 3)), Geo())
    g += from_poly([(x, y + h, z) for x, y, z in ((-3.6, -3.4, 38.4), (3.6, -3.4, 38.4), (3.6, 3.4, 38.4), (-3.6, 3.4, 38.4), (0, -3.5, 43.6), (3.5, 0, 43.6), (0, 3.5, 43.6), (-3.5, 0, 43.6), (0, 0, 44.4))], [(0, 4, 7), (1, 5, 4), (2, 6, 5), (3, 7, 6), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], BRN, sharp=20) + lathe([(41.5, 2.5), (43.6, 1.95), (56, .1)], BRN, 8, sharp=20).at((0, h, 0), (0, 0, 22.5)) + cross(56, 1.2, 0, h)
    # front: great window, statue niche and the stepped portal
    p = pane(ol(0, 0, 2.8, 7, 1, 8), NIGHTG, .2).at((0, 0, 10.3)) + bar(.25, 6, .35, BST2, 0, 13, .2) + wedges(1.4, 2.1, 11, (BST2, BO2), .35, y=.25).at((0, 0, 15.9)) + sum((bar(.45, 5.6, .35, BST2, s * 1.65, 13.1, .25) for s in (-1, 1)), Geo()) + disc(.5, BST2, .3, 10).at((0, .2, 19)) + disc(.28, NIGHT, .36, 8).at((0, .2, 19))
    p += stand(extrude([(-3.6, 0), (-1.75, 0)] + [(1.75 * math.cos(pi - pi * i / 10), 4 + 1.75 * math.sin(pi - pi * i / 10)) for i in range(11)] + [(1.75, 0), (3.6, 0), (3.6, 6.6), (0, 10.2), (-3.6, 6.6)], 2.0, BST2, .08, 1)).at((0, -.8, 0)) + pane(ol(0, 0, 3.5, 5.75, 1, 8), BRN2, -.3) + sum((tile(.62, .5, .3, BST, s * (3.2 - .62 * k), 7.4 + .62 * k, -1.75) for k in range(5) for s in (-1, 1)), Geo())
    p += wedges(1.75, 2.35, 11, (BO, BST), .15, y=-1.8).at((0, 0, 4)) + sum((lathe([(0, .3), (.3, .22), (3.6, .2), (4, .34)], BST, 7).at((s * (2.1 + .7 * k), -1.95, .0)) for s in (-1, 1) for k in range(2)), Geo()) + disc(.55, GOLD, .15, 12).at((0, -1.8, 7.7)) + cross(10.2, .9, 0, -.9)
    g += p.at((0, .25, 0)) + sum((box((9 + 1.2 * k, 3 + 1.2 * k, .24), BST2, (0, -2, .6 - .24 * k), bevel=.03, seg=1) for k in range(3)), Geo())
    # side turret
    x, y = -6.6, 5.2; g += lathe([(0, 2.2), (14.6, 2.0), (14.9, 2.4), (15.3, 2.4), (15.4, 1.7), (21.4, 1.7), (21.6, 2.2), (22.0, 2.2)], [BO, BST2], 8, bands=[0, 1, 1, 1, 0, 1, 1], sharp=20).at((x, y, 0), (0, 0, 22.5)) + sum((bar(.55, 14.4, .2, BST2, 0, 7.3).at((0, -2.02, 0)).at(rot=(0, 0, 45 * k + 22.5)).at((x, y, 0)) + bar(.4, 5.8, .2, BST2, 0, 18.4).at((0, -1.68, 0)).at(rot=(0, 0, 45 * k + 22.5)).at((x, y, 0)) + pane(ol(0, 0, .6, 3.2, 1, 4), NIGHT, -1.62).at((0, 0, 16.6)).at(rot=(0, 0, 45 * k)).at((x, y, 0)) for k in range(8)), Geo()) + spire(1.8, 22, 32, BRN).at((x, y, 0)) + cross(32, .9, x, y)
    a.node('body', clean(g)); a.save(ao=.38, ao_dist=1.6, ground=True)
def arch():
    """Start gate: two cream pillars with patterned tile caps, a tiled beam, garlands of peppers and flags."""
    a = Asset('bp_arch'); g = Geo(); X = 12.0
    for s in (-1, 1):
        g += box((2.6, 2.6, 1.0), STN2, (s * X, 0, .5), bevel=.12, seg=1) + box((2.0, 2.0, 11.4), CRM, (s * X, 0, 6.4), bevel=.1, seg=1) + sum((box((2.12, 2.12, .5), BRI if i % 2 else BRI3, (s * X, 0, 1.7 + 1.5 * i), bevel=.05, seg=1) for i in range(6)), Geo()) + box((2.7, 2.7, .5), STN, (s * X, 0, 12.3), bevel=.1, seg=1)
        c = np.array([(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)]); g += sum((tiles((*c[k], 12.5), (*c[(k + 1) % 4], 12.5), (*(c[(k + 1) % 4] * .08), 16.6), (*(c[k] * .08), 16.6), 6, 8, dia).at((s * X, 0, 0)) for k in range(4)), Geo()) + finial(1.9, OCH).at((s * X, 0, 16.3)) + blob(.3, GOLD, (s * X, 0, 18.3), 8)
        g += tube([(s * (X - 1), 0, 7.4), (s * (X - 1.7), 0, 8.7), (s * (X - 3.4), 0, 9.4)], .16, LGREEN, 6, 4) + box((.5, .5, .8), WARM2, (s * (X - 2.2), 0, 7.5), bevel=.05, seg=1) + box((.7, .7, .16), LGREEN, (s * (X - 2.2), 0, 8.0), bevel=.04, seg=1)
    g += box((2 * X - 1.6, 1.5, 2.7), BRI, (0, 0, 10.95), bevel=.1, seg=1) + sum((box((2 * X - 1.4, 1.8, .3), STN, (0, 0, z), bevel=.06, seg=1) for z in (9.5, 12.4)), Geo())
    for q in (0, 180):
        e = box((10, .25, 2.05), GT2, (0, -.8, 10.95), bevel=.08, seg=1) + sum((dmd(.62, .14, (YT, CRM)[i % 2], s * (6.0 + 1.25 * i), 10.95, -.75) for i in range(4) for s in (-1, 1)), Geo()) + tiles((-X + 1, -1.3, 12.5), (X - 1, -1.3, 12.5), (X - 1, 0, 14), (-X + 1, 0, 14), 44, 5, zig)
        g += e.at(rot=(0, 0, q))
    g += berry(.95, 11, 7).at((0, -.6, 14.6)) + box((2.6, 1.0, 1.6), CRM, (0, 0, 14.4), bevel=.12, seg=1)
    red = (paint('#e23b2e'), paint('#c92a2a'))
    for i in range(15):
        u = -1 + 2 * i / 14; x = u * (X - 3.6); z = 9.25 - .0 * u; n = 3 + (i % 2) * 2
        for q in range(n): g += blob(1, red[(q + i) % 2], seg=5, k=3).at((.1 * math.cos(q * 2.4), .1 * math.sin(q * 2.4), 0), (18 * math.cos(q * 2.4), 18 * math.sin(q * 2.4), 0), (.11, .11, .24)).at((x, 0, z - .2 * q))
    a.node('body', clean(g)); a.save(ao=.5, ao_dist=1.2, ground=True)
def depot():
    """Tram depot with one deep arched doorway."""
    a = Asset('bp_depot'); W, D, H = 13, 10, 8.6; o = seg_arch(5.2, 0, 6.6, 1.8, 8); g = body(W, D, H, CRM, BRN, 2.4).at((0, .9, 0)) + wall([(W/2, 0), (W/2, H), (-W/2, H), (-W/2, 0), (-2.6, 0)] + o[2:][::-1] + [(2.6, 0)], [], .9, BRI) + flat(np.array([[(-2.7, .85, 0), (2.7, .85, 0), (2.7, .85, 6.7), (-2.7, .85, 6.7)]]), Mat('#17141f', 1), (0, -1, 0))
    g += sum((stand(extrude([o[i + 2], o[i + 3], (o[i + 3][0] * 1.2, o[i + 3][1] + .7), (o[i + 2][0] * 1.2, o[i + 2][1] + .7)], .3, YT if i % 2 else STN, 0, 1)).at((0, -.05, 0)) for i in range(8)), Geo()) + slab(-W/2, W/2, H - .5, H + .2, .5, STN, c=.06) + dentils(-W/2, W/2, H - .7, OCH, .3, .3, .3, .7) + tile(4.6, .95, .16, GT2, 0, 7.75, -.05) + sign('REMÍZ', .72, CRM, 7.72, -.28, 0, .08, 1)
    for s in (-1, 1): g += pane(ol(0, 0, 1.7, 3.6), NIGHTG).at((s * 4.6, 0, 1.6)) + wedges(.85, 1.35, 7, (STN, CRM), .2).at((s * 4.6, 0, 4.35)) + slab(s * 4.6 - 1.3, s * 4.6 + 1.3, 1.2, 1.6, .3, STN) + sum((tile(.9 if i % 2 else .65, .7, .16, STN, s * (W/2 - .45), .5 + i * .8) for i in range(9)), Geo())
    a.node('body', clean(g)); a.save(ao=.45, ao_dist=1.4, ground=True)
def bridge():
    """One 90 m length of the green iron bridge: a portal tower in the middle and chords that swoop down to both ends. Deck at z=0, along Y."""
    a = Asset('bp_bridge'); g = Geo(); L, W = 90, 7.4; top = lambda y: 2.2 + 19 * max(0, 1 - abs(y) / 45) ** 1.9; n = 20; Y = np.linspace(-L/2, L/2, n + 1)
    g += box((2 * W + 1.6, L, 1.0), IRG2, (0, 0, -.6), bevel=0) + box((2 * W - 1, L, .1), Mat('#6a6672', .8), (0, 0, 0), bevel=0) + box((17, 7, 9), STW[2], (0, 0, -5.4), bevel=.3, seg=1) + box((18.4, 8.4, 1.2), STN, (0, 0, -1.6), bevel=.2, seg=1)
    for s in (-1, 1):
        x = s * W
        for i in range(n):
            y0, y1 = Y[i], Y[i + 1]; g += strut((x, y0, top(y0)), (x, y1, top(y1)), .75, IRG) + strut((x, y0, .2), (x, y0, top(y0)), .3, IRG) + (strut((x, y0, .3), (x, y1, top(y1)), .26, IRG2) if y0 < 0 else strut((x, y1, .3), (x, y0, top(y0)), .26, IRG2))
        g += box((.8, L, .8), IRG, (x, 0, .3), bevel=0)
        for y in (-1.6, 1.6): g += box((1.1, 1.0, 22), IRG, (x, y, 11), bevel=.08, seg=1)
        g += box((2.6, 5, 1.0), IRG, (x, 0, 22.4), bevel=.15, seg=1) + lathe([(0, 1.0), (1.4, .8), (1.7, 1.1), (2.4, .4), (3.2, .3)], IRG2, 8, sharp=30).at((x, 0, 22.8)) + blob(1.0, GOLD, (x, 0, 26.8), 10)
    g += box((2 * W, 2.4, 2.2), IRG, (0, 0, 18.4), bevel=.15, seg=1) + sum((tube([(s * W, 0, 13.5), (s * (W - 1.4), 0, 16.2), (s * 2.6, 0, 17.4)], .35, IRG, 6, 4) for s in (-1, 1)), Geo())
    a.node('body', clean(g)); a.save(ao_dist=1.4)
def melon():
    """Watermelon the size of a kart, for rolling across the road."""
    a = Asset('bp_melon'); m = [paint('#2f8f3e'), paint('#a8d65c'), paint('#1f6d33')]; pr = [(-1.6 * math.cos(pi * i / 10), 1.6 * math.sin(pi * i / 10) if 0 < i < 10 else 0) for i in range(11)]
    a.node('body', spin(pr, m, 24, lambda k, i: 1 if i % 4 == 0 else 2 if i % 4 == 2 else 0, 180) + tube([(0, 0, 1.5), (.05, 0, 1.8), (.3, 0, 1.95)], .1, TIMBER, 5, 3)); a.save()
def bench():
    a = Asset('bp_bench'); g = sum((box((2.4, .13, .07), TIMBER, (0, -.28 + .19 * i, .5), bevel=.02, seg=1) for i in range(4)), Geo()) + sum((box((2.4, .06, .13), TIMBER, (0, .4 + .04 * i, .68 + .17 * i), bevel=.02, seg=1) for i in range(3)), Geo()) + sum((box((.09, .7, .08), IRON, (s, .03, .42), bevel=0) + box((.09, .08, .46), IRON, (s, -.26, .22), bevel=0) + box((.09, .08, 1.1), IRON, (s, .42, .55), bevel=0) for s in (-1, 1)), Geo())
    a.node('body', g); a.save(ground=True)
ALLF = {f.__name__: f for f in (bakats, arch, depot, bridge, melon, bench)}
if __name__ == '__main__':
    kit.LIB.clear()
    for n, f in ALLF.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('ferenc', 1.2)
