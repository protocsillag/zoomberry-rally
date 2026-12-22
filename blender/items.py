"""The zoomberry pickup and the eight power-ups. About 1 m each, centred on the origin unless noted; fronts face -Y."""
from kit import *

INK = Mat('#1b1630', .15); SHINE = glow('#ffffff', .6); CREAM = paint('#fff4de'); GOLD = Mat('#ffc23a', .22, .5); LEAF = satin('#4fb542'); LEAF2 = satin('#8bd84a')
def bead(r, mat, loc=(0, 0, 0), seg=10, rot=(0, 0, 0), k=0):
    """Light ball or egg."""
    r = (r,) * 3 if isinstance(r, (int, float)) else r; k = k or max(4, seg // 2); return lathe([(-math.cos(pi*i/k), math.sin(pi*i/k) if 0 < i < k else 0) for i in range(k + 1)], mat, seg, sharp=180).at(loc, rot, r)
def eye(w, h, loc, yaw=0, pitch=0, seg=12):
    """Glossy oval eye with two highlights, looking towards -Y."""
    return (bead((w, w*.5, h), INK, seg=seg) + bead((w*.34, w*.15, h*.28), SHINE, (-w*.3, -w*.42, h*.36), 7) + bead((w*.17, w*.1, h*.14), SHINE, (w*.34, -w*.42, -h*.34), 5)).at(loc, (pitch, 0, yaw))
def smile(w, d, mat, loc, r=.014, n=7, y=lambda x: 0): return tube([(w * (2*i/(n-1) - 1), y(w * (2*i/(n-1) - 1)), -d * (1 - (2*i/(n-1) - 1) ** 2)) for i in range(n)], r, mat, 6, 1).at(loc)
def leaf(L, W, mat, lift=.35, bow=.25):
    """Curved pointed leaf growing along +X from the origin, bending up then down."""
    n = 5; v = []; f = []
    for i in range(n + 1):
        t = i / n; w = W * math.sin(pi * min(1, .1 + t * .9)) ** .8 * (1 if i < n else 0); z = lift * L * math.sin(t * pi * .75) - bow * L * t * t; v += [(L*t, -w, z + w*.25), (L*t, 0, z), (L*t, w, z + w*.25)]
    for i in range(n): f += [(3*i+j, 3*i+j+1, 3*i+j+4, 3*i+j+3) for j in (0, 1)]
    return from_poly(v, f, mat, solidify=.035)
def sparkle(r, mat, loc, rot=0): return extrude(star(4, r, r*.32), r*.35, mat, r*.08, 1).at(loc, (90, 0, 0)).at((0, 0, 0))

def berry():
    """Zoomberry pickup: plump glowing cluster, leafy crown, orbiting droplets."""
    a = Asset('it_berry'); ramp = ['#ff58b4', '#f53aa6', '#df2fb0', '#bb2fc6', '#9433d6', '#7438e0']; M = [Mat(c, .16, 0, .24) for c in ramp]; H = .44
    prof = lambda z: .40 * math.sqrt(max(0, 1 - ((z + .02) / .56) ** 2)) ** .9 * (1.0 + .16 * z)
    g = bead((.33, .33, .44), M[3], (0, 0, -.1), 9); rows = [(.27, 6, .15), (.09, 9, .155), (-.11, 9, .155), (-.30, 7, .145), (-.45, 4, .125)]
    for k, (z, n, r) in enumerate(rows):
        R = {0: .245, 1: .345, 2: .345, 3: .245, 4: .10}[k]
        for i in range(n): t = 2*pi*(i + .5 * (k % 2)) / n - pi/2; g += bead(r, M[min(5, k + (i % 2))], (R*math.cos(t), R*math.sin(t), z - .02), 9)
        if k < 4: 
            for i in range(n): t = 2*pi*(i + .5 * (k % 2)) / n - pi/2; x, y = math.cos(t), math.sin(t); g += bead((r*.2, r*.07, r*.12), glow('#ffe3f6', .6), ((R + r*.74)*x - r*.25*y, (R + r*.74)*y + r*.25*x, z - .02 + r*.60), 7, (-38, 0, math.degrees(t) + 90), k=3) if k < 3 and i % 2 == 0 else Geo()
    for i in range(6): g += leaf(.42 if i % 2 else .36, .115, LEAF if i % 2 else LEAF2, .55, .62).at((0, 0, .33), (0, 0, 60*i + 12))
    g += tube([(0, 0, .34), (.01, 0, .46), (.06, 0, .56), (.15, 0, .62), (.2, 0, .57), (.15, 0, .53)], [.05, .04, .034, .028, .022, .014], LEAF, 6, 2)
    a.node('body', g)
    # droplets: two trails that wind round the berry
    d = Geo(); DM = [Mat('#ffc21f', .12, 0, .38), Mat('#ff5cc8', .12, 0, .35), Mat('#2fd0ff', .12, 0, .38)]
    for s in (0, 1):
        for i in range(6):
            t = math.radians(180*s + i * 24); R = .66 - .012*i; z = -.24 + .10*i; r = .078 - .008*i; d += lathe([(-r, 0), (-r*.7, r*.72), (0, r), (r*.8, r*.66), (r*2.3, 0)], DM[(i + s) % 3], 6, sharp=80).at((0, 0, 0), (62, 0, 0)).at((R*math.cos(t), R*math.sin(t), z), (0, 0, math.degrees(t) + 180))
        w = [(.655 * math.cos(q), .655 * math.sin(q), -.27 + .10 * math.degrees(q - math.radians(180*s)) / 24) for q in np.radians(180*s + np.linspace(-14, 138, 8))]; d += tube(w, [.004, .014, .018, .018, .014, .010, .006, .003], Mat(['#ffc21f', '#2fd0ff'][s], .2, 0, .45), 4, 2)
    a.node('spin_drops', d, (0, 0, -.02), 'body', (12, 0, 0)); a.save()

def fizz():
    """Fizz Pop: an upside-down soda bottle taking off on its own foam."""
    a = Asset('it_fizz'); B = Mat('#1fb8c9', .1); LB = paint('#fff4de'); C = paint('#ff5d47'); Y = paint('#ffc53d'); FO = Mat('#fffaf0', .6)
    prof = [(-.37, .075), (-.355, .098), (-.31, .098), (-.295, .078), (-.24, .082), (-.14, .13), (-.05, .195), (.03, .222), (.045, .232), (.30, .232), (.315, .222), (.36, .222), (.375, .235), (.40, .235), (.47, .20), (.54, .13), (.585, .05), (.595, 0)]
    g = lathe(prof, [GOLD, B, LB, C], 28, bands=[0]*4 + [1]*4 + [2, 2] + [1] + [3]*6, sharp=50)
    fz = text('FIZZ', .2, .024, C); fz.P[:, :, 0] *= .94
    g += fz.bend(lambda q: np.stack([(.236 + q[:, 2]) * np.sin(q[:, 0] / .236), -(.236 + q[:, 2]) * np.cos(q[:, 0] / .236), q[:, 1] + .172], 1)) + extrude(star(5, .10, .05), .03, C, .008, 1).at((0, .235, .172), (90, 0, 0)) + torus(.234, .014, Y, (0, 0, .062), seg=28, seg2=5) + torus(.234, .014, Y, (0, 0, .285), seg=28, seg2=5)
    fin = extrude([(0, .1), (0, -.17), (.10, -.30), (.235, -.33), (.225, -.14), (.12, .02)], .045, C, .014, 2).at(rot=(90, 0, 0)).at((.165, 0, -.02)); g += ring_of(4, lambda i: fin, off=45)
    g += bead((.014, .008, .05), SHINE, (-.075, -.128, -.11), 7, (24, 0, -30))
    lumps = [(0, 0, -.44, .115), (.10, -.05, -.50, .10), (-.10, -.04, -.51, .11), (.02, .10, -.50, .10), (.17, .03, -.61, .10), (-.17, .05, -.62, .105), (.03, -.13, -.62, .115), (0, .03, -.66, .14), (-.06, .15, -.63, .08)]
    g += sculpt(join(*[ell(r, (x, y, z)) for x, y, z, r in lumps], k=.035), FO, 760, res=52)
    for x, y, z, r, m in ((.30, -.05, -.50, .042, FO), (-.31, -.03, -.47, .05, FO), (.27, .05, -.70, .035, B), (-.28, -.08, -.72, .03, Y), (.21, -.18, -.40, .028, B), (-.23, -.15, -.38, .025, FO)): g += bead(r, m, (x, y, z), 8)
    a.node('body', g.at((0, 0, .06)).at((.02, 0, 0), (0, 16, 0), .86)); a.save()

def jelly():
    """Jelly Wobble: a glossy raspberry jelly with a daft smile. Base at z=0."""
    a = Asset('it_jelly'); J = Mat('#ff2f68', .07); JL = Mat('#ff6d97', .07); PU = Mat('#e02058', .1); n = 10; S = 60
    rows = [(.03, .66), (.12, .665), (.30, .60), (.48, .525), (.60, .465), (.675, .40), (.715, .30), (.73, .15), (.73, 0)]; v = []; f = []
    for k, (z, r) in enumerate(rows):
        for i in range(S): t = 2*pi*i/S; q = r * (1 + .062 * abs(math.cos(n*t/2 + pi/2)) ** 1.0 * (1 if k < 5 else .55 if k == 5 else .2 if k == 6 else 0) - .03); v.append((q*math.cos(t), q*math.sin(t), z))
    for k in range(len(rows) - 1): f += [(k*S+i, k*S+(i+1) % S, (k+1)*S+(i+1) % S, (k+1)*S+i) for i in range(S)]
    g = from_poly(v, f + [tuple(range(S))], [J], sharp=62)
    blobs = [ell((.72, .70, .055), (0, 0, .055))] + [ell((.16, .16, .045), (.62*math.cos(t), .60*math.sin(t), .045)) for t in (.3, 1.2, 2.3, 3.3, 4.1, 5.3)]; g += sculpt(join(*blobs, k=.05), PU, 420, res=60)
    y = lambda x, z: -(np.interp(z, [r[0] for r in rows], [r[1] for r in rows]) * 1.0) 
    for s in (-1, 1): g += eye(.072, .10, (s*.17, y(0, .42) + .045, .42), s*17, -12) + bead((.065, .02, .04), Mat('#ffb3c8', .3), (s*.33, y(0, .29) + .095, .29), 10, (0, 0, s*32))
    m = sculpt(both_of(ell((.115, .05, .11)), half(2, 0)), INK, 200, [(ell((.07, .1, .05), (0, 0, -.095)), paint('#ff8fab'))], res=30); g += m.at((0, y(0, .30) - .012, .325), (-10, 0, 0))
    g += sum((bead((.035, .03, .10), SHINE, (.40*math.cos(t), .40*math.sin(t), .585), 7, (0, 28, math.degrees(t))) for t in (-2.35,)), Geo()) + bead((.05, .03, .02), SHINE, (-.16, -.26, .715), 7) + bead(.03, SHINE, (-.315, -.40, .42), 6)
    g += bead(.10, Mat('#ffd34f', .15), (0, 0, .80), 12) + tube([(0, 0, .88), (.02, 0, .96), (.09, 0, 1.0)], .014, LEAF, 5, 3) + leaf(.15, .045, LEAF2, .3, .2).at((.05, 0, .97), (0, 0, 150))
    a.node('body', g); a.save(ground=True)

def bee():
    """Buzz Bee: chubby, determined and wearing goggles. Flies towards -Y."""
    a = Asset('it_bee'); Y = satin('#ffc62e'); K = soft('#3a2430'); W = Mat('#e8fbff', .2); BL = paint('#ff5d47')
    body = join(ell((.34, .36, .33), (0, .06, 0)), ell((.30, .27, .285), (0, -.20, .03)), ell((.16, .16, .15), (0, .38, -.02)), k=.12)
    bands = [(Sdf(lambda p, c=c: np.abs(p[..., 1] + .10*p[..., 2] - c) - .052, (-9,)*3, (9,)*3), K) for c in (.10, .29)] + [(half(1, .43, -1), K)]
    g = sculpt(body, Y, 640, bands, res=58) + lathe([(0, .055), (.05, .045), (.17, 0)], K, 10).at((0, .52, -.02), (-90, 0, 0))
    # goggles
    for s in (-1, 1):
        g += (lathe([(-.05, .125), (.035, .132), (.055, .118), (.055, .098), (.03, .092)], BL, 16, caps=False) + lathe([(.03, .092), (.045, .055), (.05, 0)], W, 16, caps=False) + bead((.052, .062, .02), INK, (-s*.014, -.006, .052), 12) + bead((.018, .022, .01), SHINE, (-s*.014 - .018, .022, .07), 6)).at((s*.128, -.425, .105), (82, 0, s*17))
        g += tube([(s*.235, -.39, .11), (s*.305, -.24, .12), (s*.315, -.10, .125)], .028, K, 6, 3, flat=.5)
        g += box((.17, .045, .042), K, (s*.125, -.47, .262), (12, s*22, s*14), .014, 1) + bead((.05, .02, .034), Mat('#ff9a6b', .5), (s*.215, -.415, -.045), 7, (0, 0, s*35))
        g += tube([(s*.07, -.24, .27), (s*.10, -.30, .42), (s*.17, -.38, .47)], .016, K, 5, 2) + bead(.042, K, (s*.175, -.385, .475), 7)
        g += tube([(s*.20, -.22, -.17), (s*.24, -.32, -.24), (s*.20, -.40, -.22)], [.042, .038, .045], K, 6, 2) + bead((.06, .07, .05), K, (s*.13, .10, -.33), 6)
    g += tube([(-.06, -.452, -.055), (0, -.462, -.068), (.05, -.455, -.05), (.075, -.445, -.028)], .012, K, 6, 3)
    a.node('body', g)
    for s, n in ((1, 'flap_L'), (-1, 'flap_R')):
        o = [(0, -.03), (.12, -.13), (.32, -.15), (.44, -.05), (.42, .09), (.27, .17), (.09, .10)]; o2 = [(.0, .06), (.10, .09), (.22, .17), (.29, .28), (.22, .36), (.10, .30), (.02, .16)]
        q = Geo()
        for pl in (o, o2): n_ = len(pl); g_ = [Vector((*p, 0)) for p in pl]; q += extrude(pl, .016, glass('#bdf0ff'), 0, 1, smooth=True, res=3) + tube(g_, .017, W, 4, 2, closed=True)
        a.node(n, q.at(scale=(s, 1, 1)).at(rot=(0, -s*24, 0)), (s*.13, .02, .29), 'body')
    a.save()

def snow():
    """Snowball: grinning, frosty, and warm on top."""
    a = Asset('it_snow'); S = Mat('#f4fbff', .7); SH = Mat('#bfe2fa', .6); IC = Mat('#7fd4ff', .08, 0, .12); IC2 = Mat('#c9f1ff', .08, 0, .15); H = satin('#ff5d47'); H2 = satin('#fff0d4'); c = (0, 0, -.06); R = .43
    rng = np.random.default_rng(3); pts = rng.normal(size=(9, 3)); pts /= np.linalg.norm(pts, axis=1)[:, None]; pts = pts[(pts[:, 1] > -.35)]
    g = sculpt(join(ell(R), *[ell(.15, tuple(p * .315)) for p in pts], k=.09), S, 700, (), res=52).at(c)
    for s in (-1, 1): g += eye(.06, .085, (s*.135, -.402, .02), s*18, 4) + bead((.055, .02, .035), Mat('#ffb0b8', .5), (s*.255, -.355, -.095), 9, (0, 0, s*36)) + box((.12, .03, .028), Mat('#5f86c9', .5), (s*.14, -.405, .135), (0, s*16, s*18), .011, 1)
    grin = both_of(ell((.155, .1, .125)), half(2, 0)); g += sculpt(grin, INK, 420, [(both_of(half(2, -.045, -1), ell(1)), CREAM)], res=56).at((0, -.375, -.085), (12, 0, 0)) + sum((box((.008, .012, .045), Mat('#b7c4d8', .5), (x, -.476 + abs(x)*.25, -.108), (0, 0, 0), 0) for x in (-.05, 0, .05)), Geo())
    cry = lambda L, r, m: lathe([(-.05, r*.8), (L*.68, r), (L, 0)], m, 6, sharp=10)
    for (az, el, L, r) in ((-62, -18, .24, .06), (-48, -44, .20, .05), (-86, -36, .17, .045), (64, -10, .22, .058), (80, -32, .2, .05), (50, -42, .16, .045), (150, 0, .26, .065), (175, -22, .2, .05), (200, 6, .22, .055), (120, -20, .2, .05), (235, -16, .2, .05)):
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); g += cry(L, r, IC if r > .05 else IC2).xf(Matrix.Translation(Vector(c) + d * (R - .02)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    # wool hat with ribs
    nn = 64; cr = [(-.045, .365, 0), (-.05, .40, .4), (-.02, .425, 1), (.045, .425, 1), (.08, .40, .4), (.082, .35, 0)]; v = [((r + .014 * k_ * math.cos(pi * i)) * math.cos(2*pi*i/nn), (r + .014 * k_ * math.cos(pi * i)) * math.sin(2*pi*i/nn), z) for z, r, k_ in cr for i in range(nn)]
    cuff = from_poly(v, [(k*nn+i, k*nn+(i+1) % nn, (k+1)*nn+(i+1) % nn, (k+1)*nn+i) for k in range(len(cr)-1) for i in range(nn)], H2, sharp=75); prof = [(.0, .375), (.07, .372), (.16, .33), (.25, .245), (.31, .13), (.335, 0)]; hat = lathe([(z, r) for z, r in prof], [H], 24) 
    hat += cuff
    hat += sculpt(join(ell(.08), *[ell(.045, tuple(np.array(p) * .07)) for p in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (.7, .7, .3), (-.7, .7, .3), (.7, -.7, .3), (-.7, -.7, .3)]], k=.015), H2, 260, res=30).at((0, 0, .375))
    g += hat.at((.03, .04, .17), (-9, 9, 0)); a.node('body', g); a.save()

def bubble():
    """Bubble Shield: a star wand blowing glassy bubbles."""
    a = Asset('it_bubble'); P = paint('#8b5cf0'); Y = paint('#ffc53d'); T = paint('#19b5b0'); R = .235; g = Geo()
    ring = [(R * (1 + .0 * math.cos(6*t)) * math.cos(t), R * math.sin(t), 0) for t in np.linspace(0, 2*pi, 25)[:-1]]; w = tube(ring, .042, Y, 7, 1, closed=True).at(rot=(90, 0, 0)) + ring_of(12, lambda i: bead(.03, CREAM, (R + .036, 0, 0), 5), 'Y') 
    w += lathe([(-.012, 0), (-.012, R - .02), (.012, R - .02), (.012, 0)], glass('#8fe6ff'), 24).at(rot=(90, 0, 0))
    w += lathe([(-.80, 0), (-.79, .035), (-.76, .05), (-.72, .04), (-.70, .032), (-.60, .034), (-.59, .034), (-.50, .035), (-.49, .035), (-.40, .036), (-.39, .036), (-.32, .038), (-.30, .058), (-.27, .058), (-.25, .04), (-.23, .03)], [P, CREAM, T], 14, bands=[2, 2, 2, 2, 0, 0, 1, 1, 0, 0, 1, 2, 2, 2, 2]) + extrude(star(5, .085, .042), .06, T, .012, 1).at((0, -.03, -.30), (90, 0, 0))
    g += w.at((-.14, .06, .16), (0, 24, 0))
    def bub(r, loc, c): return ball(r, glass(c), loc, seg=16) + tube([(r*.80*math.cos(t), 0, r*.80*math.sin(t)) for t in np.linspace(1.9, 2.75, 5)], [r*.03, r*.075, r*.08, r*.07, r*.03], SHINE, 6, 1).at((loc[0], loc[1] - r*.52, loc[2])) + bead(r*.07, SHINE, (loc[0] - r*.50, loc[1] - r*.78, loc[2] + r*.18), 6) + bead((r*.18, r*.06, r*.08), Mat('#ff9be0', .2, 0, .4), (loc[0] + r*.52, loc[1] - r*.62, loc[2] - r*.5), 7, (0, 40, 40))
    g += bub(.31, (.27, -.16, .02), '#2fc4ff') + bub(.17, (.34, -.05, .42), '#ff4fd0') + bub(.115, (-.33, -.18, -.17), '#8b5cff') + bub(.085, (.06, -.22, -.38), '#2fd89a') + bub(.065, (-.12, -.16, .52), '#2fc4ff')
    g += extrude(star(5, .115, .058), .06, Y, .016, 2).at((.27, -.16, .02), (90, 0, 0)).at((0, 0, 0))
    a.node('body', g); a.save()

def frog():
    """Frog Hook: a cheeky frog head whose tongue does the work. Anchor 'tongue' sits in the mouth."""
    a = Asset('it_frog'); G = Mat('#4cc23c', .3); GL = Mat('#c9f07a', .4); GD = Mat('#2f9a3a', .35); M = Mat('#8f1f3f', .5); T = Mat('#ff6f92', .15); CH = Mat('#ff9a8a', .4)
    head = join(ell((.47, .38, .30), (0, 0, -.05)), ell((.40, .34, .19), (0, -.07, -.18)), ell((.165, .165, .165), (.225, -.04, .245)).sym(.02), k=.09); mouth = join(ell((.30, .30, .115), (0, -.36, -.155)), ell((.16, .22, .10), (0, -.36, -.21)), k=.05)
    H = cut(head, mouth, .025); spots = join(ell(.07, (.12, .28, .16)), ell(.05, (-.05, .22, .235)), ell(.055, (-.2, .3, .08)), ell(.045, (.27, .28, .02)), k=0)
    g = sculpt(H, G, 1250, [(both_of(half(2, -.215), Sdf(lambda p: p[..., 1] - .22 - p[..., 2]*.0, (-9,)*3, (9,)*3)), GL), (spots, GD), (mouth.grow(.006), M)], res=80)
    for s in (-1, 1):
        g += bead((.125, .06, .125), Mat('#fffdf2', .12), (s*.23, -.165, .262), 16, (-6, 0, s*8)) + eye(.062, .085, (s*.215, -.215, .262), s*6, -4) + sculpt(both_of(ell((.143, .082, .143)), half(2, .035, -1)), GD, 170, res=36).at((s*.23, -.165, .262), (-6, s*16, s*8))
        g += bead((.075, .03, .055), CH, (s*.35, -.255, -.035), 10, (0, 0, s*52)) + bead(.014, GD, (s*.045, -.375, .055), 6)
    g += sculpt(path([(0, -.12, -.24), (0, -.30, -.225), (0, -.44, -.235), (0, -.54, -.215), (0, -.575, -.15)], [.08, .085, .088, .082, .062], .03).move(), T, 360, res=44).at(scale=(1.25, 1, 1))
    g += bead((.035, .02, .02), SHINE, (-.03, -.632, -.155), 7, (20, 0, 0)); lo, hi = g.bounds(); off = Vector((0, -(lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2)); a.node('body', g.at(off)); a.node('tongue', None, tuple(Vector((0, -.34, -.19)) + off), 'body'); a.save()

def disco():
    """Disco Blast: a mirror ball with coloured facets and music notes."""
    a = Asset('it_disco'); R = .40; nl = 9; cols = ['#ff4fa0', '#ffc53d', '#39d3e6', '#8b5cf0', '#6fe36a', '#ff7a45']; F = [Mat(c, .12, .55, .12) for c in cols]; SV = Mat('#e6ecff', .12, .35, .06); SG = Mat('#ffffff', .1, .2, .5); rng = np.random.default_rng(12); g = ball(R*.965, Mat('#39335c', .4), seg=20)
    P = []; N = []; Ms = []
    for k in range(nl):
        p0 = pi * (k + .06) / nl - pi/2; p1 = pi * (k + .94) / nl - pi/2; pm = (p0 + p1) / 2; n = max(5, int(round(18 * math.cos(pm))))
        for i in range(n):
            t0 = 2*pi*(i + .05)/n; t1 = 2*pi*(i + .95)/n; q = [Vector((math.cos(p)*math.cos(t), math.cos(p)*math.sin(t), math.sin(p))) * R for p, t in ((p0, t0), (p0, t1), (p1, t1), (p1, t0))]; nn = (q[1] - q[0]).cross(q[3] - q[0]); nn = nn.normalized() if nn.length > 1e-9 else Vector((0, 0, 1)); o = nn * .014; q2 = [v + o for v in q]
            u = rng.random(); m = F[(i + 2*k) % 6] if u < .55 else SG if u < .63 else SV
            tri = [(q2[0], q2[1], q2[2]), (q2[0], q2[2], q2[3])] 
            for tr in tri: P.append([tuple(v) for v in tr]); N.append([tuple(nn)] * 3); Ms.append(m)
            for j in range(4):
                b0, b1 = q[j] * .97, q[(j+1) % 4] * .97; e = (b1 - b0).cross(nn); e = e.normalized() if e.length > 1e-9 else nn
                for tr in ((b0, b1, q2[(j+1) % 4]), (b0, q2[(j+1) % 4], q2[j])): P.append([tuple(v) for v in tr]); N.append([tuple(e)] * 3); Ms.append(m)
    g += Geo(np.array(P, float), np.array(N, float), Ms).at(rot=(0, 0, 0)); g = g.at((0, 0, -.05), (0, 12, 0))
    g += (lathe([(.385, .10), (.42, .11), (.455, .085), (.47, .03), (.49, 0)], GOLD, 14) + torus(.05, .016, GOLD, (0, 0, .525), (90, 0, 0), 12, 5)).at((0, 0, -.05), (0, 12, 0))
    def note(m, two=False):
        h = bead((.075, .035, .056), m, (0, 0, 0), 10, (0, -22, 0)) + box((.026, .03, .27), m, (.058, 0, .135), bevel=.008, seg=1)
        if two: return h + h.at((.2, 0, .035)) + box((.236, .034, .062), m, (.158, 0, .285), (0, -10, 0), .012, 1)
        return h + tube([(.058, 0, .262), (.115, 0, .215), (.15, 0, .15), (.125, 0, .09)], [.03, .028, .02, .008], m, 6, 3, flat=.8)
    g += note(Mat('#ff4fa0', .15, 0, .2), True).at((-.56, -.20, .20), (0, -12, 12), .95) + note(Mat('#ffc53d', .15, 0, .2)).at((.42, -.22, .24), (0, 14, -10), 1.05) + note(Mat('#39d3e6', .15, 0, .2)).at((.40, -.26, -.50), (0, 10, -8), .9) + note(Mat('#8b5cf0', .15, 0, .2)).at((-.50, -.16, -.46), (0, -14, 8), .8)
    for x, z, r in ((-.25, .50, .06), (.50, -.05, .055), (-.55, -.10, .045)): g += extrude(star(4, r, r*.3), .03, SHINE, .006, 1).at((x, -.22, z), (90, 0, 0))
    a.node('body', g); a.save()

def comet():
    """Comet Ride: a beaming comet with a mane of light and a flowing tail towards +Y."""
    a = Asset('it_comet'); B = Mat('#37c6e8', .22, 0, .16); BL = Mat('#a8f2ff', .25, 0, .25); Y = Mat('#ffd34f', .25, 0, .42); O = Mat('#ff9340', .25, 0, .36); P = Mat('#ff5aa8', .25, 0, .32); V = Mat('#8b5cf0', .25, 0, .28); cy = -.27
    tip = []; NP = 7
    for i in range(NP):
        t = 2*pi*i/NP + pi/2; c, q = math.cos(t), math.sin(t); tip += [path([(c*.17, 0, q*.17), (c*.31, .015, q*.31), (c*.43, .10, q*.43), (c*.485, .20, q*.485)], [.135, .092, .045, .012], .02)]
    g = sculpt(join(ell((.27, .255, .27)), *tip, k=.06), B, 1000, [(Sdf(lambda p: .375 - np.hypot(p[..., 0], p[..., 2]), (-9,)*3, (9,)*3), Y), (ell((.215, .3, .185), (0, -.25, -.06)), BL)], res=76).at((0, cy, 0))
    for s in (-1, 1): g += eye(.05, .076, (s*.10, cy - .232, .055), s*18, 6) + bead((.045, .02, .03), P, (s*.18, cy - .205, -.05), 8, (0, 0, s*36))
    g += sculpt(both_of(ell((.088, .05, .092)), half(2, 0)), INK, 260, [(ell((.055, .1, .045), (0, 0, -.08)), P)], res=44).at((0, cy - .25, -.03), (12, 0, 0))
    # tail ribbons
    def rib(m, x, z, r, L, ph, amp=.07): return tube([(x*(1 - .35*u) + amp*math.sin(ph + u*4.2)*u, cy + .12 + L*u, z*(1 - .35*u) + amp*math.cos(ph + u*4.2)*u + .10*u*u) for u in np.linspace(0, 1, 6)], [r, r*1.05, r*.9, r*.66, r*.36, .006], m, 7, 2)
    g += rib(Y, 0, .02, .19, 1.0, 0, .05) + rib(O, .13, .09, .125, .86, 1.2) + rib(P, -.13, .10, .125, .92, 2.6) + rib(P, .12, -.10, .115, .78, .3) + rib(V, -.11, -.11, .12, .84, 4.0) + rib(V, 0, .17, .10, .74, 5.2)
    for x, y, z, r, m in ((.27, .30, .22, .05, Y), (-.28, .42, .02, .042, BL), (.22, .56, -.12, .04, P), (-.14, .66, .30, .045, Y), (.10, .80, .16, .03, BL)): g += extrude(star(5, r*1.3, r*.65), .035, m, 0, 1).at((x, y, z), (70, 0, 30))
    a.node('body', g); a.save()

def ice():
    """Big ice cube that surrounds a frozen kart. Base at z=0; hollow-looking, with frost on a few edges."""
    a = Asset('it_ice'); X, Y, Z = 1.3, 1.3, 1.9; F = Mat('#f1fbff', .55); FB = Mat('#c4ecff', .3); G = glass('#1fa4ff'); G2 = glass('#ffffff'); rng = np.random.default_rng(5)
    v = [(x*X*(1 - .05*(z > 0)) + rng.uniform(-.03, .03)*(z > 0), y*Y*(1 - .05*(z > 0)) + rng.uniform(-.03, .03)*(z > 0), z*(Z - .02)) for x in (-1, 1) for y in (-1, 1) for z in (0, 1)]; v = [(max(-X + .001, min(X - .001, p[0])), max(-Y + .001, min(Y - .001, p[1])), p[2]) for p in v]
    g = from_poly(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], G, bevel=.17, seg=2)
    # big light facets floating just outside the faces
    def facet(pts, k): return from_poly([(p[0], -X*.985 - .004 + p[1]*.05*.68, p[1]) for p in pts], [tuple(range(len(pts)))], G2, solidify=.012).at(rot=(0, 0, 90*k))
    g += facet([(-.95, .5), (-.6, .32), (.1, 1.55), (-.35, 1.62)], 0) + facet([(.22, .3), (.42, .28), (.95, 1.3), (.8, 1.45)], 0) + facet([(-.8, .4), (-.4, .3), (.45, 1.6), (0, 1.62)], 1) + facet([(-.9, .8), (-.55, .4), (.0, 1.5), (-.5, 1.6)], 3) + facet([(.2, .35), (.7, .3), (.95, .9), (.6, 1.5)], 2)
    C = [Vector(q) for q in v]; idx = {(-1, -1): (0, 1), (-1, 1): (2, 3), (1, -1): (4, 5), (1, 1): (6, 7)}
    # frost clinging to some edges
    def frost(p, q, r, n, seed, m=F):
        rg = np.random.default_rng(seed); p, q = Vector(p), Vector(q); n = math.ceil((q - p).length / (r * 1.3)); S = [ell((r*rg.uniform(.9, 1.2),) * 3, tuple(p.lerp(q, (i + .5)/n))) for i in range(n)]; return sculpt(join(*S, k=r*.9), m, 50 + 17*n, res=60)
    ins = lambda c, d=.10: Vector((c.x * (1 - d/X), c.y * (1 - d/Y), min(c.z, Z - .11) if c.z > 1 else .1))
    T = {k: ins(C[i[1]]) for k, i in idx.items()}; B0 = {k: ins(C[i[0]]) for k, i in idx.items()}
    g += frost(T[(-1, -1)], T[(1, -1)], .098, 11, 1) + frost(T[(1, -1)], T[(1, 1)], .098, 10, 2) + frost(T[(-1, 1)], T[(-1, -1)].lerp(T[(-1, 1)], .35), .09, 7, 3) + frost(T[(1, -1)], T[(1, -1)].lerp(B0[(1, -1)], .55), .092, 5, 4) + frost(T[(-1, -1)], T[(-1, -1)].lerp(B0[(-1, -1)], .3), .09, 3, 5)
    g += frost(B0[(-1, -1)], B0[(1, -1)].lerp(B0[(-1, -1)], .35), .092, 7, 6, FB) + frost(B0[(1, 1)], B0[(1, -1)], .092, 9, 7, FB) + frost(B0[(-1, 1)], T[(-1, 1)], .088, 7, 8, FB)
    for x, L, k in ((-.85, .34, 0), (-.6, .2, 0), (-.05, .28, 0), (.45, .42, 0), (.72, .24, 0), (-.5, .3, 1), (.1, .4, 1), (.6, .22, 1)): g += lathe([(0, 0), (L*.55, .035), (L, .062), (L + .05, .03)], FB, 7).at((x, -X*.94, Z - .13 - L)).at(rot=(0, 0, 90*k))
    # trapped air bubbles
    for i in range(9): g += bead(rng.uniform(.03, .06), G2, tuple(rng.uniform((-1, -1.1, .3), (1, -.7, 1.5))), 7)
    a.node('body', g); a.save(ground=True)

if __name__ == '__main__':
    ALL = dict(it_berry=berry, it_fizz=fizz, it_jelly=jelly, it_bee=bee, it_snow=snow, it_bubble=bubble, it_frog=frog, it_disco=disco, it_comet=comet, it_ice=ice)
    for n, f in ALL.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('items', 1.2)
