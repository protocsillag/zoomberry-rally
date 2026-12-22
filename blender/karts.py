"""The eight karts. Front faces -Y, wheels touch z=0. Footprint about 1.9 wide by 2.7 long."""
from kit import *

def wheels(a, spec):
    """spec: name -> (x, y, wheel Geo, radius). Left wheels (+X) face outwards as built; right ones are turned round."""
    for n, (x, y, g, R) in spec.items(): a.node('wheel_' + n, g if x >= 0 else g.at(rot=(0, 0, 180)), (x, y, R))
def steering(a, loc, tilt=-38, R=.165, rim=DARK, hub=CHROME, base=None):
    """Steering wheel node 'steer' that spins about its own Z axis, plus its column on the body."""
    g = torus(R, .026, rim, seg=26, seg2=8) + ring_of(3, lambda i: cyl((0, 0, 0), (0, -R, 0), .015, CHROME, seg=8)) + lathe([(-.02, .05), (.015, .05), (.03, .035), (.032, 0)], hub, 16)
    a.node('steer', g, loc, None, (-tilt, 0, 0))

def citrus():
    """Citrus Comet: the classic go-kart with orange-slice wheels and a leaf wing."""
    a = Asset('kart_citrus'); O = paint('#ff7a1a'); CR = paint('#fff0d0'); T = satin('#0f8f98'); L = satin('#57b03a'); V = satin('#a6d95a'); PU = paint('#ffa02e')
    b = loft([(-.95, .27, .05, .2), (-.5, .36, .055, .2), (.3, .42, .055, .2), (1.0, .36, .055, .22)], T, .05, .05, 24, 6, exp=5)
    b += loft([(-1.17, .29, .15, .345), (-1.0, .345, .205, .39), (-.75, .365, .255, .445), (-.5, .375, .285, .485), (-.30, .385, .295, .51)], O, .12, .035, 32, 9, 3, CR, exp=2.8, caps=(CR, DARK))
    b += loft([(.42, .36, .27, .47), (.65, .375, .29, .49), (.9, .35, .25, .47), (1.12, .29, .18, .43)], O, .05, .12, 32, 8, 3, CR, exp=2.8, caps=(DARK, O))
    pod = loft([(-.40, .12, .11, .30), (-.2, .135, .145, .325), (.05, .135, .15, .33), (.24, .115, .125, .32)], O, .07, .07, 20, 6, exp=3.4) + box((.2, .4, .02), CR, (0, -.08, .478), bevel=.008)
    for s in (-1, 1): b += pod.at((s*.43, 0, 0)) + text('COMET', .125, .024, CR, (s*.566, -.08, .325), (90, 0, s*90))
    b += citrus_hub(.14, O, PU).at((0, -1.162, .355), (0, 0, -90))
    b += cyl((-.6, -.76, .31), (.6, -.76, .31), .035, CHROME, seg=10) + cyl((-.66, .7, .41), (.66, .7, .41), .05, CHROME, seg=10)
    b += box((.52, .46, .15), T, (0, .10, .32), (6, 0, 0), .05)
    seat = box((.50, .15, .62), T, bevel=.06, seg=3) + box((.26, .05, .44), CR, (0, -.068, 0), bevel=.02) + box((.11, .24, .5), T, (.225, -.06, -.03), bevel=.045).both() + box((.28, .13, .15), T, (0, 0, .375), bevel=.05, seg=3)
    b += seat.at((0, .36, .66), (-14, 0, 0)) + cyl((0, -.30, .60), (0, -.07, .80), .022, CHROME, seg=8)
    b += tube([(-.24, -.98, .22), (-.40, -1.20, .21), (0, -1.36, .21), (.40, -1.20, .21), (.24, -.98, .22)], .055, CR) + tube([(-.38, 1.02, .24), (-.32, 1.20, .24), (0, 1.26, .24), (.32, 1.20, .24), (.38, 1.02, .24)], .042, CR, 8)
    lamp = lathe([(-.13, 0), (-.125, .035), (-.10, .07), (-.05, .095), (.02, .105), (.045, .103), (.05, .095), (.035, .088)], [O, CHROME], 22, bands=[0]*4+[1]*3) + lathe([(.03, .088), (.045, .08), (.06, .055), (.068, 0)], glow('#ffe9a8', .55), 18)
    for s in (-1, 1):
        b += lamp.at((s*.28, -.87, .635), (85, 0, s*7)) + cyl((s*.25, -.85, .46), (s*.28, -.85, .57), .04, CHROME, seg=10) + cyl((s*.14, -1.0, .22), (s*.14, -1.34, .21), .026, CHROME, seg=8)
        b += tube([(s*.17, .95, .44), (s*.20, 1.17, .44), (s*.23, 1.31, .56), (s*.25, 1.38, .74)], [.04, .045, .05, .08], CHROME, 12) + ball((.066, .066, .01), BLACK, (s*.25, 1.381, .742), (-20, 0, 0), 12)
        b += lathe([(0, .055), (.02, .055), (.03, .03), (.037, 0)], glow('#ff2a1c', .5), 16).at((s*.245, 1.045, .555), (-70, 0, 0))
    b += tube([(0, .80, .70), (0, .86, .88), (0, .98, 1.05)], [.054, .036, .03], L, 10)
    def P(t, k): return Vector((.8*t, .06*t*t + k*.20*math.sin(pi*min(1, t**.78))**.85*(1 if t < 1 else 0), .17*math.sin(t*pi*.62) + .045*abs(k)**1.4*math.sin(pi*t)))
    U, W = 14, 6; v = [P(i/U, 2*j/W-1) for i in range(U+1) for j in range(W+1)]; f = [(i*(W+1)+j, i*(W+1)+j+1, (i+1)*(W+1)+j+1, (i+1)*(W+1)+j) for i in range(U) for j in range(W)]
    leaf = from_poly(v, f, L, solidify=.035, bevel=.01, seg=1) + tube([P(t, 0) + Vector((0, 0, .014)) for t in (0, .25, .5, .75, .96)], [.022, .018, .015, .01, .005], V, 6, 3)
    for t in (.2, .38, .56, .72):
        for k in (-1, 1): leaf += tube([P(t+u*.14, k*u*.78) + Vector((0, 0, .018)) for u in (0, .5, 1)], [.01, .008, .004], V, 5, 2)
    b += leaf.at((0, .98, 1.04)) + leaf.mirror(0).at((0, .98, 1.04))
    a.node('body', b); steering(a, (0, -.07, .80), -49, hub=O)
    fw = wheel(.31, .30, citrus_hub(.31*.52, O, PU)); rw = wheel(.41, .44, citrus_hub(.41*.52, O, PU), tread=16)
    wheels(a, dict(FL=(.66, -.76, fw, .31), FR=(-.66, -.76, fw, .31), RL=(.73, .7, rw, .41), RR=(-.73, .7, rw, .41)))
    a.node('seat', None, (0, .14, .42)); a.node('exhaust_L', None, (.25, 1.4, .76), rot=(-20, 0, 0)); a.node('exhaust_R', None, (-.25, 1.4, .76), rot=(-20, 0, 0)); a.save(ground=True)

# ------------------------------------------------------------------ helpers for the other seven
BRASS = metal('#f2b84b', .24)
def lens(r, col='#ffe9a8', e=.55, shell=CHROME, d=.12, seg=20):
    """Round lamp on the origin that looks along +Z."""
    return lathe([(-d, 0), (-d*.9, r*.45), (-d*.55, r*.85), (0, r), (.02, r*1.02), (.03, r*.96), (.02, r*.84)], shell, seg) + lathe([(.012, r*.86), (.028, r*.78), (.045, r*.45), (.05, 0)], glow(col, e), seg)
def tyred(R, W, hub, tyre=RUBBER, tread=12, rim=None, lugs=.03, seg=22):
    """Like kit.wheel with about 40 percent fewer triangles."""
    h = W / 2; q = R - lugs*.55; ri = R*.6; b = min(.07, h*.5); pr = [(-h*.9, ri)] + [(-h + b - b*math.cos(pi/2*i/3), q - b + b*math.sin(pi/2*i/3)) for i in range(4)]
    pr += [(-x, y) for x, y in reversed(pr)]; g = lathe(pr + [pr[0]], tyre, seg, 'X', caps=False); v = []; f = []
    for row in (-1, 1):
        for k in range(tread):
            a = 2*pi*(k + (.5 if row > 0 else 0))/tread; da = 2*pi/tread*.33; n = len(v)
            for rr in (q - .03, R):
                for xx, sk in ((.012, -.25), (h*.8, .25)):
                    for d in (-1, 1): t = a + d*da + sk*da; z = rr - (.012 if xx > .05 else 0); v.append((row*xx, z*math.cos(t), z*math.sin(t)))
            f += [tuple(n + i for i in c) for c in ((4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    g += from_poly(v, f, tyre, sharp=30) + lathe([(-h*.75, 0), (-h*.75, ri), (h*.88, ri + .012), (h*.98, ri*.96), (h*.62, ri*.88), (h*.62, 0)], rim or WHITE, seg, 'X')
    return g + hub.at((h*.62, 0, 0))
def tidy(a):
    """Drop sliver triangles and repair missing corner normals before saving."""
    for n in a.nodes:
        g = n['geo']
        if not g or not g.tris(): continue
        fn = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0]); A = np.linalg.norm(fn, axis=1); q = np.round(g.P, 5)
        ok = (A > 1e-9) & ~((q == q[:, [1, 2, 0]]).all(2).any(1)); fn = fn[ok]/A[ok][:, None]; N = g.N[ok].copy()
        bad = ~(np.linalg.norm(np.nan_to_num(N), axis=2) > .5); N[bad] = np.repeat(fn[:, None], 3, 1)[bad]; n['geo'] = Geo(g.P[ok], N, [m for m, k in zip(g.M, ok) if k])
    return a
def slab(axis, c, w): return Sdf(lambda p: np.abs(p[..., axis] - c) - w, (-9,)*3, (9,)*3)
def coil(a, b, R, r, mat, turns=5):
    """Spring between two points."""
    a, b = Vector(a), Vector(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = (b - a).length; n = turns * 7
    return tube([(R*math.cos(2*pi*i/7), R*math.sin(2*pi*i/7), L*i/n) for i in range(n+1)], r, mat, 5, 1).xf(Matrix.Translation(a) @ q)
def pipe_end(p, r, d=(0, 1, .25), mat=CHROME):
    """Flared exhaust tip with a dark mouth, at p, pointing along d."""
    q = Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return lathe([(-.16, r*.62), (-.05, r*.72), (0, r), (.015, r*.98), (0, r*.8), (-.05, r*.7), (-.05, 0)], [mat, BLACK], 16, bands=[0]*5+[1], caps=False).xf(Matrix.Translation(p) @ q)
def exhausts(a, x, y, z, tilt=-12):
    for s, n in ((1, 'L'), (-1, 'R')): a.node('exhaust_' + n, None, (s*x, y, z), rot=(tilt, 0, 0))

def bumble():
    """Bumble Buggy: a round, striped dune buggy with a roll frame, see-through wings and lamp antennae."""
    a = Asset('kart_bumble'); Y = paint('#ffcf1f'); K = paint('#33261f'); AM = paint('#ff9d12'); CR = paint('#fff3cf'); S = Vector((0, .10, .50))
    shell = join(ell((.41, .52, .29), (0, -.74, .50)), rbox((.86, 1.1, .34), .14, (0, -.05, .42)), ell((.50, .60, .43), (0, .74, .66)), k=.16)
    pit = join(rbox((.68, .78, 1.3), .16, (0, .04, 1.09)), cap((0, 0, .60), (0, -.50, .54), .165), k=.06)
    b = sculpt(cut(shell, pit, .05), Y, 1800, [(slab(1, .62, .085), K), (slab(1, .93, .08), K), (slab(1, 1.24, .09), K), (slab(1, -.86, .07), K), (pit.grow(.012), satin('#4a372c'))], res=120)
    b += lathe([(0, .1), (.05, .085), (.17, .02), (.19, 0)], K, 16, loc=(0, 1.31, .68), rot=(-82, 0, 0))
    b += box((.46, .12, .42), AM, (0, .38, .80), (-10, 0, 0), .055, 3) + box((.44, .40, .10), AM, (0, .14, .455), bevel=.04)
    for i in (-1, 0, 1): b += extrude(ngon(6, .06, 30), .03, CR, .008, 1, (i*.115, .318, .85), (80, 0, 0))
    # face: big glossy eyes and a smile
    for s in (-1, 1):
        b += ball((.092, .05, .125), Mat('#17151d', .12), (s*.185, -1.145, .575), (-14, 0, s*26), 14) + ball((.032, .014, .04), glow('#ffffff', .6), (s*.185-.022, -1.197, .625), seg=6)
        b += tube([(s*.17, -.98, .72), (s*.22, -1.05, .93), (s*.31, -1.17, 1.02)], [.026, .022, .02], K, 7, 3) + ball(.09, glow('#fff0a0', .7), (s*.325, -1.19, 1.035), seg=12) + torus(.088, .015, K, (s*.325, -1.19, 1.035), (60, 0, 0), 14, 4)
    b += tube([(-.09, -1.245, .43), (0, -1.262, .40), (.09, -1.245, .43)], .014, K, 6, 4)
    b += tube([(-.42, -1.03, .27), (-.30, -1.27, .27), (0, -1.36, .27), (.30, -1.27, .27), (.42, -1.03, .27)], .042, K, 8, 4)
    b += cyl((.2, -1.0, .30), (.2, -1.30, .27), .024, CHROME, seg=8).both()
    # roll frame
    T = K; R = .036
    b += tube([(-.45, .50, .55), (-.47, .52, 1.0), (-.36, .54, 1.42), (0, .55, 1.55), (.36, .54, 1.42), (.47, .52, 1.0), (.45, .50, .55)], R, T, 8, 4)
    side = tube([(.445, .53, 1.25), (.48, .10, 1.0), (.42, -.36, .80), (.26, -.66, .66)], R*.85, T, 8, 4) + tube([(.33, .545, 1.45), (.31, .85, 1.22), (.27, 1.08, .93)], R*.85, T, 8, 3)
    side += tube([(.40, -.40, .33), (.64, -.33, .30), (.66, .22, .30), (.42, .30, .33)], .036, T, 8, 3) + cyl((.45, .52, 1.12), (0, .54, 1.12), R*.7, T, seg=8)
    side += cyl((.25, -.72, .36), (.62, -.72, .31), .032, CHROME, seg=10) + cyl((.3, .74, .45), (.62, .74, .43), .045, CHROME, seg=10)
    side += lens(.06, '#ff3420', .55, K, .07, 12).at((.30, 1.125, .90), (-65, 0, -18)) + tube([(.22, .95, .32), (.26, 1.15, .30), (.27, 1.30, .36)], .04, CHROME, 10, 4) + pipe_end((.27, 1.40, .40), .075, (0, 1, .3))
    b += side.both() + lathe([(0, .07), (.03, .07), (.05, .045), (.055, 0)], glow('#ffe9a8', .5), 12, loc=(0, .50, 1.55), rot=(90, 0, 0)) + cyl((0, .505, 1.55), (0, .60, 1.55), .078, K, seg=16)
    a.node('body', b); steering(a, S + Vector((0, -.23, .375)), -45, hub=AM, rim=K)
    a.nodes[0]['geo'] += cyl(S + Vector((0, -.44, .20)), S + Vector((0, -.24, .36)), .022, CHROME, seg=8)
    # wings: glass panes in a dark frame, two on each side, pivot at the root
    G = glass('#f2fcff')
    def wing(L, W):
        P = [(0, 0), (L*.30, W*.42), (L*.72, W*.62), (L, W*.30), (L*.93, -W*.12), (L*.55, -W*.34), (L*.18, -W*.20)]
        w = extrude(P, .022, G, .006, 1, smooth=True, res=3); Q = [(x, y, 0) for x, y in P]; w += tube(Q, .015, K, 5, 3, closed=True)
        w += tube([(0, 0, 0), (L*.4, W*.12, 0), (L*.8, W*.22, 0)], [.016, .012, .006], K, 5, 2) + tube([(L*.4, W*.12, 0), (L*.62, W*.38, 0), (L*.70, W*.58, 0)], .008, K, 4, 2) + tube([(L*.3, W*.09, 0), (L*.55, -W*.06, 0), (L*.72, -W*.2, 0)], .008, K, 4, 2); return w
    w1 = wing(.90, .62).at(rot=(64, -32, 8)); w2 = wing(.68, .44).at((.02, .07, -.04), (58, 2, 16))
    a.node('flap_L', w1 + w2 + ball(.045, K, seg=12), (.17, .80, 1.10)); a.node('flap_R', (w1 + w2 + ball(.045, K, seg=12)).mirror(0), (-.17, .80, 1.10))
    def comb(r): return (lathe([(0, r), (.02, r), (.022, 0)], K, 16, caps=False) + sum(extrude(ngon(6, r*.30, 0), .05, AM if i else CR, .01, 1, (0 if i == 0 else r*.58*math.cos(pi/6+pi/3*i), 0 if i == 0 else r*.58*math.sin(pi/6+pi/3*i), .03)) for i in range(7))).at(rot=(0, 90, 0))
    fw = tyred(.31, .26, comb(.31*.52), rim=Y, tread=11); rw = tyred(.42, .40, comb(.42*.52), rim=Y, tread=13)
    wheels(a, dict(FL=(.73, -.72, fw, .31), FR=(-.73, -.72, fw, .31), RL=(.74, .74, rw, .42), RR=(-.74, .74, rw, .42)))
    a.node('seat', None, S); exhausts(a, .27, 1.43, .41, -16); tidy(a).save(ground=True)

def tub():
    """Tub Thumper: a claw-foot bath with brass taps for a face, a shower at the back and far too much foam."""
    a = Asset('kart_tub'); A = paint('#4fc6dc'); W = paint('#ffffff'); CO = satin('#ff7f6b'); FO = Mat('#ffffff', .6); S = Vector((0, .20, .52)); X, L = .62, 1.08
    lift = lambda y, z: z + (.17*np.clip((y - .1)/.95, 0, 1)**1.6 + .03*np.clip((-y - .3)/.8, 0, 1))*np.clip((z - .3)/.55, 0, 1)
    pr = [(.27, 0), (.27, .45), (.30, .60), (.37, .74), (.48, .84), (.60, .895), (.615, .90), (.635, .90), (.65, .90), (.82, .955), (.82, .90), (.62, .85), (.47, .74), (.41, .55), (.40, 0)]
    b = lathe(pr, [A, W, BRASS], 32, bands=[0]*5+[2]*3+[1]*6).at(scale=(X, L, 1)).bend(lambda p: np.stack([p[:, 0], p[:, 1], lift(p[:, 1], p[:, 2])], 1))
    def rim(t, k=.945, z=.825, dz=0): y = L*k*math.sin(t); return (X*k*math.cos(t), y, float(lift(y, z)) + dz)
    b += tube([rim(2*pi*i/32) for i in range(32)], .048, W, 7, 1, closed=True)
    # the taps and the spout make a face
    b += tube([(0, -.98, .54), (0, -1.10, .56), (0, -1.17, .63), (0, -1.25, .66), (0, -1.33, .60), (0, -1.345, .51)], [.05, .06, .062, .06, .056, .058], BRASS, 10, 3) + lathe([(0, .10), (.03, .10), (.045, .07)], BRASS, 20, loc=(0, -.955, .53), rot=(90, 0, 0)) + ball((.044, .044, .008), BLACK, (0, -1.346, .507), seg=12)
    for s in (-1, 1):
        tap = lathe([(-.1, .05), (0, .05), (.03, .08), (.07, .05), (.12, .05)], BRASS, 14) + ring_of(4, lambda i: cyl((0, 0, .12), (.10, 0, .12), .024, BRASS, .03, 8, 0) + ball(.038, BRASS, (.112, 0, .12), seg=8), off=45)
        tap += lathe([(.10, .062), (.145, .062), (.155, .052)], W, 18) + lathe([(.15, .045), (.166, .035), (.17, 0)], paint('#ff4a3d' if s > 0 else '#2f7fe8'), 14)
        b += tap.at((s*.27, -.985, .74), (72, 0, s*16))
    # soap shelf with the duck
    b += box((.80, .24, .045), satin('#e9a765'), (0, -.72, .895), bevel=.018) + sum(box((.80, .012, .01), satin('#b97a3e'), (0, -.72+y, .918), bevel=0) for y in (-.05, .05))
    DY = paint('#ffd522'); duck = sculpt(join(ell((.115, .15, .085), (0, 0, .08)), ell((.05, .07, .05), (0, .13, .13), (30, 0, 0)), k=.05), DY, 260, res=36) + ball((.085, .085, .08), DY, (0, -.075, .215), seg=12) + ball((.045, .05, .018), paint('#ff7a1a'), (0, -.16, .20), seg=12)
    for s in (-1, 1): duck += ball((.013, .01, .018), BLACK, (s*.04, -.144, .24), (0, 0, s*20), 8) + ball((.03, .08, .045), DY, (s*.108, .02, .095), (12, 0, 0), 12)
    b += duck.at((0, -.74, .915))
    # shower
    b += tube([(.30, 1.02, .40), (.33, 1.09, .75), (.34, 1.03, 1.20), (.33, .99, 1.42), (.30, 1.06, 1.56), (.27, 1.18, 1.57), (.25, 1.25, 1.47)], .032, BRASS, 8, 4) + cyl((.33, 1.09, .80), (.28, .90, .80), .026, BRASS, seg=8) + lathe([(-.16, .035), (-.10, .04), (-.05, .10), (0, .15), (.02, .15), (.025, .13)], BRASS, 24, loc=(.25, 1.26, 1.36), rot=(192, 0, 0)) + lathe([(0, .13), (.012, .12), (.014, 0)], W, 20, loc=(.25, 1.264, 1.34), rot=(192, 0, 0))
    b += box((.46, .12, .50), CO, (0, S.y+.27, .80), (-12, 0, 0), .055, 3) + box((.46, .44, .10), CO, (0, S.y+.02, .465), bevel=.04)
    # foam
    rng = np.random.default_rng(5); fo = []
    def foam(c, n, spread, r, tris):
        q = []
        for _ in range(n): d = rng.normal(size=3)*np.array(spread); q.append(ell(r*rng.uniform(.65, 1.15), np.array(c) + d))
        return sculpt(join(*q, k=.02), FO, tris, res=54)
    for t, n, sp, r, tr in ((-.42, 11, (.03, .15, .03), .105, 430), (3.55, 12, (.03, .17, .03), .11, 460), (.62, 9, (.03, .13, .03), .10, 340), (2.55, 9, (.03, .12, .03), .10, 340)): b += foam(rim(t, .95, .84, .02), n, sp, r, tr)
    b += foam((.60, -.36, .66), 6, (.015, .07, .08), .075, 220) + foam((-.60, .30, .68), 6, (.015, .07, .08), .075, 220) + foam((.52, .62, .72), 5, (.02, .06, .07), .07, 190)
    for x, y, z, r in ((.62, -.62, 1.02, .085), (.50, -.30, 1.06, .06), (-.63, -.55, 1.03, .10), (-.54, -.18, 1.10, .055), (.60, .52, 1.08, .075), (-.52, .72, 1.17, .09), (-.30, 1.02, 1.22, .055), (.70, -.22, .80, .06), (-.72, .12, .82, .07)): b += ball(r, glass('#c9f3ff'), (x, y, z), seg=8)
    # back: tail lamps, waste pipes, striped towel
    def back(x, z, k=0): r = float(np.interp(z, [.37, .48, .60, .82, 1.0], [.74, .84, .895, .955, .97])); return L*r*math.sqrt(max(0, 1-(x/(X*r))**2)) + k
    rows = [(1.0-.0, -.10, 1), (.97, -.05, 1)]; v = []; f = []; idx = []; N = 11; xs = np.linspace(-.26, .10, N+1)
    prof = [(-.13, .80), (-.115, .93), (-.085, 1.03), (-.03, 1.066), (.03, 1.05), (.055, .98), (.045, .88), (.05, .76), (.055, .64), (.065, .54)]
    for d, z in prof:
        for x in xs: v.append((x, back(x, min(z, .97), d), z - .04*x*x))
    for i in range(len(prof)-1):
        for j in range(N): f.append((i*(N+1)+j, i*(N+1)+j+1, (i+1)*(N+1)+j+1, (i+1)*(N+1)+j)); idx.append(1 if j % 4 in (2, 3) else 0)
    b += from_poly(v, f, [CO, W], idx, solidify=.028, sharp=60)
    for s in (-1, 1):
        b += lens(.075, '#ff3420', .55, BRASS, .08, 14).at((s*.40, back(.40, .66)+.03, .69), (-82, 0, -s*38))
        b += tube([(s*.2, .7, .29), (s*.24, 1.0, .27), (s*.25, 1.17, .33)], .045, BRASS, 10, 4) + pipe_end((s*.25, 1.30, .39), .08, (0, 1, .35), BRASS)
        for y, xx in ((-.70, .40), (.70, .40)):   # claw feet that hold the wheels
            b += sculpt(join(path([(s*xx, y*.93, .42), (s*(xx+.14), y, .36), (s*(xx+.12), y, .25)], [.09, .07, .055], .04), *[cap((s*(xx+.12), y+k*.03, .25), (s*(xx+.17), y+k*.085, .20), .032, .026) for k in (-1, 0, 1)], k=.03), BRASS, 190, res=34)
    b += cyl((-.6, -.70, .25), (.6, -.70, .25), .03, BRASS, seg=10) + cyl((-.6, .70, .25), (.6, .70, .25), .03, BRASS, seg=10) + cyl((0, -.70, .84), S + Vector((0, -.24, .36)), .024, BRASS, seg=8)
    a.node('body', b); steering(a, S + Vector((0, -.23, .38)), -45, rim=W, hub=BRASS)
    w = tyred(.25, .20, star_hub(.13, BRASS, W, 5), tyre=Mat('#2c4a63', .7), rim=W, tread=12, lugs=.025)
    wheels(a, dict(FL=(.74, -.70, w, .25), FR=(-.74, -.70, w, .25), RL=(.74, .70, w, .25), RR=(-.74, .70, w, .25)))
    a.node('seat', None, S); exhausts(a, .25, 1.33, .40, -19); tidy(a).save(ground=True)

def saucer():
    """Star Skipper: a hovering saucer pod with swept fins and glowing rings that spin underneath."""
    a = Asset('kart_saucer'); V = paint('#7a3fe0'); LV = paint('#c9a6ff'); N = satin('#2b1d5c'); W = paint('#f6f0ff'); MI = glow('#5dffd2', .75); ST = glow('#ffe45c', .6); S = Vector((0, .12, .60)); E = 1.22
    pr = [(.36, 0), (.36, .40), (.40, .52), (.44, .70), (.50, .86), (.55, .92), (.575, .935), (.60, .935), (.625, .92), (.68, .84), (.75, .70), (.80, .585), (.825, .55), (.81, .51), (.70, .47), (.54, .42), (.51, .36), (.50, 0)]
    b = lathe(pr, [V, N, LV, W], 44, bands=[1, 1, 1, 1, 1, 2, 2, 2, 0, 0, 0, 3, 3, 3, 1, 1, 1]).at(scale=(1, E, 1))
    def on(t, r): return (r*math.cos(t), r*E*math.sin(t))
    for i in range(18):   # lights round the edge
        t = 2*pi*(i+.5)/18; x, y = on(t, .925); b += ball((.05, .05, .034), MI if i % 2 else ST, (x, y, .588), seg=10)
    for i in range(8):    # panel ribs on the shell
        t = 2*pi*(i+.5)/8; b += tube([(*on(t, r), z) for r, z in ((.90, .645), (.80, .715), (.70, .762), (.58, .815))], .013, LV, 5, 2)
    # nose: star badge, two headlamp eyes
    b += extrude(star(5, .15, .075), .05, ST, .015, 2, smooth=False).at((0, -.98, .725), (24, 0, 0)) + lathe([(0, .18), (.02, .18), (.03, .165), (.031, 0)], N, 24).at((0, -.975, .695), (24, 0, 0))
    for s in (-1, 1): b += lens(.105, '#d6fff5', .7, W, .16, 18).at((s*.42, -.96, .73), (74, 0, s*20))
    # windscreen
    M = 14; v = []; f = []
    for k, (r, z) in enumerate(((.555, .80), (.52, .93), (.45, 1.04))):
        for i in range(M+1): t = math.radians(210 + 120*i/M); v.append((r*math.cos(t), r*E*math.sin(t), z))
    f = [(k*(M+1)+i, k*(M+1)+i+1, (k+1)*(M+1)+i+1, (k+1)*(M+1)+i) for k in range(2) for i in range(M)]
    b += from_poly(v, f, glass('#aef5ff'), solidify=.018) + tube([(.45*math.cos(math.radians(210+120*i/8)), .45*E*math.sin(math.radians(210+120*i/8)), 1.045) for i in range(9)], .016, W, 6, 2)
    # seat
    b += box((.50, .15, .60), N, (0, S.y+.30, .90), (-13, 0, 0), .06, 3) + box((.30, .05, .44), LV, (0, S.y+.215, .89), (-13, 0, 0), .02) + box((.52, .46, .10), N, (0, S.y, .545), bevel=.04) + ball((.13, .06, .10), LV, (0, S.y+.385, 1.24), (-13, 0, 0), 14)
    # fins: two wide swept ones with glowing edges and a middle one
    P = [(-.34, 0), (.34, 0), (.50, .20), (.60, .42), (.665, .60), (.61, .64), (.40, .52), (.16, .36), (-.10, .20)]
    def fin(k, c, tip): return extrude([(x*k, y*k) for x, y in P], .10, c, .04, 3, smooth=False).at(rot=(90, 0, 90)) + (ball(.095, tip, (0, .645*k, .635*k), seg=14) if tip else Geo())
    b += (fin(1., V, ST) + fin(.62, LV, None).at((.035, .10, .06)) + fin(.62, LV, None).at((-.035, .10, .06))).at((.50, .58, .66), (0, 33, 0)).both() + fin(.62, LV, MI).at((0, .74, .74))
    # thrusters at the back
    for s in (-1, 1):
        t = lathe([(-.34, .05), (-.26, .10), (-.10, .135), (.06, .125), (.10, .145), (.13, .14), (.11, .105), (.02, .09), (.02, 0)], [W, LV, N, glow('#5dffd2', .8)], 20, bands=[0, 0, 0, 1, 1, 1, 2, 3], caps=False)
        b += t.at((s*.30, 1.12, .57), (-90, 0, 0))
    b += lens(.05, '#ff3d6e', .6, W, .05, 14).at((.12, 1.145, .60), (-90, 0, 0)).both()
    # hover core
    b += lathe([(.37, .34), (.31, .30), (.27, .22), (.26, 0)], [LV, N, glow('#5dffd2', .6)], 28, bands=[0, 1, 2], caps=False) + torus(.225, .02, glow('#5dffd2', .9), (0, 0, .275), seg=24, seg2=6)
    a.node('body', b); steering(a, S + Vector((0, -.23, .38)), -45, rim=N, hub=ST)
    a.nodes[0]['geo'] += cyl((0, -.52, .78), S + Vector((0, -.24, .36)), .024, LV, seg=8)
    def ring(R, n, c, col): return torus(R, .032, c, seg=40, seg2=8) + ring_of(n, lambda i: ball((.045, .085, .045), col, (R, 0, 0), seg=10))
    a.node('spin_ring', ring(.58, 6, glow('#5dffd2', .85), W), (0, 0, .18)); a.node('spin_ring2', ring(.76, 8, glow('#a77bff', .75), ST), (0, 0, .30))
    a.node('seat', None, S); exhausts(a, .30, 1.27, .57, 0); tidy(a).save(ground=False)

def crunch():
    """Crunch Wagon: a tiny pick-up on four enormous monster wheels, with a very toothy bumper."""
    a = Asset('kart_crunch'); G = paint('#6fd126'); D = satin('#2a2f45'); P = paint('#8a3fd1'); W = paint('#fffbe9'); S = Vector((0, .14, .95)); HZ = .55
    shell = join(rbox((.98, .92, .40), .10, (0, -.86, .98)), rbox((1.02, 1.05, .38), .09, (0, .05, .95)), rbox((1.02, .80, .42), .08, (0, .86, .98)), k=.05)
    pit = join(rbox((.76, .72, 1.2), .10, (0, S.y-.03, 1.49)), cap((0, S.y, .99), (0, S.y-.60, .99), .15), k=.05); bed = rbox((.82, .60, .8), .05, (0, .90, 1.40))
    b = sculpt(cut(cut(shell, pit, .03), bed, .03), G, 1600, [(pit.grow(.012), D), (bed.grow(.012), D), (both_of(rbox((.44, .8, 1), .05, (0, -.95, 1.2)), half(2, 1.12, -1)), P), (slab(2, .885, .035), W)], res=110)
    b += box((.62, .46, .10), G, (0, -.80, 1.20), bevel=.045, seg=3) + sum(box((.40, .03, .03), D, (0, -.93+.11*i, 1.255), bevel=.01, seg=1) for i in range(3))
    # windscreen frame and seat
    b += tube([(.47, -.36, 1.12), (.42, -.30, 1.36), (0, -.31, 1.385), (-.42, -.30, 1.36), (-.47, -.36, 1.12)], .03, G, 8, 4)
    b += from_poly([(x, y, z) for y, z, w in ((-.35, 1.15, .45), (-.31, 1.37, .40)) for x in (-w, w)], [(0, 1, 3, 2)], glass('#c9f3ff'), solidify=.015)
    b += box((.50, .15, .56), P, (0, S.y+.29, 1.23), (-10, 0, 0), .055, 3) + box((.26, .05, .40), W, (0, S.y+.21, 1.23), (-10, 0, 0), .02) + box((.50, .44, .10), P, (0, S.y, .90), bevel=.04)
    # roll bar with four lamps, set behind the driver
    y0 = .575; b += tube([(-.47, y0, 1.05), (-.47, y0, 1.42), (-.36, y0, 1.60), (.36, y0, 1.60), (.47, y0, 1.42), (.47, y0, 1.05)], .042, CHROME, 8, 3)
    for s in (-1, 1): b += tube([(s*.44, y0, 1.46), (s*.45, .85, 1.32), (s*.45, 1.12, 1.16)], .034, CHROME, 8, 3)
    for x in (-.36, -.12, .12, .36): b += lens(.092, '#fff0a8', .6, D, .13, 12).at((x, y0-.05, 1.70), (86, 0, 0)) + cyl((x, y0, 1.58), (x, y0, 1.66), .02, D, seg=6)
    # face: headlamps with heavy lids over a bumper full of teeth
    for s in (-1, 1):
        b += lens(.125, '#fff6c8', .5, W, .12, 16).at((s*.33, -1.335, 1.045), (90, 0, 0)) + ball((.045, .02, .055), BLACK, (s*.30, -1.385, 1.03), seg=12)
        b += box((.30, .12, .06), G, (s*.33, -1.35, 1.145), (12, -s*17, 0), .025)
    b += box((.98, .16, .13), CHROME, (0, -1.36, .84), bevel=.05, seg=3) + box((.86, .14, .11), CHROME, (0, -1.35, .56), bevel=.045, seg=3) + box((.80, .06, .26), BLACK, (0, -1.31, .70), bevel=.02)
    tooth = lambda w, h: from_poly([(-w, -.04, 0), (w, -.04, 0), (w, .04, 0), (-w, .04, 0), (-w*.35, -.022, -h), (w*.35, -.022, -h), (w*.35, .022, -h), (-w*.35, .022, -h)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], W, bevel=.018, seg=1)
    for i in range(6): b += tooth(.062, .155).at((-.35+.14*i, -1.375, .785))
    for i in range(5): b += tooth(.062, .14).at((-.28+.14*i, -1.375, .605), (180, 0, 0))
    b += cyl((.3, -1.3, .70), (.3, -.7, .72), .045, D, seg=10).both()
    # fenders over the big wheels
    for y in (-.74, .74):
        arc = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in np.linspace(28, 152, 11)]
        v = [(x, y+r*c, HZ+r*q) for c, q in arc for x, r in ((.44, .66), (.90, .64), (.90, .60), (.44, .62))]; n = len(arc)
        f = [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(n-1) for j in range(4)] + [(0, 1, 2, 3), tuple(4*n-4+j for j in range(4))]
        b += from_poly(v, f, P, bevel=.02, seg=1).both()
    # frame, axles and springs
    b += box((.40, 1.9, .12), D, (0, 0, .73), bevel=.04)
    for y in (-.74, .74):
        b += cyl((-.55, y, HZ), (.55, y, HZ), .06, D, seg=9) + ball((.13, .15, .13), CHROME, (0, y, HZ), seg=10)
        for s in (-1, 1): b += coil((s*.36, y, HZ+.05), (s*.38, y, .84), .085, .022, paint('#ffd21f'), 3) + cyl((s*.36, y, HZ), (s*.38, y, .86), .035, CHROME, seg=8)
    # back: tailgate, lamps, upright stacks
    b += text('CRUNCH', .20, .03, W, (0, 1.272, 1.075), (90, 0, 180)) + box((.96, .14, .12), CHROME, (0, 1.30, .78), bevel=.045, seg=3)
    for s in (-1, 1):
        b += box((.10, .05, .20), glow('#ff3420', .5), (s*.44, 1.262, 1.05), bevel=.02) + tube([(s*.36, 1.0, .72), (s*.36, 1.16, .66), (s*.36, 1.26, .64)], .05, CHROME, 8, 2) + pipe_end((s*.36, 1.40, .65), .085, (0, 1, .1))
    for i in range(4): b += tooth(.062, .13).at((-.21+.14*i, 1.305, .73))
    a.node('body', b); steering(a, S + Vector((0, -.23, .38)), -45, rim=D, hub=P)
    a.nodes[0]['geo'] += cyl((0, -.40, 1.12), S + Vector((0, -.24, .36)), .024, CHROME, seg=8)
    hub = lambda: star_hub(HZ*.54, G, CHROME, 6) + lathe([(0, HZ*.52), (.015, HZ*.52), (.016, 0)], P, 16, caps=False).at(rot=(0, 90, 0))
    w = tyred(HZ, .42, hub(), rim=W, tread=13, lugs=.075)
    wheels(a, dict(FL=(.735, -.74, w, HZ), FR=(-.735, -.74, w, HZ), RL=(.735, .74, w, HZ), RR=(-.735, .74, w, HZ)))
    a.node('seat', None, S); exhausts(a, .36, 1.43, .655, -6); tidy(a).save(ground=True)

def shark():
    """Shark Racer: a long, low, very friendly shark with its wheels tucked under the fins."""
    a = Asset('kart_shark'); B = paint('#2374ee'); DB = paint('#174fb8'); W = paint('#fbfdff'); CO = paint('#ff6650'); S = Vector((0, .08, .44))
    shell = join(ell((.47, 1.10, .29), (0, -.05, .45)), rbox((.90, 1.2, .36), .16, (0, .02, .45)), ell((.38, .52, .235), (0, -.87, .49)), ell((.21, .28, .13), (0, -1.15, .53)), cap((0, .85, .47), (0, 1.30, .56), .21, .09), k=.14)
    pit = join(rbox((.70, .74, 1.2), .16, (0, S.y-.03, .98)), cap((0, S.y, .53), (0, S.y-.58, .49), .155), k=.06)
    mouth = Sdf(lambda p: np.maximum(np.abs(p[..., 2] - (.385 + .75*p[..., 0]**2)) - .072*np.clip(1 - (p[..., 0]/.37)**2, 0, 1)**.7, p[..., 1] + .8), (-1,)*3, (1,)*3)
    belly = Sdf(lambda p: p[..., 2] - (.36 + .11*np.clip((-p[..., 1] - .5)/.6, 0, 1) + .03*np.sin(p[..., 1]*4)), (-2,)*3, (2,)*3)
    body = cut(shell, pit, .04); b = sculpt(body, B, 2300, [(belly, W), (mouth, satin('#7c1f35')), (pit.grow(.012), satin('#15306b'))], res=120)
    def front(x, z):   # where a line along +Y meets the snout
        lo, hi = -1.7, -.4
        for _ in range(30):
            m = (lo + hi)/2
            if shell(np.array([[x, m, z]]))[0] < 0: hi = m
            else: lo = m
        return hi
    for i in range(7):
        x = -.255 + .51*i/6; z = .385 + .75*x*x + .066*(1 - (x/.37)**2)**.7; y = front(x, z - .03); y2 = front(x + .01, z - .03); yaw = math.degrees(math.atan2(y2 - y, .01))
        b += from_poly([(-.043, 0, .012), (.043, 0, .012), (.043, .05, .012), (-.043, .05, .012), (0, .016, -.092)], [(0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], W, bevel=.008, seg=1).at((x, y - .018, z), (0, 0, yaw))
    for s in (-1, 1):
        b += ball((.10, .10, .115), W, (s*.265, -.93, .715), seg=14) + ball((.058, .035, .072), Mat('#17151d', .12), (s*.285, -1.012, .735), (0, 0, s*18), 12) + ball((.02, .012, .025), glow('#ffffff', .6), (s*.285-.02, -1.047, .765), seg=8) + ball((.112, .11, .05), DB, (s*.265, -.92, .81), (14, s*16, 0), 12)
        b += ball((.022, .02, .014), DB, (s*.07, front(s*.07, .60)+.004, .60), seg=8)
        for i in range(3):   # gills
            y = -.50 + .10*i; pts = []
            for z in (.42, .50, .58): 
                xs = np.linspace(.8, .1, 120); d = shell(np.stack([xs, np.full(120, y + .06*(z - .42)/.16), np.full(120, z)], 1)); pts.append((s*(xs[np.argmax(d < 0)] + .002), y + .06*(z - .42)/.16, z))
            b += tube(pts, [.006, .016, .006], satin('#123a8c'), 5, 2)
    # fins: pairs over the wheels, a dorsal fin and a tail
    def side_fin(P, x0, z0, dr, c): return extrude(P, .085, c, .038, 2, smooth=True, res=3).bend(lambda p: np.stack([p[:, 0], p[:, 1], p[:, 2]*(1.25 - .7*np.clip((p[:, 0]-x0)/.6, 0, 1)) + z0 - dr*np.clip(p[:, 0]-x0, 0, 1)**2], 1))
    b += side_fin([(.26, -.90), (.54, -.88), (.76, -.66), (.87, -.22), (.72, -.36), (.52, -.36), (.26, -.26)], .3, .655, .22, B).both()
    b += side_fin([(.24, .44), (.56, .46), (.74, .62), (.86, .98), (.70, .92), (.50, .92), (.22, .96)], .3, .72, .12, B).both()
    b += extrude([(-.02, -.10), (.60, -.10), (.50, .10), (.50, .32), (.58, .56), (.38, .48), (.18, .26)], .13, B, .055, 3, smooth=True, res=5).at((0, .50, .72), (90, 0, 90))
    b += extrude([(-.12, -.05), (-.12, .08), (.10, .24), (.24, .52), (.36, .64), (.33, .36), (.26, .06), (.31, -.12), (.33, -.26), (.18, -.22), (.05, -.10)], .115, B, .048, 3, smooth=True, res=5).at((0, 1.04, .56), (90, 0, 90))
    # seat, lifebuoy, lamps and pipes
    b += box((.48, .14, .54), CO, (0, S.y+.30, .74), (-12, 0, 0), .06, 3) + box((.24, .05, .38), W, (0, S.y+.225, .73), (-12, 0, 0), .02) + box((.48, .42, .10), CO, (0, S.y, .39), bevel=.04)
    n = 8; R = .215
    for i in range(n): b += torus(R, .062, CO if i % 2 else W, (0, 1.075, .52), (100, 0, 0), 3, 9, 360/n).xf(Matrix.Translation((0, 1.075, .52)) @ Matrix.Rotation(math.radians(-10), 4, 'X') @ Matrix.Rotation(2*pi*(i+.5)/n, 4, 'Y') @ Matrix.Rotation(math.radians(10), 4, 'X') @ Matrix.Translation((0, -1.075, -.52)))
    for s in (-1, 1):
        b += tube([(s*.22, .70, .33), (s*.30, .98, .31), (s*.32, 1.16, .34)], .045, CHROME, 10, 3) + pipe_end((s*.32, 1.30, .37), .08, (0, 1, .25)) + lens(.055, '#ff3420', .55, W, .08, 12).at((s*.36, 1.0, .60), (-90, 0, -s*8))
        for y in (-.64, .70): b += cyl((s*.25, y, .29), (s*.6, y, .29), .035, CHROME, seg=8)
        b += lens(.05, '#fff3c4', .55, CHROME, .08, 12).at((s*.33, -1.02, .29), (92, 0, s*20)) + cyl((s*.32, -.97, .29), (s*.18, -.80, .40), .03, CHROME, seg=8)
    a.node('body', b); steering(a, S + Vector((0, -.23, .38)), -45, rim=satin('#15306b'), hub=CO)
    a.nodes[0]['geo'] += cyl((0, -.46, .60), S + Vector((0, -.24, .36)), .024, CHROME, seg=8)
    def hub(r): return (ring_of(5, lambda i: box((r*.8, r*.26, .04), CO, (r*.45, 0, .025), bevel=.012, seg=1)) + lathe([(0, r*.26), (.06, r*.26), (.078, r*.14), (.08, 0)], CHROME, 12)).at(rot=(0, 90, 0)) + lathe([(0, r), (.012, r), (.013, 0)], DB, 16, caps=False).at(rot=(0, 90, 0))
    fw = tyred(.28, .24, hub(.146), rim=W, lugs=.025); rw = tyred(.32, .30, hub(.166), rim=W, lugs=.025)
    wheels(a, dict(FL=(.67, -.64, fw, .28), FR=(-.67, -.64, fw, .28), RL=(.68, .70, rw, .32), RR=(-.68, .70, rw, .32)))
    a.node('seat', None, S); exhausts(a, .32, 1.33, .375, -14); tidy(a).save(ground=True)

def doughnut(R, r, icing, seed=0, dough=None, n=15):
    """Iced doughnut wheel, axle along X, sprinkles on the +X side."""
    D = dough or satin('#e3a052'); Rm = R - r; rng = np.random.default_rng(seed); C = [paint(c) for c in ('#ffe14a', '#4fd6e8', '#ffffff', '#7ee05a', '#8a5bff', '#ff4f5e')]
    P = lambda ph, th, k=0.: ((r+k)*math.sin(th), (Rm + (r+k)*math.cos(th))*math.cos(ph), (Rm + (r+k)*math.cos(th))*math.sin(ph))
    A, T = 24, 8; g = from_poly([P(2*pi*i/A, 2*pi*j/T) for i in range(A) for j in range(T)], [(i*T+j, i*T+(j+1) % T, (i+1) % A*T+(j+1) % T, (i+1) % A*T+j) for i in range(A) for j in range(T)], D, sharp=180)
    edge = lambda ph: math.radians(33 + 9*math.sin(5*ph + seed) + 6*math.sin(8*ph + 1)); A = 40; K = 6; off = [-.012, .013, .023, .025, .025, .02, -.012]; v = []
    for i in range(A):
        ph = 2*pi*i/A; e = edge(ph)
        for j in range(K+1): t = (0, .04, .14, .35, .6, .85, 1)[j]; v.append(P(ph, e + (math.radians(200) - e)*t, off[j]))
    ic = from_poly(v, [(i*(K+1)+j, i*(K+1)+j+1, (i+1) % A*(K+1)+j+1, (i+1) % A*(K+1)+j) for i in range(A) for j in range(K)], icing, sharp=80)
    # open sheets have no inside, so make sure the normals point away from the ring
    c = ic.P.mean(1); ax = c.copy(); ax[:, 0] = 0; ax = ax/np.linalg.norm(ax, axis=1, keepdims=True)*Rm; bad = ((c - ax)*ic.N.mean(1)).sum(1) < 0
    if bad.mean() > .5: ic = Geo(ic.P[:, ::-1].copy(), -ic.N[:, ::-1], ic.M)
    g += ic + ic.mirror(0)
    for i in range(n):
        ph = 2*pi*(i + rng.uniform(-.25, .25))/n; th = math.radians((68, 118, 92)[i % 3] + rng.uniform(-8, 8)); p = Vector(P(ph, th, .027)); q = Vector(P(ph, th, 1)) - p; q.normalize(); L = R*.075
        t = q.orthogonal().normalized(); t.rotate(Matrix.Rotation(rng.uniform(0, 6.3), 3, q)); g += cyl(p - t*L, p + t*L, .017, C[int(rng.integers(6))], seg=5, bevel=.012)
    return g + lathe([(-r*.55, 0), (-r*.55, Rm-r+.03), (r*.55, Rm-r+.03), (r*.62, Rm-r-.01), (r*.62, 0)], WHITE, 20, 'X') + star_hub((Rm-r)*1.02, icing, CHROME, 5).at((r*.6, 0, 0))

def sprinkle():
    """Sprinkle Cycle: a three-wheeled scooter on iced doughnuts, with a waffle seat and ice-cream-cone pipes."""
    a = Asset('kart_sprinkle'); P = paint('#ff5fa8'); CR = paint('#fff1dc'); CH = satin('#6b3a24'); WA = satin('#e9a94c'); WL = satin('#f7cf80'); MT = paint('#7fe6cf'); S = Vector((0, .35, .68)); FY, FR, RY, RR = -1.02, .46, .80, .43
    # scooter shell: floor, neck and front shield, and a round tail
    shell = join(rbox((.50, .80, .13), .06, (0, -.10, .485)), rbox((.52, .09, .52), .045, (0, -.49, .70), (-10, 0, 0)), ell((.36, .46, .25), (0, .75, .56)), rbox((.44, .46, .2), .08, (0, .35, .56)), k=.12)
    b = sculpt(shell, P, 1400, [(both_of(slab(0, 0, .055), half(1, -.36)), CR), (Sdf(lambda p: p[..., 2] - .505 - .025*np.sin(p[..., 1]*22) - .02*np.sin(p[..., 0]*26), (-1,)*3, (1,)*3), CH)], res=84)
    b += box((.44, .46, .03), CR, (0, -.12, .555), bevel=.012)
    # front fork, mudguard, lamp
    b += cyl((0, -.40, .60), (0, -.24, .93), .055, CR, seg=12)
    for s in (-1, 1): b += tube([(s*.10, -.46, .92), (s*.235, -.62, .88), (s*.245, FY, FR)], [.045, .042, .038], CHROME, 9, 4) + lathe([(-.02, .06), (.02, .06), (.03, .04), (.031, 0)], CHROME, 10).at((s*.265, FY, FR), (0, s*90, 0))
    b += tube([(0, FY + .535*math.cos(math.radians(d)), FR + .535*math.sin(math.radians(d))) for d in (6, 14, 38, 64, 90, 114, 130, 138)], [.05, .13, .165, .175, .175, .165, .13, .05], P, 12, 2, flat=.2)
    b += lens(.125, '#fff0b0', .55, CR, .17, 20).at((0, -.64, 1.075), (84, 0, 0)) + cyl((0, -.42, .90), (0, -.54, 1.06), .045, CR, seg=10)
    # waffle seat
    def waffle(w, h, t, nx, nz): return box((w, t, h), WA, bevel=min(.05, t*.45), seg=3) + sum((box((.022, .022, h*.90), WL, (w*(i/nx - .5)*.92, -t/2, 0), bevel=.008, seg=1) for i in range(1, nx)), Geo()) + sum((box((w*.90, .022, .022), WL, (0, -t/2, h*(i/nz - .5)*.94), bevel=.008, seg=1) for i in range(1, nz)), Geo())
    b += waffle(.50, .54, .12, 5, 5).at((0, S.y+.29, .95), (-10, 0, 0)) + waffle(.50, .44, .10, 5, 4).at((0, S.y+.0, .625), (-90, 0, 0)) + tube([(-.25, S.y+.33, 1.17), (-.14, S.y+.345, 1.25), (0, S.y+.35, 1.23), (.14, S.y+.345, 1.25), (.25, S.y+.33, 1.17)], [.05, .075, .07, .075, .05], P, 10, 4)
    # whipped swirl and a cherry on the tail
    m = 34; b += lathe([(.0, .27), (.10, .25), (.36, .05), (.36, 0)], CR, 18, loc=(0, .96, .72)) + tube([((.25*(1-i/m)**.8)*math.cos(2*pi*i/11.5), .96 + (.25*(1-i/m)**.8)*math.sin(2*pi*i/11.5), .76 + .40*(i/m)) for i in range(m+1)], [.10, .095, .085, .07, .045, .02], CR, 9, 1)
    b += ball(.088, Mat('#e8122f', .1), (0, .96, 1.225), seg=16) + tube([(0, .96, 1.30), (.02, .98, 1.38), (.07, 1.01, 1.43)], .011, CH, 5, 3)
    rng = np.random.default_rng(3)
    for i in range(12): t = 2*pi*i/12 + .2; k = i % 3; r = (.33, .275, .205)[k]; b += cyl((r*math.cos(t)-.03, .96+r*math.sin(t), (.80, .90, 1.0)[k]), (r*math.cos(t)+.03, .96+r*math.sin(t), (.80, .90, 1.0)[k]+.03), .017, (MT, P, paint('#ffe14a'), paint('#8a5bff'))[i % 4], seg=5, bevel=.012)
    # cone pipes, axle, tail lamps
    for s in (-1, 1):
        c = lathe([(-.52, .012), (-.50, .03), (0, .125), (0, .105), (-.06, .09), (-.06, 0)], [WA, BLACK], 16, bands=[0, 0, 0, 1, 1], caps=False)
        for k in (-1, 1): c += sum(tube([((.03+.095*u)*1.03*math.cos(2*pi*i/6 + k*2.2*u), (.03+.095*u)*1.03*math.sin(2*pi*i/6 + k*2.2*u), -.50+.50*u) for u in (0, .33, .66, 1)], .008, WL, 4, 1) for i in range(6))
        c += tube([(.125*math.cos(2*pi*i/12), .125*math.sin(2*pi*i/12), .012*math.cos(pi*i)) for i in range(12)], .042, MT, 7, 2, closed=True)
        b += c.at((s*.27, 1.33, .47), (-80, 0, 0)) + cyl((s*.27, .72, .43), (s*.27, .80, .40), .05, CHROME, seg=10)
        b += lens(.06, '#ff3420', .55, CR, .08, 14).at((s*.255, 1.09, .67), (-72, 0, -s*24)) + cyl((s*.2, RY, RR), (s*.62, RY, RR), .05, CHROME, seg=10)
    a.node('body', b)
    # handlebars turn about their own Z axis
    h = cyl((0, 0, -.12), (0, 0, .05), .035, CHROME, seg=10) + ball((.075, .06, .05), P, (0, 0, .05), seg=12)
    for s in (-1, 1): h += tube([(0, 0, .04), (s*.10, -.02, .09), (s*.20, .06, .10), (s*.34, .10, .06)], .022, CHROME, 8, 3) + cyl((s*.20, .062, .10), (s*.37, .108, .05), .036, MT, seg=10) + ball(.042, P, (s*.375, .11, .048), seg=8) + tube([(s*.22, .04, .11), (s*.30, .02, .24), (s*.33, .03, .30)], .012, CHROME, 5, 2) + ball((.065, .02, .05), CHROME, (s*.34, .03, .33), seg=12)
    a.node('steer', h, (0, S.y-.52, .97), None, (-18, 0, 0))
    a.node('wheel_F', doughnut(FR, .165, P, 1, n=14), (0, FY, FR)); rw = doughnut(RR, .155, P, 2, n=13)
    a.node('wheel_RL', rw, (.71, RY, RR)); a.node('wheel_RR', rw.at(rot=(0, 0, 180)), (-.71, RY, RR))
    a.node('seat', None, S); exhausts(a, .27, 1.38, .48, -10); tidy(a).save(ground=True)

def spoked(R, W, col, n=10):
    """Railway wheel with open spokes."""
    h = W/2; ST = metal('#8d95a6', .35); g = lathe([(-h, R*.84), (-h, R-.02), (-h+.02, R), (h-.02, R), (h, R-.02), (h, R*.86), (h*.8, R*.84), (h*.75, R*.74), (-h*.75, R*.74), (-h, R*.84)], [ST, col], 30, 'X', bands=[0]*6+[1]*3, caps=False)
    g += ring_of(n, lambda i: box((W*.42, W*.36, R*.62), col, (0, 0, R*.47), bevel=.014, seg=1, taper=(.9, .8)), 'X')
    return g + lathe([(-h*.8, 0), (-h*.8, R*.2), (h*.9, R*.24), (h*1.05, R*.2), (h*1.05, R*.13), (h*1.5, R*.11), (h*1.6, 0)], [col, BRASS], 18, 'X', bands=[0, 0, 0, 1, 1, 1])

def kettle():
    """Kettle Express: a teapot that thinks it is a steam engine. The driver sits in the pot with the lid tipped back."""
    a = Asset('kart_kettle'); R = paint('#e32636'); CR = paint('#fff0cf'); N = satin('#24344f'); DR = paint('#a8142a'); S = Vector((0, .17, .74)); C = (0, .04, 0)
    prof = [(.30, 0), (.30, .36), (.33, .47), (.41, .575), (.50, .64), (.60, .675), (.625, .679), (.65, .68), (.675, .68), (.70, .68), (.80, .66), (.90, .605), (.975, .53), (1.01, .485), (1.03, .465), (1.0, .44), (.87, .49), (.67, .44), (.66, 0)]
    b = lathe(prof, [R, CR, N], 40, bands=[0]*5+[1]*4+[0]*6+[2]*3).at(C, scale=(1, 1.27, 1))
    def hoop(z, r, t, m=BRASS): return tube([(r*math.cos(2*pi*i/32), .04+r*1.27*math.sin(2*pi*i/32), z) for i in range(32)], t, m, 7, 1, closed=True)
    b += hoop(.60, .673, .020) + hoop(.70, .678, .020) + hoop(1.02, .464, .036)
    # spout chimney
    b += tube([(0, -.56, .52), (0, -.88, .56), (0, -1.06, .80), (0, -1.16, 1.08)], [.235, .165, .115, .095], R, 16, 6) + torus(.108, .024, BRASS, (0, -1.085, .87), (18, 0, 0), 18, 6)
    b += lathe([(-.05, .09), (.02, .11), (.08, .15), (.10, .15), (.09, .115), (.0, .085), (-.0, 0)], [BRASS, BLACK], 20, bands=[0, 0, 0, 0, 1, 1], caps=False).at((0, -1.17, 1.10), (18, 0, 0))
    # lid, open behind the driver
    lid = lathe([(-.02, .30), (0, .345), (.03, .35), (.05, .33), (.10, .25), (.135, .13), (.145, .05)], [BRASS, R, CR], 28, bands=[2, 0, 0, 1, 1, 1]) + lathe([(.12, .055), (.18, .04), (.20, .06)], BRASS, 14) + ball((.085, .085, .075), BRASS, (0, 0, .25), seg=16)
    b += lid.at((0, .69, 1.15), (-68, 0, 0)) + cyl((-.12, .655, 1.0), (.12, .655, 1.0), .035, BRASS, seg=10)
    b += box((.44, .12, .40), N, (0, S.y+.29, 1.0), (-12, 0, 0), .055, 3) + box((.46, .42, .09), N, (0, S.y, .68), bevel=.035)
    # handle at the back
    b += tube([(0, .72, .89), (0, .96, 1.0), (0, 1.18, .93), (0, 1.25, .72), (0, 1.12, .53), (0, .74, .46)], [.055, .065, .072, .07, .062, .055], R, 12, 5) + sum(torus(.073, .016, BRASS, (0, y, z), (r, 0, 0), 14, 6) for y, z, r in ((.955, 1.003, 80), (1.105, .515, 105)))
    # engine frame, buffers, cow-catcher
    for s in (-1, 1):
        b += box((.09, 1.92, .13), N, (s*.40, -.02, .36), bevel=.025)
        for y, d in ((-1.03, -1), (1.0, 1)): b += cyl((s*.40, y, .42), (s*.40, y+d*.10, .42), .04, BRASS, seg=10) + lathe([(0, .085), (.03, .085), (.045, .06), (.05, 0)], BRASS, 16).at((s*.40, y+d*.09, .42), (-d*90, 0, 0))
        b += lens(.10, '#ffe9a8', .55, BRASS, .16, 18).at((s*.31, -.84, .80), (86, 0, s*10)) + cyl((s*.31, -.78, .72), (s*.28, -.66, .56), .035, BRASS, seg=8)
        b += lens(.055, '#ff3420', .55, BRASS, .07, 14).at((s*.22, 1.035, .43), (-90, 0, 0))
        b += tube([(s*.22, .70, .30), (s*.24, .98, .24), (s*.24, 1.14, .25)], .045, BRASS, 10, 3) + pipe_end((s*.24, 1.28, .28), .08, (0, 1, .25), BRASS)
        # steam cylinders between the wheels
        b += lathe([(-.15, 0), (-.15, .10), (-.12, .115), (.12, .115), (.15, .10), (.15, 0)], [BRASS, R], 16, 'Y', bands=[0, 0, 1, 0, 0], sharp=50).at((s*.68, -.10, .40)) + box((.24, .16, .07), N, (s*.54, -.10, .36), bevel=.02)
    b += box((1.10, .10, .17), R, (0, -.98, .40), bevel=.03) + box((1.10, .10, .17), R, (0, .96, .40), bevel=.03)
    for i in range(7): x = (i-3)*.13; b += cyl((x*.95, -1.03, .34), (x*1.12, -1.34+.17*abs(i-3)/3, .10), .028, CR, seg=7)
    b += tube([(-.46, -1.16, .10), (-.24, -1.28, .095), (0, -1.345, .09), (.24, -1.28, .095), (.46, -1.16, .10)], .035, BRASS, 8, 3)
    # whistle and gauge
    b += lathe([(0, .03), (.07, .03), (.075, .05), (.17, .05), (.20, .025), (.21, 0)], BRASS, 12, loc=(-.42, -.24, .99), rot=(0, -10, 0)) + lathe([(0, .03), (.05, .03), (.055, .042), (.13, .042), (.155, .02), (.16, 0)], BRASS, 12, loc=(-.33, -.39, .99), rot=(0, -10, 0))
    for y in (.52, -.60): b += cyl((-.72, y, .46 if y > 0 else .34), (.72, y, .46 if y > 0 else .34), .045, N, seg=10)
    a.node('body', b); steering(a, S + Vector((0, -.23, .38)), -45, rim=BRASS, hub=CR)
    a.nodes[0]['geo'] += cyl((0, -.42, .95), S + Vector((0, -.24, .36)), .024, BRASS, seg=8)
    fw = spoked(.34, .15, R, 8); rw = spoked(.46, .17, R, 10)
    wheels(a, dict(FL=(.76, -.60, fw, .34), FR=(-.76, -.60, fw, .34), RL=(.80, .52, rw, .46), RR=(-.80, .52, rw, .46)))
    a.node('seat', None, S); exhausts(a, .24, 1.31, .29, -14); tidy(a).save(ground=True)

if __name__ == '__main__':
    ALL = dict(citrus=citrus, bumble=bumble, tub=tub, saucer=saucer, crunch=crunch, shark=shark, sprinkle=sprinkle, kettle=kettle)
    for n, f in ALL.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('karts', 1.2)
