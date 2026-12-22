"""Tumbletown scenery: a sunny, wonky toy city at golden hour. Base at z=0, front faces -Y, metres."""
from kit import *
import kit, random

# ------------------------------------------------------------------ palette
CORAL = satin('#ff6f59'); BUTTER = satin('#ffcf5c'); TEAL = satin('#1fa8a1'); SKY = satin('#69bff0'); CREAM = satin('#fff0d4'); ROSE = satin('#cf5f6c'); ROSE2 = satin('#e0808a')
P_CORAL = paint('#ff5f4a'); P_BUTTER = paint('#ffc53d'); P_TEAL = paint('#12968f'); P_SKY = paint('#4fb2ec'); P_CREAM = paint('#fff4de'); P_ROSE = paint('#c44f60')
WOOD = satin('#b5713f'); WOOD2 = satin('#8a4f2b'); LEAF = soft('#62b944'); LEAF2 = soft('#3f9a4a'); LEAF3 = soft('#9ad14f'); STONE = satin('#e9d3b0'); STONE2 = satin('#d2b48c'); PINK = satin('#ff9fb2'); ASPH = Mat('#4a4f63', .7)
PANE = Mat('#4a93b8', .1); PANE2 = Mat('#7cc6de', .1); WARM = glow('#ffc766', .5); WARM2 = glow('#ffdf9a', .55); NIGHT = Mat('#2b2f4a', .35); GOLD = Mat('#ffc23a', .25, .6); STEEL = Mat('#c9d1dc', .3, .8)

# ------------------------------------------------------------------ helpers
def flat(Q, mat, want):
    """Flat-shaded quads or triangles (n, 3 or 4, 3), each turned so its normal agrees with want (n, 3)."""
    Q = np.asarray(Q, float); W = np.broadcast_to(np.asarray(want, float), (len(Q), 3)); T = Q if Q.shape[1] == 3 else np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); W = W if Q.shape[1] == 3 else np.concatenate([W, W])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); k = L > 1e-9; T = T[k]; n = n[k] / L[k][:, None]; W = W[k]; fl = (n * W).sum(1) < 0; T[fl] = T[fl][:, ::-1]; n[fl] *= -1
    return Geo(T, np.repeat(n[:, None], 3, 1), [mat] * len(T))
def firm(g, ang=50):
    """Area-weighted normals: big flat faces stay flat and only the rounded edges shade softly."""
    P = g.P.reshape(-1, 3); fn = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0]); ln = np.linalg.norm(fn, axis=1, keepdims=True); u = fn / (ln + 1e-12); c = math.cos(math.radians(ang))
    _, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); inv = inv.reshape(-1); order = np.argsort(inv, kind='stable'); cuts = np.flatnonzero(np.diff(inv[order])) + 1; N = np.zeros((len(P), 3))
    for grp in np.split(order, cuts): f = grp // 3; w = (u[f] @ u[f].T > c); N[grp] = w @ fn[f]
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; return Geo(g.P, N.reshape(-1, 3, 3), g.M)
def warp(g, fn, e=1e-3):
    """Bend geometry through fn(Nx3)->Nx3 and carry the shading normals along."""
    P = g.P.reshape(-1, 3); J = np.stack([(fn(P + np.eye(3)[i] * e) - fn(P - np.eye(3)[i] * e)) / (2 * e) for i in range(3)], -1); N = np.einsum('nji,nj->ni', np.linalg.inv(J), g.N.reshape(-1, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return Geo(fn(P).reshape(-1, 3, 3), N.reshape(-1, 3, 3), g.M)
def sway(h, ax=.8, ay=0., f=1.):
    """Gentle S-shaped lean that is zero at the ground."""
    def fn(p): q = p.copy(); t = p[:, 2] / h; w = np.sin(pi * t * f) * .6 + t * .4; q[:, 0] += ax * w; q[:, 1] += ay * w; return q
    return fn
def rr(rows, mat, bands=None, cs=3, ang=50, caps=True):
    """Upright solid with rounded-rectangle sections. rows: (z, half x, half y, corner radius[, turn in degrees])."""
    v = []; f = []; idx = []; n = 4 * (cs + 1)
    for row in rows:
        z, hx, hy, r = row[:4]; tw = math.radians(row[4]) if len(row) > 4 else 0; r = max(1e-3, min(r, hx, hy))
        for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(cs + 1): a = pi / 2 * (k + i / cs); x = sx * (hx - r) + r * math.cos(a); y = sy * (hy - r) + r * math.sin(a); v.append((x * math.cos(tw) - y * math.sin(tw), x * math.sin(tw) + y * math.cos(tw), z))
    for k in range(len(rows) - 1):
        for i in range(n): f.append((k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i)); idx.append(bands[k] if bands else 0)
    if caps: f += [tuple(range(n)), tuple((len(rows)-1)*n+i for i in range(n))]; idx += [bands[0] if bands else 0, bands[-1] if bands else 0]
    return firm(from_poly(v, f, mat, idx), ang)
def block(w, d, h, mat, r=.8, e=.35, z=0, cs=3, es=2, loc=(0, 0), rot=0):
    """Toy block standing on z, with soft edges all round."""
    q = [(e * (1 - math.sin(pi/2*i/es)), e * (1 - math.cos(pi/2*i/es))) for i in range(es + 1)]      # (inset, height)
    rows = [(z + b, w/2 - a, d/2 - a, max(r - a, .05)) for a, b in q]; rows += [(z + h - b, w/2 - a, d/2 - a, max(r - a, .05)) for a, b in reversed(q)]
    return rr(rows, mat, cs=cs).at((*loc, 0), (0, 0, rot))
def walls(gaps, hx, hy, r, mat, cs=2, soft_=.9):
    """Open wall made of storeys. gaps: (bottom, top) of each visible storey; shade rows sit just inside the joints."""
    rows = []
    for a, b in gaps: rows += [(a + .04, hx, hy, r), (a + soft_, hx, hy, r), (b - soft_, hx, hy, r), (b - .04, hx, hy, r)]
    return rr(rows, mat, cs=cs, caps=False)
def spin(prof, mat, seg=24, fn=None, sharp=45):
    """Lathe about Z whose material slot is fn(row, segment). prof rows: (z, radius)."""
    v = [(r * math.cos(2*pi*i/seg), r * math.sin(2*pi*i/seg), z) for z, r in prof for i in range(seg)]; f = []; idx = []
    for k in range(len(prof) - 1):
        for i in range(seg): j = (i + 1) % seg; f.append((k*seg+i, k*seg+j, (k+1)*seg+j, (k+1)*seg+i)); idx.append(fn(k, i) if fn else 0)
    for k in (0, len(prof) - 1):
        if prof[k][1] > 1e-4: f.append(tuple(k*seg+i for i in range(seg))); idx.append(fn(max(0, k - 1), 0) if fn else 0)
    return from_poly(v, f, mat, idx, sharp)
def offs(poly, t):
    """Grow a counter-clockwise convex outline by t."""
    p = np.array(poly, float); a = np.roll(p, 1, 0); b = np.roll(p, -1, 0); nr = lambda d: np.stack([d[:, 1], -d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-12); n1 = nr(p - a); n2 = nr(b - p); m = n1 + n2; return p + m * (t / np.maximum((m * n1).sum(1), .3))[:, None]
def outline(w, h, arch=0, seg=4):
    """Window outline standing on z=0: arch 0 square, 1 full round top, in between flatter."""
    if not arch: return [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)]
    rise = w / 2 * arch; return [(-w/2, 0), (w/2, 0)] + [(w/2 * math.cos(pi*i/seg), h - rise + rise * math.sin(pi*i/seg)) for i in range(seg + 1)]
def _at(p, y): return np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], 1)
def frame(poly, mat, t=.22, d=.22, c=.07, back=.06):
    """Raised moulding around an outline, facing -Y, sitting on y=0."""
    p = np.array(poly, float); W = [(1, 0), (1, 1), (0, 1), (-1, .3)]
    if c: c = min(c, t * .4); R = [_at(offs(p, t), .05), _at(offs(p, t), -d + c), _at(offs(p, t - c), -d), _at(offs(p, c * .5), -d), _at(p, -back)]
    else: R = [_at(offs(p, t), .05), _at(offs(p, t - .06), -d), _at(p, -d), _at(p, -back)]; W = [W[0], W[2], W[3]]
    cen = _at(p, 0).mean(0); g = Geo()
    for k in range(len(W)):
        A, B = R[k], R[k + 1]; Q = np.stack([A, np.roll(A, -1, 0), np.roll(B, -1, 0), B], 1); mid = Q.mean(1); o = mid - cen; o[:, 1] = 0; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9; g += flat(Q, mat, o * W[k][0] + np.array([0, -1, 0]) * W[k][1])
    return g
def bar(w, h, d, mat, x=0, z=0, y=0):
    """Cheap glazing bar: a front and two long sides."""
    A = np.array([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)]); B = A + (0, -d, 0); i, j = ((0, 3), (1, 2)) if h > w else ((0, 1), (3, 2)); o = np.array([(-1, 0, 0), (1, 0, 0)] if h > w else [(0, 0, -1), (0, 0, 1)], float)
    return (flat(B[None], mat, (0, -1, 0)) + flat([(A[i[0]], A[i[1]], B[i[1]], B[i[0]]), (A[j[0]], A[j[1]], B[j[1]], B[j[0]])], mat, o)).at((x, y, z))
def pane(poly, mat, y=-.06):
    p = _at(np.array(poly, float), y); m = p.mean(0); return flat(np.stack([p, np.roll(p, -1, 0), np.broadcast_to(m, p.shape)], 1), mat, (0, -1, 0))
def tile(w, h, d, mat, x=0, z=0, y=0, c=.05):
    """Raised plate with a soft rim, centred at (x, z), its back at y, facing -Y."""
    c = min(c, d * .6, w * .3, h * .3); a = lambda i, yy: _at(np.array([(-w/2+i, -h/2+i), (w/2-i, -h/2+i), (w/2-i, h/2-i), (-w/2+i, h/2-i)]), yy); A, B, C = a(0, .04), a(0, -d + c), a(c, -d); o = np.array([(0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)], float)
    q = lambda U, V: np.stack([U, np.roll(U, -1, 0), np.roll(V, -1, 0), V], 1); return (flat(q(A, B), mat, o) + flat(q(B, C), mat, o + np.array([0, -1, 0])) + flat(C[None], mat, (0, -1, 0))).at((x, y, z))
def win(w, h, fr, pn=PANE, arch=0, mull=1, sill=None, t=.2, d=.24, seg=4, c=0):
    """Window standing on z=0 against the wall y=0. mull: 0 none, 1 cross, 2 upright only."""
    o = outline(w, h, arch, seg); g = frame(o, fr, t, d, c) + pane(o, pn)
    if mull: g += bar(.12, h, .13, fr, 0, h/2, -.03)
    if mull == 1: g += bar(w, .12, .12, fr, 0, h * (.5 if not arch else .52), -.03)
    if sill: g += bar(w + 2*t + .3, .24, d + .22, sill, 0, -t - .02)
    return g
def face(g, k, dist, x=0, z=0): return g.at((x, -dist, z)).at(rot=(0, 0, 90 * k))
def door(w, h, fr, leaf, arch=1, glass_=WARM):
    o = outline(w, h, arch, 5); g = frame(o, fr, .28, .34) + pane(o, leaf) + bar(.08, h * .9, .1, fr, 0, h * .45, -.05)
    for s in (-1, 1): g += tile(w * .3, h * .32, .1, glass_, s * w * .24, h * .56, -.05, .03) + tile(w * .3, h * .22, .1, fr, s * w * .24, h * .2, -.05, .04) + blob(.09, GOLD, (s * .2, -.2, h * .4), 5)
    return g.at((0, 0, .29)) + box((w + 1.2, 1.1, .24), STONE, (0, -.45, .12), bevel=.06, seg=1)
def awning(w, out, drop, n, m1, m2, z=0, seg=3):
    """Striped scalloped awning hanging from the wall y=0 with its top at z."""
    v = []; f = []; idx = []; pr = [(-out * math.sin(pi/2*i/seg)**1.15, -drop * (1 - math.cos(pi/2*i/seg))) for i in range(seg + 1)]
    for y, zz in pr: v += [(-w/2 + w*i/n, y, zz) for i in range(n + 1)]
    for k in range(seg):
        for i in range(n): a = k*(n+1)+i; f.append((a, a+1, a+n+2, a+n+1)); idx.append(i % 2)
    sw = w / n; top = seg * (n + 1)
    for i in range(n):
        x0 = -w/2 + sw*(i+.5); b = len(v); v += [(x0 + sw/2 * math.cos(pi*q/4), -out - .03, -drop - .28 - sw * .42 * math.sin(pi*q/4)) for q in range(5)]; f.append((top + i, top + i + 1, *range(b, b + 5))); idx.append(i % 2)
    return from_poly(v, f, [m1, m2], idx, 40, solidify=.09).at((0, 0, z))
def stand(g): return g.at(rot=(90, 0, 0))
def sign(body, size, mat, z, y, x=0, d=.16, res=3):
    """Block letters standing up and facing -Y, with rounder curves than kit.text and no hidden back."""
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = body; cu.size = size; cu.extrude = d / 2; cu.resolution_u = res; cu.align_x = cu.align_y = 'CENTER'; cu.offset = size * .012
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); g = kit._from_object(o, [mat], 40); k = ~(g.N[:, :, 2] < -.9).all(1); return Geo(g.P[k], g.N[k], [m for m, q in zip(g.M, k) if q]).at((x, y, z), (90, 0, 0))
def blob(r, mat, loc=(0, 0, 0), seg=10, squash=1., k=0):
    k = k or max(4, seg // 2); return lathe([(-math.cos(pi*i/k), math.sin(pi*i/k) if 0 < i < k else 0) for i in range(k + 1)], mat, seg, sharp=180).at(loc, (0, 0, 0), (r, r, r * squash))
def bricks(rng, n, xs, zs, mat, w=.95, h=.4):
    g = Geo()
    for _ in range(n): x = rng.uniform(*xs); z = rng.uniform(*zs); g += bar(w, h, .09, mat, x, z) + bar(w * .6, h, .09, mat, x + rng.choice((-.5, .5)) * w * .8, z + h * 1.25)
    return g
def flag(mat, w=1.6, h=.9):
    v = [(w*i/4, .13*math.sin(i*1.5), s*h/2*(1 - .12*i)) for s in (1, -1) for i in range(5)]; return from_poly(v, [(i, i+1, i+6, i+5) for i in range(4)], mat, solidify=.05)
def bush(r, mat, loc=(0, 0, 0), seed=0, n=5, seg=8):
    rng = random.Random(seed); g = blob(r, mat, (0, 0, r*.7), seg)
    for i in range(n): a = 2*pi*i/n + rng.random(); g += blob(r * rng.uniform(.5, .68), mat, (r*.7*math.cos(a), r*.7*math.sin(a), r * rng.uniform(.45, 1.)), seg)
    return g.at(loc)
def daisy(R, pet, mid, n=8, d=.12):
    """Flower head facing +Z."""
    return ring_of(n, lambda i: blob(1, pet, seg=6, k=3).at((R*.66, 0, 0), (0, 0, 0), (R*.37, R*.23, d))) + blob(1, mid, seg=9).at(scale=(R*.34, R*.34, d*1.8))
def pick(rng, p=.35): return WARM if rng.random() < p else PANE

# ------------------------------------------------------------------ towers
def tower_a():
    """Stepped alphabet-block tower."""
    a = Asset('ci_tower_a'); rng = random.Random(4); g = Geo(); z = 0
    L = [(13.4, 9.2, CORAL, CREAM, 0, 0), (11, 8.6, BUTTER, P_CORAL, .5, 5), (8.6, 7.4, TEAL, P_BUTTER, -.4, -6), (6.2, 4.6, CREAM, P_TEAL, .2, 4)]
    for i, (w, h, m, tr, dx, rot) in enumerate(L):
        b = block(w, w, h, m, .75, .42)
        for k in range(4):
            fr = lambda ww, hh: frame([(-ww/2, 0), (ww/2, 0), (ww/2, hh), (-ww/2, hh)], tr, .38, .2, .1, back=-.03)
            b += face(fr(w - 2.3, h - 2.1), k, w/2, 0, 1.05)
            if i == 0:
                if k == 0: b += face(door(2.6, 4.4, P_BUTTER, P_TEAL), 0, w/2) + face(awning(4.4, 1.5, .9, 6, P_TEAL, P_CREAM, 5.9), 0, w/2)
                for x in (-3.6, 3.6) if k == 0 else (-3.4, 0, 3.4):
                    for zz in ((1.7, 5) if k != 2 else (5,)): b += face(win(1.7, 2.1, P_CREAM, pick(rng), 0, 1, P_BUTTER), k, w/2, x, zz)
            if i == 1:
                for x in (-2.4, 0, 2.4) if k != 2 else (-2, 2): b += face(win(1.35, 3.7, P_CREAM, pick(rng, .5), 1, 1, P_CORAL), k, w/2, x, 2.3)
            if i == 2:
                if k == 0: b += face(stand(extrude(star(5, 2.35, 1.2), .4, P_BUTTER, .12, 2)), 0, w/2 + .1, 0, 3.65) + face(ball((.62, .2, .62), P_CORAL, seg=12), 0, w/2 + .3, 0, 3.6)
                else: b += face(win(1.4, 2.6, P_CREAM, pick(rng, .5), 1, 1), k, w/2, -1.4, 2.4) + face(win(1.4, 2.6, P_CREAM, pick(rng, .5), 1, 1), k, w/2, 1.4, 2.4)
            if i == 3: b += face(win(1.7, 1.9, P_CORAL, WARM, 1, 1), k, w/2, 0, 1.3)
        g += b.at((dx, 0, z), (0, 0, rot)); z += h
    g += rr([(z, 3.5, 3.5, .7), (z+.35, 3.6, 3.6, .8), (z+.7, 3.4, 3.4, .7), (z+1.8, 2.0, 2.0, .6), (z+2.9, .8, .8, .4), (z+3.35, .3, .3, .2)], P_CORAL).at((.2, 0, 0), (0, 0, 4)) + blob(.55, GOLD, (.2, 0, z+3.7), 12)
    a.node('body', g); a.save(ao_dist=2.4, ground=True)

def tower_b():
    """Round tower with ring balconies and a striped bell roof."""
    a = Asset('ci_tower_b'); rng = random.Random(8); S = 20; R = 5.5
    g = spin([(0, 6.5), (.9, 6.5), (1.15, 6.25), (1.2, R)], [STONE], S) + spin([(z, R - .13 * f) for f, (p, q) in enumerate(((1.2, 5.15), (6.06, 10.55), (11.46, 15.95), (16.86, 21.2))) for z in (p + .04, p + .9, q - .9, q - .04)], [TEAL, SKY, BUTTER, CORAL], S, lambda k, i: k // 4)
    for f, (z, tr, rail) in enumerate(((5.7, P_CREAM, P_CORAL), (11.1, P_CREAM, P_TEAL), (16.5, P_CREAM, P_CORAL))):
        r = 6.9 - .2 * f; g += spin([(z-.55, R-.3), (z-.1, r-.25), (z, r), (z+.28, r), (z+.36, r-.1), (z+.36, R-.4)], [tr], S)
        g += spin([(z+1.22, r-.32), (z+1.22, r-.06), (z+1.46, r-.06), (z+1.46, r-.32), (z+1.22, r-.32)], [rail], S)
        g += ring_of(13, lambda i: bar(.22, .95, .2, rail, 0, z+.8, -r+.3) )
        if f == 0: g += ring_of(2, lambda i: (box((1.5, .5, .5), P_CORAL if f else P_BUTTER, (0, 0, .25), bevel=.06, seg=1) + sum((blob(.3, c, (x, 0, .6), 6) for x, c in ((-.45, LEAF), (0, PINK), (.45, LEAF))), Geo())).at((0, -r-.12, z+.55)), off=40)
    for f, (z, h, m) in enumerate(((6.5, 3.4, P_CREAM), (11.9, 3.4, P_CORAL), (17.3, 2.9, P_CREAM))): g += ring_of(7, lambda i: win(1.6, h, m, pick(rng, .4), 1, 1).at((0, -(R-.13-.13*f), z)), off=0)
    g += door(2.4, 3.8, P_CREAM, P_CORAL).at((0, -R-.02, 0)) + box((3.6, 2.2, .24), STONE, (0, -6.2, .12), bevel=.08, seg=1)
    for i in range(1, 7): g += win(1.3, 1.5, P_BUTTER, WARM2 if i % 2 else PANE, 1, 1).at((0, -R+.04, 2.4)).at(rot=(0, 0, 360*i/7))
    g += spin([(21.2, R-.6), (21.35, 6.2), (21.7, 6.35), (22.0, 6.1), (23.2, 4.3), (24.5, 2.6), (25.8, 1.25), (26.6, .55)], [P_CORAL, P_CREAM], S, lambda k, i: 1 if k > 2 and i % 4 < 2 else 0) + blob(.6, GOLD, (0, 0, 26.7), 10) + cyl((0, 0, 26.7), (0, 0, 28), .08, GOLD, seg=6)
    g += flag(P_BUTTER, 1.5, .8).at((.05, 0, 27.55))
    a.node('body', warp(g, sway(28, .45))); a.save(ao_dist=2, ground=True)

def tower_c():
    """Slim swaying tower with a striped crown and antenna."""
    a = Asset('ci_tower_c'); rng = random.Random(3)
    g = block(13, 13, 5.4, CREAM, 1.2, .4) + block(11, 11, 1.1, P_CORAL, 1.1, .35, 5.4)
    for k in range(4):
        for x in (-4.1, 0, 4.1):
            if k == 0 and x == 0: g += face(door(2.6, 3.9, P_CORAL, P_TEAL), 0, 6.5)
            else: g += face(win(2.5, 3, P_CORAL, WARM if k != 2 else PANE, .5, 2, None, .28, .3, 4, .07), k, 6.5, x, 1)
    g += face(awning(4.2, 1.6, .7, 6, P_BUTTER, P_CREAM, 5.15), 0, 6.5)
    H = [(6.4, 4.2), (30.4, 3.35)]; hw = lambda z: H[0][1] + (H[1][1] - H[0][1]) * (z - H[0][0]) / 24
    zs = np.linspace(6.4, 30.4, 5); g += rr([(z, hw(z), hw(z), 1.0) for z in zs], [SKY])
    for k in range(4):
        for i in range(7):
            z = 7.5 + i * 3.25; w = 1.6 - .05 * i; g += sum((face(win(w, 2.2, P_CREAM, pick(rng, .38), 0, 0, None, .18, .2).at(rot=(-2, 0, 0)), k, hw(z) - .0, s * (hw(z) * .43), z) for s in (-1, 1)), Geo())
        g += face(tile(.32, 23.6, .3, P_BUTTER, 0, 0, 0, .1).at(rot=(-2.03, 0, 0)), k, hw(18.4), 0, 18.4)
    z = 30.2; cols = [P_CORAL, P_CREAM]
    for i, (w, h) in enumerate(((4.1, 1.15), (4.5, 1.15), (4.75, 1.15), (4.5, 1.15), (3.8, 1.15), (2.7, 1.1))): g += block(2*w, 2*w, h, cols[i % 2], 1.2, .32, z, 3, 1); z += h - .02
    g += spin([(z-.05, 1.7), (z+.4, 1.6), (z+.8, 1.2), (z+1.05, .5), (z+1.1, .16), (39.3, .1)], [P_TEAL, GOLD], 14, lambda k, i: 1 if k > 3 else 0) + torus(.55, .1, P_CORAL, (0, 0, 38.35), seg=12, seg2=5) + torus(.36, .08, P_CREAM, (0, 0, 38.8), seg=10, seg2=5) + blob(.42, glow('#ff5a48', .7), (0, 0, 39.58), 10)
    a.node('body', warp(g, sway(40, 1.3))); a.save(ao_dist=2, ground=True)

def tower_d():
    """Brick apartment block with bay windows and a rooftop garden."""
    a = Asset('ci_tower_d'); rng = random.Random(11); W, D, H = 13.4, 11, 18.4
    g = walls([(1.2, 5.2), (5.55, 9.5), (9.85, 13.8), (14.15, H - .3)], W/2, D/2, .5, ROSE) + block(W + .5, D + .5, 1.2, STONE, .6, .2, 0, 2, 1)
    for z in (5.2, 9.5, 13.8): g += block(W + .22, D + .22, .35, P_CREAM, .55, .1, z, 1, 1)
    g += block(W + 1, D + 1, .8, P_CREAM, .7, .3, H - .3, 2) 
    bay = Geo(); bw, bd = 3.5, 1.35
    def prism(z0, z1, s, m): p = [(-bw/2*s, 0), (-bw*.29*s, -bd*s), (bw*.29*s, -bd*s), (bw/2*s, 0), (bw/2*s, .3), (-bw/2*s, .3)]; return from_poly([(x, y, z0) for x, y in p] + [(x, y, z1) for x, y in p], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i+1) % 6, 6 + (i+1) % 6, 6+i) for i in range(6)], m, sharp=20)
    sl = math.hypot(bw*.21, bd); ang = math.degrees(math.atan2(bd, bw*.21))
    for s in (-1, 1):
        x0 = s * 4.0; b = prism(2.02, 17.08, 1, BUTTER) + prism(1.55, 2.0, 1.1, P_CREAM) + prism(17.1, 17.55, 1.14, P_CREAM) + from_poly([(-2, 0, 17.5), (-1.15, -1.5, 17.5), (1.15, -1.5, 17.5), (2, 0, 17.5), (0, 0, 19.2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (0, 3, 4), (0, 1, 2, 3)], P_TEAL)
        for i in range(4):
            z = 2.5 + i * 3.85; b += win(1.45, 2.5, P_CREAM, pick(rng, .45), 0, 1).at((0, -bd, z)); b += tile(1.9, .5, .16, P_CORAL if i % 2 else P_TEAL, 0, z - .62 if i else z - .45, -bd)
            for q in (-1, 1): b += win(.75, 2.5, P_CREAM, PANE2, 0, 0, None, .13, .16).at(rot=(0, 0, q * ang)).at((q * bw * .395, -bd/2, z))
        g += b.at((x0, -D/2, 0))
    g += door(2.2, 3.7, P_CREAM, P_TEAL).at((0, -D/2 - .22, 0)) + awning(3.2, 1.4, .7, 4, P_CORAL, P_CREAM, 5).at((0, -D/2 - .1, 0))
    for z in (6.1, 10.4, 14.6):
        g += face(win(1.8, 2.6, P_CREAM, pick(rng, .5), .6, 1), 0, D/2, 0, z) + box((2.8, 1, .25), P_CREAM, (0, -D/2 - .5, z - .25), bevel=.06, seg=1) + box((2.8, .16, .16), P_TEAL, (0, -D/2 - .92, z + .75), bevel=0)
        for i in range(6): g += bar(.14, .9, .12, P_TEAL, -1.3 + .52*i, z + .3, -D/2 - .86)
    for k in (1, 3):
        for z in (1.9, 6.1, 10.4, 14.6): g += sum((face(win(1.5, 2.3, P_CREAM, pick(rng, .35), 0, 1, P_BUTTER), k, W/2, x, z) for x in (-3, 0, 3) if (z > 2 or x) and (k == 1 or x)), Geo())
    for k, xs in ((1, (-4.6, 4.6)), (3, (-4.6, 4.6)), (0, (-1.9, 1.9))): g += face(bricks(rng, 4, xs, (2, 17.5), ROSE2), k, W/2 if k else D/2)
    T = H + .5; g += box((W - .6, D - .6, .3), LEAF3, (0, 0, T), bevel=.08, seg=1); tree = lambda s, m: (cyl((0, 0, 0), (0, 0, 1.3), .16, WOOD, seg=6) + blob(1.15, m, (0, 0, 2.3), 8)).at(scale=s)
    g += tree(1.35, LEAF2).at((-4.4, -2.6, T)) + tree(1.0, LEAF).at((-2.6, 2.4, T)) + tree(1.25, LEAF).at((4.8, 2.6, T)) + bush(.7, LEAF2, (1.2, 3.6, T), 3, 2, 7) + bush(.6, LEAF, (-5, 1.2, T), 2, 2, 7)
    g += cyl((2.6, -2.2, T), (2.6, -2.2, T + 2.8), .08, P_CREAM, seg=6) + spin([(T+2.4, 1.9), (T+2.5, 1.95), (T+3.0, 1.1), (T+3.35, .1)], [P_CORAL, P_CREAM], 12, lambda k, i: i // 2 % 2).at((2.6, -2.2, 0)) 
    g += block(2.6, 2.4, 2.4, CREAM, .3, .15, T, 2, 1, (.6, 1.4)) + win(1, 1.6, P_CORAL, WARM, 1, 0).at((.6, .2, T + .3)) + block(3, 2.8, .4, P_TEAL, .3, .15, T + 2.4, 2, 1, (.6, 1.4))
    for x in np.linspace(-5.5, 5.5, 9): g += box((.28, .28, .34), WARM2, (x, -D/2 + .4, T + 1.55 - .35 * math.sin(pi * ((x + 5.5) / 5.5 % 1))), bevel=0)
    g += sum((cyl((x, -D/2 + .4, T), (x, -D/2 + .4, T + 1.75), .07, WOOD2, seg=5) for x in (-5.5, 0, 5.5)), Geo()) + sum((tube([(x, -D/2+.4, T+1.7), (x+2.75, -D/2+.4, T+1.32), (x+5.5, -D/2+.4, T+1.7)], .03, NIGHT, 4, 4) for x in (-5.5, 0)), Geo())
    a.node('body', warp(g, sway(24, -.5))); a.save(ao_dist=2, ground=True)

def tower_e():
    """Twisted stack of soft toy slabs."""
    a = Asset('ci_tower_e'); rng = random.Random(21); g = block(10.6, 10.6, 4.4, STONE, 1.6, .35, 0, 3, 1); cols = [CORAL, CREAM, TEAL, BUTTER, SKY, ROSE]; tr = [P_CREAM, P_CORAL, P_BUTTER, P_CREAM, P_CREAM, P_BUTTER]; z = 4.4
    g += face(door(2.4, 3.3, P_CORAL, P_TEAL), 0, 5.3)
    for k in range(4):
        for x in (-3, 3): g += face(win(1.7, 2, P_TEAL, WARM, .6, 1), k, 5.3, x, 1.2)
        if k in (1, 3): g += face(win(1.7, 2, P_TEAL, WARM, .6, 1), k, 5.3, 0, 1.2)
    for i in range(6):
        w = 9.7 - i * .38; h = 3.65; q = block(w - 1.6, w - 1.6, .5, NIGHT, 1.4, .05, 0, 2, 1) + block(w, w, h, cols[i], 1.7, .5, .3, 3, 1)
        for k in range(4):
            for x in (-w*.2, w*.2): q += face(win(1.75, 1.85, tr[i], pick(rng, .4), (0, 1, .5)[i % 3], 1 if i % 2 == 0 else 2, None, .2), k, w/2, x, 1.2)
        g += q.at((0, 0, z), (0, 0, 13 * (i + 1))); z += h + .28
    g += block(5.6, 5.6, .6, P_CREAM, 1.2, .2, z + .02, 3, 1).at(rot=(0, 0, 91)) + spin([(z+.5, 2.2), (z+.9, 2.25), (z+1.5, 1.7), (z+1.9, .8), (z+2.0, .1)], [P_CORAL, P_BUTTER], 12, lambda k, i: i // 2 % 2)
    a.node('body', g); a.save(ao_dist=2, ground=True)

# ------------------------------------------------------------------ shops
def shop_window(w, h, fr, back, arch=.35): return win(w, h, fr, back, arch, 0, None, .24, .34, 4, .08) + bar(w + .8, .28, .6, fr, 0, -.32)
def shop_a():
    """Bakery with a giant croissant on the roof."""
    a = Asset('ci_shop_a'); W, D, H = 10, 7.6, 6.1; CR1 = Mat('#e39a3c', .38); CR2 = Mat('#b9692a', .45); BR = Mat('#d98a3a', .45)
    g = walls([(.6, H)], W/2 - .2, D/2 - .1, .7, BUTTER, 3) + block(W, D + .1, .62, ROSE, .8, .15, 0, 2, 1) + block(W + .5, D + .5, .6, P_CREAM, .95, .25, H, 3, 2) + block(W - 1.2, D - 1.2, .4, STONE, .8, .1, H + .5, 2, 1); F = -(D/2 - .1)
    g += door(1.9, 3.1, P_CREAM, P_ROSE).at((0, F, 0))
    for s in (-1, 1):
        g += shop_window(2.3, 2.1, P_ROSE, WARM).at((s * 3.05, F, 1.25))
        for i in range(3): g += ball((.34, .2, .22), [CR1, BR, CR1][i], (s * 3.05 + (i - 1) * .72, F - .32, 1.3), seg=6)
    g += awning(9.4, 1.5, .85, 10, P_CORAL, P_CREAM, 4.45).at((0, F, 0)) + block(6.6, .5, 1.25, P_TEAL, .22, .1, 0, 2, 1).at((0, F - .12, 4.68)) + sign('BAKERY', 1.15, P_CREAM, 5.29, F - .42)
    for k in (1, 3): g += face(win(1.7, 2.1, P_CREAM, WARM if k == 1 else PANE, .6, 1, P_ROSE) , k, W/2 - .2, -1.7, 1.7) + face(win(1.7, 2.1, P_CREAM, PANE, .6, 1, P_ROSE), k, W/2 - .2, 1.7, 1.7)
    # croissant: a tapering crescent with rolled ridges and toasted spiral stripes
    arc_ = [(2.75 * math.sin(t), -.35 * abs(math.sin(t)) ** 2, 1.75 * math.cos(t) - .55) for t in np.linspace(-1.72, 1.72, 13)]; rad = [.2 + .95 * math.cos(q * 1.5) for q in np.linspace(-1, 1, 13)]; core = path(arc_, rad)
    ph = lambda p: np.arctan2(p[..., 0] / 2.75, (p[..., 2] + .75) / 1.75) * 3.55 - np.sign(p[..., 0]) * p[..., 1] * .22
    S = Sdf(lambda p: (core(p) - .24 * np.abs(np.cos(ph(p))) ** .8 + .12) * .7, core.lo - .15, core.hi + .15); stripe = Sdf(lambda p: np.abs(np.cos(ph(p))) - .42, (-9,)*3, (9,)*3)
    g += sculpt(S, CR1, 860, [(stripe, CR2)], res=80).at((0, -1.1, H + 1.75), (-6, 0, 0))
    g += cyl((-1.5, -.9, H + .5), (-1.5, -.9, H + 1.6), .13, STEEL, seg=6) + cyl((1.5, -.9, H + .5), (1.5, -.9, H + 1.6), .13, STEEL, seg=6)
    g += spin([(H + .92, .75), (H + 2.5, .65), (H + 2.5, .85), (H + 2.95, .85), (H + 2.95, .5), (H + 2.6, .5)], [ROSE, P_CREAM], 12, lambda k, i: k > 0).at((3.3, 2.1, 0)) + sum((blob(r, WHITE, p, 8) for r, p in ((.42, (3.3, 2.1, H + 3.2)),)), Geo())
    a.node('body', g); a.save(ao_dist=1.2, ground=True)

def shop_b():
    """Toy shop with alphabet-block sign, wind-up key and spinning top."""
    a = Asset('ci_shop_b'); W, D, H = 10, 7.6, 5.6; F = -D/2
    pn = lambda w: [(-w/2+.75, .7), (w/2-.75, .7), (w/2-.75, H-.6), (-w/2+.75, H-.6)]
    g = block(W, D, H, SKY, .7, .35, 0, 3, 2) + sum((face(frame(pn(w), P_CORAL, .34, .2, .08, -.03) + pane(pn(w), satin('#8fd2f7'), -.03), k, d) for k, w, d in ((0, W, D/2), (1, D, W/2), (3, D, W/2))), Geo())
    g += door(2, 3.2, P_BUTTER, P_CORAL).at((0, F, 0)) + awning(3.4, 1.3, .7, 6, P_BUTTER, P_CORAL, 4.7).at((0, F - .1, 0))
    for s in (-1, 1):
        o = [(1.25 * math.cos(2*pi*i/12), 1.25 * math.sin(2*pi*i/12)) for i in range(12)]; g += (frame(o, P_CREAM, .28, .36, .1) + pane(o, WARM)).at((s * 3, F, 2.75))
        if s < 0: g += box((.62, .3, .62), P_CORAL, (-3.5, F - .15, 1.95), bevel=.06, seg=1) + box((.62, .3, .62), P_TEAL, (-2.8, F - .15, 1.95), bevel=.06, seg=1) + box((.62, .3, .62), P_BUTTER, (-3.15, F - .15, 2.57), (0, 8, 0), .06, 1)
        else: g += ball((.5, .3, .56), WOOD, (3, F - .1, 2.2), seg=10) + ball((.4, .3, .37), WOOD, (3, F - .15, 2.98), seg=10) + ball((.2, .14, .16), CREAM, (3, F - .4, 2.9), seg=8) + sum((blob(.16, WOOD, (3 + q * .34, F - .15, 3.28), 6) + blob(.05, BLACK, (3 + q * .15, F - .46, 3.08), 5) for q in (-1, 1)), Geo()) + blob(.06, BLACK, (3, F - .55, 2.97), 5)
    for i, (ch, m, tm, r) in enumerate((('T', P_CORAL, P_CREAM, -5), ('O', P_BUTTER, P_TEAL, 4), ('Y', P_TEAL, P_CREAM, -3), ('S', P_CREAM, P_CORAL, 6))):
        c = 2.05; sq = [(-.78, .25), (.78, .25), (.78, c-.25), (-.78, c-.25)]; b = block(c, c, c, m, .28, .16, 0, 2, 1) + (frame(sq, tm, .12, .09, .03, -.02) + pane(sq, m, -.03)).at((0, -c/2, 0)) + sign(ch, 1.75, tm, c/2, -c/2 - .06, d=.14)
        g += b.at((-3.45 + i * 2.3, F + 1.35, H - .02), (0, r * .35, r))
    key = lathe([(0, .3), (.12, .34), (.8, .34), (.92, .3)], GOLD, 10) + torus(.62, .19, GOLD, (0, 0, 0), (90, 0, 0), 14, 6).at((.68, 0, 1.35)) + torus(.62, .19, GOLD, (0, 0, 0), (90, 0, 0), 14, 6).at((-.68, 0, 1.35))
    g += key.at((W/2 - .02, .6, 3.2), (0, 90, 0)).at((0, 0, 0))
    g += spin([(0, .08), (.35, .2), (1.0, 1.25), (1.35, 1.38), (1.6, 1.2), (1.95, .35), (2.1, .16), (2.9, .16), (3.0, .3), (3.15, .3), (3.25, .1)], [P_ROSE, P_CREAM, P_BUTTER, P_TEAL], 16, lambda k, i: (0, 0, 1, 2, 3, 3, 1, 0, 0, 0)[k]).at((-2.6, 1.7, H - .05), (7, -9, 0))
    g += ball(1.05, P_CORAL, (2.6, 1.7, H + 1.0), seg=14) + torus(1.03, .12, P_CREAM, (2.6, 1.7, H + 1.0), (60, 20, 0), 18, 5)
    a.node('body', g); a.save(ao_dist=1.2, ground=True)

def pot(r, m, flower, seed=0):
    return spin([(0, r*.62), (r*1.05, r*.85), (r*1.05, r), (r*1.3, r), (r*1.3, r*.8)], [m], 8) + blob(r*.95, LEAF2, (0, 0, r*1.7), 7) + sum((blob(r*.4, flower, (r*.72*math.cos(t+seed), r*.72*math.sin(t+seed), r*2.15), 5) for t in (0, 2.1, 4.2)), Geo())
def shop_c():
    """Flower shop with a barrel glasshouse roof and giant blooms."""
    a = Asset('ci_shop_c'); W, D, H = 10, 7.4, 5.35; F = -(D/2 - .1); LILAC = satin('#c79bee')
    g = walls([(.5, H)], W/2 - .2, D/2 - .1, .6, ROSE2, 3) + block(W, D + .1, .52, P_CREAM, .7, .12, 0, 2, 1) + block(W + .3, D + .4, .5, P_TEAL, .8, .2, H, 2, 1)
    g += door(1.9, 3, P_CREAM, P_TEAL).at((-2.9, F, 0)) + shop_window(4.4, 2.3, P_CREAM, WARM, .25).at((1.7, F, 1.15)) + bar(.14, 2.3, .16, P_CREAM, 1.7, 2.3, F - .03)
    for i in range(5): g += (spin([(0, .14), (.42, .24)], [P_CORAL], 7) + blob(.33, [P_BUTTER, PINK, P_CREAM, LILAC, P_CORAL][i], (0, 0, .68), 7)).at((-.1 + i * .9, F - .36, .97))
    g += awning(9.4, 1.35, .7, 10, P_TEAL, P_CREAM, 4.35).at((0, F, 0)) + sign('FLOWERS', 1.0, P_CREAM, 4.92, F - .06, 0, .2)
    # glasshouse: mint panes with cream ribs
    N = 8; R = D/2 - .5; top = 2.6; pt = lambda i, x: (x, -R * math.cos(pi*i/N), H + .5 + top * math.sin(pi*i/N)); xs = [-3.0, 0, 3.0]; v = [pt(i, x) for i in range(N + 1) for x in (-4.3, 4.3)]; PG = Mat('#9fe0d2', .12)
    g += from_poly(v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(N)] + [tuple(2*i for i in range(N + 1)), tuple(2*i+1 for i in range(N + 1))], PG, sharp=30)
    for x in (-4.3, -2.15, 0, 2.15, 4.3): g += tube([pt(i, x) for i in range(N + 1)], .15, P_CREAM, 4, 1)
    for i in (2, 4, 6): g += cyl(pt(i, -4.3), pt(i, 4.3), .11, P_CREAM, seg=5, bevel=0)
    def bloom(x, y, h, R_, p, m, tilt=(62, 0, 0), n=9):
        z = H + .4; return tube([(x, y, z), (x + .15, y + .1, z + h * .5), (x, y, z + h)], .13, LEAF2, 5, 2) + daisy(R_, p, m, n, .2).at((x, y - .1, z + h), tilt)
    g += bloom(3.2, F + .35, 2.7, 1.55, P_BUTTER, WOOD2, (72, 0, -8), 10) + bloom(.9, F + .3, 1.35, .9, PINK, P_BUTTER, (70, 0, 6), 8) + bloom(-3.6, F + .35, 1.75, 1.15, P_CREAM, P_BUTTER, (70, 0, 12), 9)
    for x, s in ((2.1, .5), (-1.2, -.4), (-2.4, .5), (4.3, .5)): g += blob(1, LEAF, seg=7).at((x, F + .1, H + .85), (0, -30 if s > 0 else 30, 0), (.62, .1, .24))
    for x, m, c in ((-4.45, P_BUTTER, PINK), (4.6, P_CORAL, P_BUTTER)): g += pot(.42, m, c, x).at((x, F - .85, 0))
    for k in (1, 3): g += sum((face(win(1.6, 2.1, P_CREAM, PANE if x < 0 else WARM, 1, 1, P_TEAL), k, W/2 - .2, x, 1.5) for x in (-1.7, 1.7)), Geo())
    a.node('body', g); a.save(ao_dist=1.2, ground=True)

def shop_d():
    """Ice-cream parlour with a giant cone."""
    a = Asset('ci_shop_d'); W, D, H = 9.6, 7.4, 4.9; F = -D/2; MINT = paint('#8fdcc0'); STRAW = paint('#ff8fa8'); VAN = paint('#fff0c4'); CONE = Mat('#e8a44e', .5); CONE2 = Mat('#c47a2c', .55); CHOC = paint('#7a4128')
    g = walls([(.5, H)], W/2 - .15, D/2 - .1, 2.2, satin('#ffc2cc'), 5) + block(W + .2, D + .2, .52, P_TEAL, 2.3, .12, 0, 5, 1)
    # dripping cream roof
    n = 60; v = []; f = []; R0 = [(H - .1, 1), (H + .25, 1), (H + .75, .96), (H + 1.0, .86)]
    def sec(hx, hy, r, t): 
        L = [2*hx-2*r, pi/2*r, 2*hy-2*r, pi/2*r] * 2; L = [2*hx-2*r, pi/2*r, 2*hy-2*r, pi/2*r, 2*hx-2*r, pi/2*r, 2*hy-2*r, pi/2*r]; s = (t % 1) * sum(L); C = [(hx-r, -hy+r, -90), (hx-r, hy-r, 0), (-hx+r, hy-r, 90), (-hx+r, -hy+r, 180)]; st = [(-hx+r, -hy, 1, 0), (hx, -hy+r, 0, 1), (hx-r, hy, -1, 0), (-hx, hy-r, 0, -1)]
        for k in range(8):
            if s <= L[k] or k == 7:
                if k % 2 == 0: x, y, dx, dy = st[k // 2]; return x + dx*s, y + dy*s
                cx, cy, a0 = C[k // 2]; an = math.radians(a0) + s / r; return cx + r*math.cos(an), cy + r*math.sin(an)
            s -= L[k]
    for (z, q) in R0:
        for i in range(n): x, y = sec((W/2 + .2) * q, (D/2 + .25) * q, 2.4 * q, i / n); v.append((x, y, z - ((.25, .8, .4, .95, .3, .65)[i // 4 % 6] * math.sin(pi * (i % 4) / 4) ** .6 if z < H else 0)))
    for k in range(3): f += [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for i in range(n)]
    v2 = [sec(W/2 - .2, D/2 - .15, 2.15, i / n) for i in range(n)]; b0 = len(v); v += [(x, y, H - .05) for x, y in v2]; f += [(i, (i+1) % n, b0+(i+1) % n, b0+i) for i in range(n)] + [tuple(3*n+i for i in range(n))]
    g += from_poly(v, f, P_CREAM, sharp=60)
    rng = random.Random(5)
    for i in range(13): x, y = sec(W/2 + .12, D/2 + .17, 2.4, i * .043 - .14); g += box((.34, .13, .13), [P_CORAL, P_TEAL, P_BUTTER, P_SKY][i % 4], (x, y, H + .5 + rng.uniform(-.1, .1)), (0, rng.uniform(-60, 60), math.degrees(math.atan2(y, x)) + 90), 0)
    g += door(1.8, 2.9, P_CREAM, P_TEAL).at((2.35, F + .1, 0)) + shop_window(3.4, 1.7, P_TEAL, WARM, .0).at((-1.2, F + .1, 1.55)) + awning(4.6, 1.3, .6, 6, STRAW, P_CREAM, 4.15).at((-1.2, F + .1, 0)) + box((4.2, .8, .16), P_CREAM, (-1.2, F - .3, 1.28), bevel=.05, seg=1)
    for i, c in enumerate((STRAW, MINT, VAN, CHOC)): g += blob(.33, c, (-2.4 + i * .8, F - .2, 1.72), 8) + spin([(1.35, .26), (1.62, .36)], [CONE], 8).at((-2.4 + i * .8, F - .2, 0))
    for k in (1, 3): g += face(win(2, 1.9, P_TEAL, WARM, 1, 1), k, W/2 - .15, 0, 1.5)
    # sign board on two posts in front of the cone
    g += block(6.4, .45, 1.2, P_CORAL, .2, .1, 0, 2, 1).at((-1.35, F + .75, H + .95)) + sign('ICE CREAM', .95, P_CREAM, H + 1.53, F + .5, -1.35, .14)
    # giant cone, stuck into the roof
    cz = H + .7; C = (2.3, -.2); g += torus(.8, .26, STRAW, (C[0], C[1], cz + .3), seg=12, seg2=5); r = lambda t: .55 + .95 * t; hh = 2.3
    cone = spin([(0, r(0)), (hh, r(1)), (hh + .1, r(1) + .12), (hh + .42, r(1) + .12), (hh + .42, r(1) - .2)], [CONE], 16)
    for s in (-1, 1):
        for i in range(8): cone += tube([((r(t) + .02) * math.cos(2*pi*i/8 + s*t*1.2), (r(t) + .02) * math.sin(2*pi*i/8 + s*t*1.2), hh * t) for t in (.05, .5, 1)], .06, CONE2, 3, 2, caps=False)
    sc = lambda R, z, m, sd: sculpt(join(ell((R, R, R*.92), (0, 0, z)), *[ell((R*.3, R*.3, R*.26), (R*.86*math.cos(t+sd), R*.86*math.sin(t+sd), z - R*.42 - .1*(i % 2))) for i, t in enumerate(np.linspace(0, 2*pi, 9)[:-1])], k=.18), m, 290, res=40)
    cone += sc(1.45, hh + .95, STRAW, 0).at((-.1, 0, 0)) + sc(1.12, hh + 2.2, MINT, .5).at((.15, 0, 0)) 
    cone += blob(.36, P_CORAL, (.2, 0, hh + 3.4), 10) + tube([(.2, 0, hh + 3.65), (.3, 0, hh + 3.95), (.55, 0, hh + 4.1)], .045, LEAF2, 4, 2)
    for i in range(12): t = i * 2.4; ph = .35 + (i % 4) * .22; zc, RR = ((hh + .95, 1.47) if i % 2 else (hh + 2.2, 1.14)); p = Vector((math.cos(t) * math.cos(ph), math.sin(t) * math.cos(ph), math.sin(ph))) * RR; cone += box((.3, .1, .1), [P_BUTTER, P_CORAL, P_TEAL, P_SKY][i % 4], (p.x + (-.1 if i % 2 else .15), p.y, p.z + zc), (0, 20 * i, math.degrees(t) + 90 + i * 25), 0)
    g += cone.at((C[0], C[1], cz), (0, 6, 0), .72)
    a.node('body', g); a.save(ao_dist=1.2, ground=True)

# ------------------------------------------------------------------ landmarks and structures
def strut(p, q, w, mat):
    """Square bar from p to q, open at the ends."""
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized() * w / 2; n = d.cross(u).normalized() * w / 2; c = [u + n, n - u, -u - n, u - n]
    return flat([(p + c[i], p + c[(i+1) % 4], q + c[(i+1) % 4], q + c[i]) for i in range(4)], mat, [c[i] + c[(i+1) % 4] for i in range(4)])
def berry(R, n=13, seg=8):
    """Zoomberry emblem: a plump cluster with a leafy crown, facing -Y."""
    M = [paint('#e0308f'), paint('#b62bc4'), paint('#f0559f')]; g = blob(R*.72, M[1], seg=10)
    for i in range(n):
        t = i * 2.39996; r = math.sqrt((i + .5) / n); x, z = r * math.cos(t), r * math.sin(t); g += blob(R*.34, M[i % 3], (x*R*.72, -R*.62*math.sqrt(max(0, 1 - r*r*.8)), z*R*.78 - R*.06), seg)
    for i in range(5): g += blob(1, LEAF if i % 2 else LEAF3, seg=6).at((0, 0, R*.42), (0, 0, 0), (R*.17, R*.13, R*.42)).at((0, -R*.12, R*.62), (0, -76 + 38*i, 0))
    return g
def clock_face(R, rim, dial, tick, hands=None):
    g = lathe([(0, R*1.12), (.3, R*1.12), (.42, R*1.05), (.42, R*.96), (.26, R*.93), (.26, 0)], [rim, dial], 28, bands=[0, 0, 0, 0, 1], sharp=35)
    for i in range(12): b = R * (.2 if i % 3 == 0 else .12); g += box((R*.075 if i % 3 else R*.11, b, .1), tick, (0, R*.86 - b/2, .3), bevel=0).at(rot=(0, 0, 30*i))
    if hands: g += box((.28, R*.55, .1), hands, (0, R*.22, .4), bevel=0).at(rot=(0, 0, 58)) + box((.2, R*.8, .1), hands, (0, R*.34, .46), bevel=0).at(rot=(0, 0, -62))
    return g.at(rot=(90, 0, 0))
def clocktower():
    """Landmark clock tower; the front hands are separate nodes."""
    a = Asset('ci_clocktower'); g = block(12, 12, 1.3, STONE, 1, .25, 0, 2, 1) + walls([(1.3, 8)], 5.2, 5.2, .8, CREAM, 3) + block(11.4, 11.4, .9, P_CORAL, 1.1, .3, 8, 3, 1)
    g += door(3, 4.8, P_CORAL, P_TEAL).at((0, -5.2, 1.0)) + sum((box((4.6 + i, 1 + .7*i, .34), STONE, (0, -6.1, 1.16 - .34*i), bevel=.06, seg=1) for i in range(3)), Geo())
    for k in range(4):
        for x in ((-3.4, 3.4) if k == 0 else (-2.8, 0, 2.8)): g += face(win(1.4, 3.4, P_CORAL, WARM, 1, 1, P_TEAL), k, 5.2, x, 3)
    g += walls([(8.9, 15.2), (15.8, 22)], 4.1, 4.1, .6, TEAL, 2) + block(8.9, 8.9, .6, P_BUTTER, .7, .15, 15.2, 2, 1)
    for k in range(4):
        for z in (9.9, 16.7): g += face(win(1.5, 4, P_CREAM, WARM if (k + int(z)) % 3 else PANE, 1, 1, P_BUTTER), k, 4.1, 0, z)
        for i in range(8): g += face(tile(1.1 if i % 2 else .75, .62, .16, P_CREAM, 0, 0, 0, .06), k, 4.1, -3.45, 9.5 + i * .78 + (0 if i < 4 else 0)) + face(tile(1.1 if i % 2 else .75, .62, .16, P_CREAM, 0, 0, 0, .06), k, 4.1, 3.45, 16.3 + i * .72)
    g += block(10.2, 10.2, 1.1, P_CORAL, 1, .35, 21.9, 3, 1) + block(9.4, 9.4, 7.2, BUTTER, 1, .4, 22.9, 3, 2) + block(10.6, 10.6, .9, P_CREAM, 1.1, .3, 30, 3, 1)
    for k in range(4): g += face(clock_face(2.9, P_CORAL, P_CREAM, NIGHT, None if k == 0 else P_CORAL), k, 4.68, 0, 26.5)
    g += rr([(30.8, 4.9, 4.9, .7), (31.1, 5.0, 5.0, .8), (31.5, 4.6, 4.6, .7), (32.8, 3.0, 3.0, .5), (34.4, 1.7, 1.7, .35), (36, .75, .75, .2), (36.8, .3, .3, .1)], P_TEAL, cs=2)
    for k in range(4): g += face(win(1.0, 1.1, P_CREAM, WARM, 1, 0, None, .22, 1.3) + from_poly([(-.85, .05, 1.0), (0, .05, 1.75), (.85, .05, 1.0), (-.85, -1.5, 1.0), (0, -1.5, 1.75), (.85, -1.5, 1.0), (0, 1.0, 1.75)], [(0, 3, 4, 1), (1, 4, 5, 2)], P_CORAL, solidify=.14), k, 3.6, 0, 31.6)
    for sx in (-1, 1):
        for sy in (-1, 1): g += spin([(30.85, .5), (32.2, .42), (32.3, .62), (33.6, .05)], [P_BUTTER, P_CORAL], 8, lambda k, i: k > 0).at((sx * 4.5, sy * 4.5, 0))
    g += blob(.55, GOLD, (0, 0, 36.9), 10) + cyl((0, 0, 37), (0, 0, 38), .09, GOLD, r2=.03, seg=6)
    a.node('body', g); hand = lambda L, w: extrude([(-w*.5, -L*.2), (w*.5, -L*.2), (w*.36, L*.62), (w*.95, L*.62), (0, L), (-w*.95, L*.62), (-w*.36, L*.62)], .1, P_CORAL if L < 2 else NIGHT, .02, 1)
    a.node('hand_h', hand(1.75, .42), (0, -5.03, 26.5), 'body', (90, 0, 0)); a.node('hand_m', hand(2.45, .3) + lathe([(-.02, .3), (.12, .3), (.2, .15), (.21, 0)], GOLD, 12), (0, -5.17, 26.5), 'body', (90, 0, 0)); a.save(ao_dist=2, ground=True)

def bridge_tower():
    """Suspension-bridge tower. The road passes under it through a 22 x 10 m opening."""
    a = Asset('ci_bridge_tower'); g = Geo(); X = 13.6
    leg = block(5.0, 6.0, 1.5, STONE, .6, .22, 0, 2, 1) + walls([(1.5, 10.4)], 1.95, 2.3, .4, CORAL) + walls([(12.9, 21.4)], 1.7, 2.0, .4, CORAL) + block(4.3, 5.2, .5, P_BUTTER, .5, .15, 1.5, 2, 1)
    for k in (0, 2): leg += face(tile(1.5, 6.6, .22, P_CREAM, 0, 0, 0, .1), k, 2.3, 0, 6.3) + face(tile(1.2, 6.2, .22, P_CREAM, 0, 0, 0, .1), k, 2.0, 0, 17.1) + face(tile(.6, 5.6, .18, P_TEAL, 0, 0, 0, .06), k, 2.5, 0, 6.3) + face(tile(.5, 5.2, .18, P_TEAL, 0, 0, 0, .06), k, 2.2, 0, 17.1)
    leg += block(4.6, 5.0, .7, P_CREAM, .5, .2, 23.3, 2, 1) + block(3.2, 3.6, 1.0, P_CORAL, .5, .25, 24, 2, 1) + blob(.75, GOLD, (0, 0, 25.27), 10) + cyl((0, -2.2, 23.95), (0, 2.2, 23.95), .5, STEEL, seg=10)
    for s in (-1, 1): g += leg.at((s * X, 0, 0)) + (spin([(0, .28), (.2, .28), (.25, .12), (1.4, .12), (1.45, .3)], [P_TEAL], 8) + blob(.45, WARM2, (0, 0, 1.85), 8) + spin([(2.2, .36), (2.5, .05)], [P_TEAL], 8)).at((s * 12.7, -2.95, .95 + .55))
    g += block(32.0, 5.2, 2.5, CORAL, .5, .3, 10.4, 2, 1) + block(32.6, 5.7, .45, P_CREAM, .5, .15, 10.35, 2, 1) + block(32.6, 5.7, .45, P_CREAM, .5, .15, 12.7, 2, 1)
    for k in (0, 2):
        for i in range(9): g += face(extrude(star(4, .62, .3), .16, P_BUTTER, .03, 1).at(rot=(90, 0, 0)), k, 2.62, -12 + 3 * i, 11.8) if i != 4 else Geo()
    g += block(31.4, 4.4, 2.1, CORAL, .5, .3, 21.3, 2, 1) + block(26, 4.0, .4, P_BUTTER, .4, .12, 23.35, 2, 1)
    # upper braces: toy arches and a cross
    for y in (-1.2, 1.2):
        g += tube([(11.9 * math.cos(pi*i/16), y, 13.2 + 8.0 * math.sin(pi*i/16) ** .8) for i in range(17)], .55, P_CREAM, 6, 1) + sum((strut((x, y, 21.4), (x, y, 13.2 + 8.0 * math.sqrt(max(0, 1 - (x/11.9) ** 2)) ** .8), .4, P_BUTTER) for x in (-10, -8, 8, 10)), Geo())
    for k in (0, 2): g += face(lathe([(0, 1.95), (.5, 1.95), (.7, 1.75), (.7, 1.5), (.5, 1.45), (.5, 0)], [P_BUTTER, P_CREAM], 20, bands=[0, 0, 0, 0, 1], sharp=35).at(rot=(90, 0, 0)) + berry(1.05).at((0, -.55, -.1)), k, 2.55, 0, 11.65 + .55)
    a.node('body', g); a.node('cable_L', None, (X, 0, 24.4), 'body'); a.node('cable_R', None, (-X, 0, 24.4), 'body'); a.save(ao_dist=2, ground=True)

def tunnel():
    """Tunnel portal with toy-block stonework around a 22 x 9 m opening."""
    a = Asset('ci_tunnel'); HW, HH, D = 11.35, 9.3, 5.0; g = Geo()
    P = [(HW, z) for z in np.linspace(0, HH - .9, 7)] + [(HW - .9 + .9 * math.cos(t), HH - .9 + .9 * math.sin(t)) for t in (pi/4,)]; tx = np.linspace(HW - .9, -(HW - .9), 14); P += [(x, HH + .55 * (1 - (x / (HW - .9)) ** 2)) for x in tx]; P += [(-x, z) for x, z in reversed(P[:8])]
    P = np.array(P); T = np.gradient(P, axis=0); N = np.stack([T[:, 1], -T[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N[0] = (1, 0); N[-1] = (-1, 0); O = P + N * np.where((np.arange(len(P)) % 1) == 0, 1.5, 1.5)[:, None]; cols = [CORAL, P_CREAM, BUTTER, P_CREAM, TEAL, P_CREAM]
    for i in range(len(P) - 1):
        if abs(P[i, 0] + P[i+1, 0]) < .2: k = 1.35
        else: k = 1.
        q = [P[i], P[i+1], P[i+1] + (O[i+1] - P[i+1]) * k, P[i] + (O[i] - P[i]) * k]; pr = .32 if k == 1 else .6; v = [(x, y, z) for y in (-D/2 - pr, D/2) for x, z in q]
        g += from_poly(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], cols[(i if i < 14 else 27 - i) % 6] if k == 1 else P_BUTTER, bevel=.1, seg=1)
    # rose facade behind the ring
    I = P + N * 1.52; I[0, 1] = I[-1, 1] = 0; top = lambda x: 13.0 + 1.1 * math.cos(min(1, abs(x) / 11) * pi) ; F = Geo()
    out = [(16.2, z) for z in np.linspace(0, 10.6, 7)] + [(16.2, 11.4)] + [(x, top(x)) for x in np.linspace(16.2, -16.2, 14)] + [(-16.2, 11.4)] + [(-16.2, z) for z in np.linspace(10.6, 0, 7)]; out = np.array(out); out[8] = (16.0, top(16)); out[21] = (-16.0, top(16)); n = len(I); out = out[np.round(np.linspace(0, len(out) - 1, n)).astype(int)]
    y = -D/2; A = np.stack([I[:, 0], np.full(n, y), I[:, 1]], 1); B = np.stack([out[:, 0], np.full(n, y), out[:, 1]], 1); mid = A * .5 + B * .5
    F += flat(np.stack([A[:-1], A[1:], mid[1:], mid[:-1]], 1), ROSE, (0, -1, 0)) + flat(np.stack([mid[:-1], mid[1:], B[1:], B[:-1]], 1), ROSE, (0, -1, 0)); Bk = B * (1, -1, 1); Ak = A * (1, -1, 1); F += flat(np.stack([Ak[:-1], Ak[1:], Bk[1:], Bk[:-1]], 1), ROSE, (0, 1, 0)); F += flat(np.stack([B[:-1], B[1:], Bk[1:], Bk[:-1]], 1), ROSE, (B[1:] + B[:-1]) / 2 * (1, 0, 1) - (0, 0, 4))
    g += F; rng = random.Random(9)
    cap_ = [(x, 0, top(x) + .3) for x in np.linspace(-16.3, 16.3, 17)]; g += sum((from_poly([(x0, yy, z0 + dz) for yy in (-D/2 - .4, D/2 + .1) for x0, z0, dz in ((p[0] + .03, p[2], -.45), (q[0] - .03, q[2], -.45), (q[0] - .03, q[2], .4), (p[0] + .03, p[2], .4))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P_CREAM, bevel=.14, seg=1) for p, q in zip(cap_[:-1], cap_[1:])), Geo())
    for x, z in ((-14.6, 3.2), (-14.2, 5.6), (-14.9, 8.4), (14.5, 2.6), (14.9, 5.2), (14.2, 7.8), (-10.6, 11.55), (10.4, 11.6)): g += tile(1.5, .62, .2, ROSE2, x, z, -D/2, .08) + tile(.9, .62, .2, ROSE2, x + rng.choice((-.7, .6)), z + .82, -D/2, .08)
    # turrets
    for s in (-1, 1):
        g += (spin([(0, 2.3), (.9, 2.3), (1.15, 2.05)], [STONE], 16) + spin([(1.17, 1.9), (2.1, 1.9), (11.2, 1.8), (12.0, 1.8)], [TEAL], 16) + spin([(12.0, 1.9), (12.3, 2.3), (13.2, 2.3), (13.2, 1.9)], [P_CREAM], 16) + spin([(13.1, 2.2), (13.4, 2.45), (14.4, 1.5), (15.8, .55), (16.5, .1)], [P_CORAL, P_BUTTER], 16, lambda k, i: i // 2 % 2) + blob(.4, GOLD, (0, 0, 16.6), 8)
              + sum((win(1.1, 2.0, P_CREAM, WARM, 1, 1, P_BUTTER).at((0, -1.83, z)).at(rot=(0, 0, r)) for z, r in ((3.4, 0), (8.2, 0), (5.8, s * 55), (10 - .4, s * 60))), Geo())).at((s * 17.1, -.6, 0))
        g += bush(1.0, LEAF, (s * 12.4, -.6, top(12.4) + .5), 3, 4) + bush(1.3, LEAF2, (s * 9.3, -.2, top(9.3) + .5), 5, 4)
    g += block(15.5, 1.1, 2.5, P_TEAL, .5, .22, 0, 3, 1).at((0, -D/2 + .1, 13.5 - .1)) + sign('TUMBLETOWN', 1.95, P_CREAM, 14.62, -D/2 - .5, 0, .2)
    g += sum((daisy(.55, [P_BUTTER, PINK, P_CREAM][i % 3], P_CORAL, 6, .12).at((x, -D/2 - .3, top(abs(x)) + 1.2), (75, 0, 0)) for i, x in enumerate((-12.4, -10, 10, 12.2))), Geo())
    a.node('body', g); a.save(ao_dist=2, ground=True)

def crane():
    """Toy construction crane; the whole top turns."""
    a = Asset('ci_crane'); Y = P_BUTTER; g = block(6.4, 6.4, 1.0, STONE, .6, .2, 0, 2, 1) + block(4, 4, .8, P_CORAL, .4, .15, 1, 2, 1); w = 1.1; n = 9; z0, z1 = 1.8, 27.6; h = (z1 - z0) / n
    for sx in (-1, 1):
        for sy in (-1, 1): g += strut((sx*w, sy*w, z0 - .1), (sx*w, sy*w, z1), .34, Y)
    for i in range(n):
        z = z0 + h * i
        for k in range(4): s = 1 if (i + k) % 2 else -1; g += (strut((-w, -w, z + h), (w, -w, z + h), .22, Y) + strut((-s*w, -w, z), (s*w, -w, z + h), .2, P_CORAL if i % 3 == 1 else Y)).at(rot=(0, 0, 90*k))
    g += spin([(27.4, 1.6), (27.6, 1.9), (28.2, 1.9), (28.4, 1.6)], [P_CORAL], 16); a.node('body', g)
    j = block(2.7, 2.7, .6, STEEL, .3, .1, 0, 2, 1); L = 20; B = 8; m = 10; q = L / m; zt = 1.9; zb = .75
    j += sum((strut((s*.8, B, zb), (s*.8, -L, zb), .26, Y) for s in (-1, 1)), Geo()) + strut((0, 1, zt + .1), (0, -L + 1, zt - .3), .28, Y)
    for i in range(m):
        y = -i * q; e = zt + .1 - .4 * (i + .5) / m
        j += strut((-.8, y - q, zb), (.8, y - q, zb), .18, Y) + sum((strut((s*.8, y, zb), (0, y - q/2, e), .16, P_CORAL if i % 2 else Y) + strut((0, y - q/2, e), (s*.8, y - q, zb), .16, P_CORAL if i % 2 else Y) for s in (-1, 1)), Geo())
    j += strut((-.8, B, zb), (.8, B, zb), .26, Y) + strut((-.8, B*.5, zb), (.8, B*.5, zb), .18, Y) + box((2.4, 2.4, 1.8), STONE2, (0, B - 1.4, zb - .1), bevel=.18, seg=1) + sum((strut((s*.8, s2*.9 + .5, zb), (0, .5, 5.4), .26, Y) for s in (-1, 1) for s2 in (-1, 1)), Geo()) + blob(.32, glow('#ff5a48', .7), (0, .5, 5.38), 8)
    j += strut((0, .5, 5.3), (0, -L * .68, zt - .1), .1, NIGHT) + strut((0, .5, 5.3), (0, B - .8, zb + .7), .1, NIGHT)
    j += block(2.0, 2.4, 2.3, P_TEAL, .4, .18, -1.95, 2, 1, (1.95, -.9)) + (tile(1.5, 1.15, .1, WARM, 0, 0, 0, .04)).at((1.95, -2.1, -.75)) + tile(1.7, 1.15, .1, PANE2, 0, 0, 0, .04).at(rot=(0, 0, 90)).at((2.95, -.9, -.75))
    j += box((1.3, 1.1, .5), P_CORAL, (0, -14.5, .5), bevel=.08, seg=1) + sum((strut((s*.25, -14.5, .3), (s*.12, -14.5, -5.3), .07, NIGHT) for s in (-1, 1)), Geo()) + box((.8, .5, .7), P_CORAL, (0, -14.5, -5.5), bevel=.1, seg=1) + tube([(0, -14.5, -5.8), (0, -14.5, -6.2), (.3, -14.5, -6.5), (0, -14.5, -6.8), (-.3, -14.5, -6.55)], .1, STEEL, 6, 3)
    c = 2.4; sq = [(-.9, .3), (.9, .3), (.9, c-.3), (-.9, c-.3)]; j += (block(c, c, c, P_SKY, .3, .18, 0, 2, 1) + sum((face(frame(sq, P_CREAM, .13, .1, .03, -.02), k, c/2) for k in range(4)), Geo()) + sum((face(extrude(star(5, .72, .36), .14, P_BUTTER, .03, 1).at(rot=(90, 0, 0)), k, c/2 + .04, 0, c/2) for k in range(4)), Geo()) + sum((strut((sx*1.0, sy*1.0, c - .05), (0, 0, c + 1.5), .07, NIGHT) for sx in (-1, 1) for sy in (-1, 1)), Geo())).at((0, -14.5, -10.65), (0, 0, 14))
    a.node('spin_jib', j, (0, 0, 28.4), 'body'); a.save(ao_dist=1.5, ground=True)

def watertower():
    """Rooftop water tower on splayed legs."""
    a = Asset('ci_watertower'); g = Geo()
    for sx in (-1, 1):
        for sy in (-1, 1): g += strut((sx*1.74, sy*1.74, .08), (sx*1.25, sy*1.25, 3), .28, P_TEAL) + box((.7, .7, .2), STONE, (sx*1.75, sy*1.75, .1), bevel=.04, seg=1)
    for k in range(4): g += (strut((-1.62, -1.62, .8), (1.35, -1.35, 2.4), .14, P_TEAL) + strut((1.62, -1.62, .8), (-1.35, -1.35, 2.4), .14, P_TEAL)).at(rot=(0, 0, 90*k))
    g += spin([(2.95, 2.25), (3.05, 2.35), (3.3, 2.35), (3.35, 2.2)], [P_CREAM], 20) + spin([(3.37, 1.95), (4.0, 2.02), (4.4, 2.05), (4.42, 2.14), (4.62, 2.14), (4.64, 2.05), (5.6, 2.03), (5.62, 2.12), (5.82, 2.12), (5.84, 2.02), (6.35, 1.98)], [CORAL, P_CREAM, satin('#f98a72')], 20, lambda k, i: 1 if k in (2, 3, 4, 6, 7, 8) else (2 if i % 2 else 0))
    g += spin([(6.3, 2.2), (6.42, 2.42), (6.6, 2.3), (7.2, 1.15), (7.6, .4), (7.65, .1)], [P_TEAL], 20) + blob(.24, GOLD, (0, 0, 7.76), 8) + berry(.55).at((0, -2.0, 5.12)) + cyl((0, 0, 0), (0, 0, 3), .22, STEEL, seg=8)
    for s in (-1, 1): g += strut((2.25 , s*.3, .1), (2.25, s*.3, 6.4), .09, STEEL)
    for i in range(10): g += strut((2.25, -.3, .6 + .6*i), (2.25, .3, .6 + .6*i), .08, STEEL)
    a.node('body', g); a.save(ao_dist=.8, ground=True)

def billboard():
    """ZOOMBERRY billboard, readable from the road."""
    a = Asset('ci_billboard'); g = sum((cyl((s*3.4, .35, 0), (s*3.4, .35, 9.4), .26, P_TEAL, seg=10) + spin([(0, .6), (.35, .6), (.5, .3)], [STONE], 10).at((s*3.4, .35, 0)) for s in (-1, 1)), Geo())
    g += box((10, .45, 6), P_CREAM, (0, 0, 7), bevel=.16, seg=2) + tile(9.3, 5.3, .06, satin('#6a3fb5'), 0, 7, -.2, .02)
    for i in range(12):
        t0, t1 = 2*pi*i/12, 2*pi*(i + .5)/12; q = lambda t: min(4.6/max(1e-6, abs(math.sin(t))), 2.6/max(1e-6, abs(math.cos(t)))); g += flat([[(0, -.275, 7.4), (q(t0)*math.sin(t0), -.275, 7 + q(t0)*math.cos(t0)), (q(t1)*math.sin(t1), -.275, 7 + q(t1)*math.cos(t1))]], satin('#8a55d6'), (0, -1, 0))
    g += lathe([(0, 1.75), (.12, 1.75), (.16, 1.6), (.16, 0)], [P_BUTTER], 22).at((0, -.24, 8.05), (90, 0, 0)) + berry(1.35, n=15).at((0, -.45, 7.95), (0, 8, 0), (1, .55, 1))
    g += sign('ZOOMBERRY', 1.47, P_CORAL, 5.2, -.31, .09, .1, 4) + sign('ZOOMBERRY', 1.47, P_CREAM, 5.3, -.42, 0, .14, 4)
    for s in (-1, 0, 1): g += tube([(s*3.4, -.2, 10.0), (s*3.4, -.9, 10.5), (s*3.4, -1.25, 10.3)], .07, P_TEAL, 5, 3) + spin([(0, .32), (.35, .12)], [P_CORAL], 8).at((s*3.4, -1.25, 10.08)) + blob(.2, WARM2, (s*3.4, -1.25, 10.07), 6)
    g += strut((-3.4, .35, 1.3), (3.4, .35, 3.6), .2, P_TEAL) + strut((3.4, .35, 1.3), (-3.4, .35, 3.6), .2, P_TEAL)
    a.node('body', g); a.save(ao_dist=.8, ground=True)

def fountain():
    """Round fountain with three tiers and arching jets."""
    a = Asset('ci_fountain'); WA = Mat('#58c6ea', .08); JET = Mat('#c9f1ff', .1); g = spin([(0, 5), (.25, 5), (.4, 4.75), (.95, 4.7), (1.05, 4.98), (1.3, 5), (1.4, 4.85), (1.4, 4.35), (1.3, 4.2), (.85, 4.15)], [STONE, P_TEAL, P_CREAM, P_CORAL], 32, lambda k, i: 0 if k < 2 else (1 if i // 2 % 2 else 3) if k == 2 else 2)
    g += flat([[(0, 0, 1.0), (4.25*math.cos(t), 4.25*math.sin(t), 1.0), (4.25*math.cos(t + pi/14), 4.25*math.sin(t + pi/14), 1.0)] for t in np.linspace(0, 2*pi, 29)[:-1]], WA, (0, 0, 1))
    g += spin([(1.02, 1.0), (1.5, .75), (2.4, .5), (2.7, .7), (3.0, 2.1), (3.25, 2.3), (3.35, 2.15), (3.2, 1.9), (3.2, 0)], [P_CREAM, WA], 20, lambda k, i: k == 7) + spin([(3.22, .5), (3.9, .32), (4.1, .5), (4.3, 1.05), (4.45, 1.1), (4.42, .9), (4.42, 0)], [P_CORAL, WA], 16, lambda k, i: k == 5) + berry(.62, n=9, seg=6).at((0, 0, 5.0)) + berry(.62, n=9, seg=6).at((0, 0, 5.0), (0, 0, 180)) + spin([(4.42, .3), (4.7, .25)], [P_CORAL], 8)
    g += ring_of(8, lambda i: tube([(2.0, 0, 3.25), (2.6, 0, 3.75), (3.1, 0, 3.0), (3.35, 0, 1.0)], [.07, .1, .11, .15], JET, 5, 3) + blob(.34, JET, (3.35, 0, 1.0), 6, .35)) + ring_of(6, lambda i: tube([(.85, 0, 4.42), (1.2, 0, 4.7), (1.5, 0, 4.2), (1.6, 0, 3.2)], [.05, .08, .08, .11], JET, 4, 2), off=30)
    a.node('body', g); a.save(ao_dist=1, ground=True)

# ------------------------------------------------------------------ street furniture
def tree_a():
    """Round lollipop tree with a leafy swirl."""
    a = Asset('ci_tree_a'); R = 1.72; c = (0, 0, 3.27)
    g = spin([(0, .42), (.12, .3), (.6, .2), (1.9, .17)], [WOOD], 10) + tube([(0, 0, 1.3), (.35, 0, 1.75), (.6, 0, 2.1)], .09, WOOD, 5, 2)
    N = 22; pts = [np.array((math.cos(t) * math.sin(q), math.sin(t) * math.sin(q), math.cos(q))) for i in range(N) for t, q in [(i * 2.39996, math.acos(1 - 2 * (i + .5) / N))]]; bumps = [ell(.56, tuple(p * 1.16)) for p in pts]
    light = join(*[ell(.60, tuple(p * 1.19)) for p in pts[:12:2] + pts[13::4]], k=0)
    g += sculpt(join(ell(1.5), *bumps, k=.1), LEAF2, 760, [(light, LEAF)], res=56).at(c)
    a.node('body', g); a.save(ao_dist=1, ground=True)
def tree_b():
    """Stacked poplar."""
    a = Asset('ci_tree_b'); g = spin([(0, .4), (.15, .26), (1.3, .18)], [WOOD], 9)
    for i, (z, r, h) in enumerate(((.95, 1.3, 2.2), (2.35, 1.22, 2.1), (3.75, 1.02, 1.85), (5.0, .74, 2.0))): g += spin([(z + h * (.5 - .5 * math.cos(pi*q/9)) , r * math.sin(pi*q/9) ** .8 * (1.05 - .25 * q/9)) if 0 < q < 9 else (z + h*q/9, 0) for q in range(10)], [LEAF2, LEAF, LEAF3], 14, lambda k, q, i=i: (0, 1, 1, 2)[i], 80).at((.09 * (-1) ** i, 0, 0), (0, 0, 12 * i))
    a.node('body', g); a.save(ao_dist=1, ground=True)
def lamp():
    """Curly street lamp; the lantern hangs over the road side (-Y)."""
    a = Asset('ci_lamp'); T = P_TEAL; g = spin([(0, .42), (.18, .42), (.28, .26), (.55, .24), (.62, .3), (.72, .3), (.8, .12)], [T, GOLD], 12, lambda k, i: k in (4, 5))
    curl = [(0, 0, .7), (0, .02, 2.2), (0, .06, 3.6), (0, -.12, 4.5), (0, -.62, 4.9), (0, -1.16, 4.72), (0, -1.3, 4.3), (0, -1.02, 4.05), (0, -.78, 4.22), (0, -.86, 4.42)]
    g += tube(curl, [.11, .1, .09, .085, .08, .07, .06, .05, .045, .04], T, 8, 4) + torus(.15, .06, GOLD, (0, .04, 2.6), seg=10, seg2=5)
    g += (cyl((0, 0, 0), (0, 0, -.42), .035, T, seg=5) + spin([(-.38, .08), (-.5, .2), (-.66, .44), (-.72, .42)], [T], 12) + blob(.34, WARM2, (0, 0, -.88), 12) + blob(.07, GOLD, (0, 0, -1.24), 6)).at((0, -1.3, 4.35))
    a.node('body', g); a.save(ao_dist=.5, ground=True)
def tyre(R, W, hub, seg=11):
    """Small toy wheel, axle along X, outer face towards +X."""
    h = W / 2; return lathe([(-h, R*.5), (-h*.8, R), (h*.8, R), (h, R*.88), (h, R*.66), (h*.75, R*.6), (h*1.05, R*.2), (h*1.05, 0)], [RUBBER, WHITE, hub, GOLD], seg, 'X', caps=False, bands=[0]*4 + [1, 2, 3], sharp=35)
def tyres(xs, ys, R, W, hub):
    t = tyre(R, W, hub, 10); return sum(((t if s > 0 else t.at(rot=(0, 0, 180))).at((s*xs, y, R)) for s in (-1, 1) for y in ys), Geo())
def carbits(g, y0, y1, x, z, col=CHROME):
    """Round lamps front and rear."""
    for s in (-1, 1): g += lathe([(0, .2), (.07, .2), (.1, .16), (.1, .15), (.13, 0)], [col, WARM2], 9, caps=False, bands=[0, 0, 0, 1]).at((s*x, y0, z), (90, 0, 0)) + lathe([(0, .13), (.05, .13), (.08, 0)], glow('#ff3a2a', .45), 8, caps=False).at((s*x, y1, z), (-90, 0, 0))
    return g
def car_a():
    """Bubbly city runabout."""
    a = Asset('ci_car_a'); g = loft([(-1.95, .74, .26, .62), (-1.2, .90, .36, .68), (0, .95, .40, .70), (1.2, .92, .40, .72), (1.95, .72, .3, .68)], P_CORAL, .22, .22, 16, 3, exp=3.2)
    g += rr([(.86, .75, 1.17, .3), (1.48, .625, .81, .28), (1.58, .54, .68, .26), (1.63, .38, .5, .2)], P_CREAM).at((0, .2, 0))
    g += tile(1.02, .46, .05, PANE, c=.03).at((0, -.74, 1.22), (-30, 0, 0)) + tile(1.02, .4, .05, PANE, c=.03).at(rot=(0, 0, 180)).at((0, 1.14, 1.22), (30, 0, 0))
    for s in (-1, 1): g += sum((tile(.6, .36, .05, PANE, c=.03).at(rot=(0, 0, 90*s)).at((s*.672, y, 1.22), (0, -s*11.4, 0)) for y in (-.14, .54)), Geo()) + box((.05, .22, .06), CHROME, (s*.96, .1, .86), bevel=.015, seg=1) + sculpt(ell((.16, .48, .3)), P_CORAL, 44, res=20).at((s*.80, -1.15, .64)) + sculpt(ell((.16, .5, .32)), P_CORAL, 44, res=20).at((s*.80, 1.15, .64))
    g += tyres(.86, (-1.15, 1.15), .38, .3, P_BUTTER) + tube([(-.8, -1.86, .42), (0, -2.08, .42), (.8, -1.86, .42)], .08, CHROME, 5, 2) + tube([(-.8, 1.86, .42), (0, 2.06, .42), (.8, 1.86, .42)], .08, CHROME, 5, 2); g = carbits(g, -1.86, 1.9, .5, .74)
    g += box((.34, 1.2, .03), P_CREAM, (0, -1.32, .995), (7, 0, 0), .01, 1); a.node('body', g); a.save(ground=True)
def car_b():
    """Holiday van with luggage on the roof."""
    a = Asset('ci_car_b'); lo = P_TEAL; up = P_CREAM
    g = rr([(.34, .86, 1.86, .3), (.44, .94, 1.96, .35), (.98, .97, 2.0, .4), (1.02, .97, 2.0, .4), (1.1, .95, 1.98, .4), (1.12, .95, 1.98, .4), (1.6, .88, 1.86, .4), (1.86, .76, 1.7, .4), (1.95, .55, 1.45, .35)], [lo, P_BUTTER, up], [0, 0, 0, 1, 1, 2, 2, 2], 3)
    g += box((1.36, .06, .5), PANE, (0, -1.93, 1.42), (-10, 0, 0), .05, 1) + box((1.2, .06, .42), PANE, (0, 1.93, 1.44), (10, 0, 0), .05, 1)
    for s in (-1, 1):
        for y in (-1.15, -.3, .55, 1.32): g += tile(.66 if y < 1 else .56, .46, .05, PANE, c=.03).at(rot=(0, 0, 90*s)).at((s*.89, y, 1.42), (0, -s*8.5, 0))
        g += box((.04, .2, .06), CHROME, (s*.985, -.72, .92), bevel=.01, seg=1) + strut((s*.6, -1.1, 2.06), (s*.6, 1.2, 2.06), .06, CHROME) + sum((strut((s*.6, y, 1.88), (s*.6, y, 2.08), .06, CHROME) for y in (-1, 1.1)), Geo())
    g += tyres(.84, (-1.2, 1.2), .38, .3, P_CORAL) + box((1.7, .14, .16), CHROME, (0, -1.98, .46), bevel=.05, seg=1) + box((1.7, .14, .16), CHROME, (0, 1.98, .46), bevel=.05, seg=1); g = carbits(g, -1.97, 1.98, .62, .78)
    g += sum((tile(.62 - .1*i, .07, .05, P_CREAM, 0, .84 - .13*i, -1.97, .02) for i in range(3)), Geo()) + box((.9, .7, .34), WOOD, (-.05, -.55, 2.26), (0, 0, 4), .06, 1) + box((.14, .72, .36), P_BUTTER, (-.05, -.55, 2.26), (0, 0, 4), .02, 1) + box((.7, .55, .28), P_CORAL, (.1, .35, 2.23), (0, 0, -6), .06, 1) + cyl((-.5, .95, 2.24), (.5, .95, 2.24), .17, P_SKY, seg=8)
    a.node('body', g); a.save(ground=True)
def tram():
    """Two-section toy tram, 14 m long."""
    a = Asset('ci_tram'); g = Geo(); W = 1.32
    def car(y0, y1, nose):
        c = (y0 + y1) / 2; L = (y1 - y0) / 2; b = rr([(.42, W - .1, L - .1, .5), (.55, W, L, .6), (1.5, W, L, .6), (1.52, W, L, .6), (1.68, W, L, .6), (1.7, W, L, .6), (3.0, W - .06, L - .05, .6), (3.3, W - .2, L - .2, .55), (3.42, W - .5, L - .5, .4)], [P_CORAL, P_BUTTER, P_CREAM, P_TEAL], [0, 0, 1, 1, 1, 2, 3, 3], 3).at((0, c, 0))
        ys = np.linspace(y0 + 1.15, y1 - 1.05, 5) if nose < 0 else np.linspace(y0 + 1.05, y1 - 1.15, 5)
        for s in (-1, 1):
            for i, y in enumerate(ys):
                dr = i == 2; b += tile(1.0, 1.0 if not dr else 2.1, .07, WARM if i % 2 else PANE, 0, 0, 0, .03).at(rot=(0, 0, 90*s)).at((s*(W - .02), y, 2.35 if not dr else 1.8)) 
                if dr: b += bar(.06, 2.1, .1, P_TEAL).at(rot=(0, 0, 90*s)).at((s*(W - .02), y, 1.8)) + sum((bar(.09, 2.25, .1, P_TEAL).at(rot=(0, 0, 90*s)).at((s*(W - .02), y + q*.53, 1.8)) for q in (-1, 1)), Geo())
        for y in (y0 + 1.5, y1 - 1.5):
            b += box((1.7, 1.7, .3), DARK, (0, y, .4), bevel=.05, seg=1)
            for s in (-1, 1): b += sum((lathe([(-.3, .3), (-.28, .34), (.1, .34), (.12, .2), (.16, 0)], [NIGHT, STEEL], 9, 'X', caps=False, bands=[0, 0, 0, 1]).at((s*.98, y + q*.55, .34), (0, 0, 0 if s > 0 else 180)) for q in (-1, 1)), Geo())
        return b
    g += car(-7, -.35, -1) + car(.35, 7, 1)
    for i in range(4): g += block(2.2, .13, 2.5, NIGHT, .3, .04, .6, 2, 1, (0, -.27 + .18 * i))
    for s in (-1, 1): e = tile(1.7, 1.05, .08, PANE, 0, 2.35, 0, .03) + tile(1.5, .34, .1, NIGHT, 0, 3.05, .1, .03) + sum((lathe([(0, .22), (.1, .22), (.13, .17), (.16, 0)], [CHROME, WARM2], 12, bands=[0, 0, 1]).at((q*.72, 0, 1.08), (90, 0, 0)) for q in (-1, 1)), Geo()) + box((2.0, .3, .22), P_BUTTER, (0, 0, .56), bevel=.06, seg=1) + (sign('BERRY LOOP', .2, WARM2, 3.05, -.09, 0, .04, 1) if s > 0 else Geo()) + extrude(star(5, .24, .12), .06, P_CREAM, .015, 1).at((0, -.02, 1.1), (90, 0, 0)); g += (e.at((0, -6.99, 0)) if s > 0 else e.at((0, -6.99, 0), (0, 0, 0)).at(rot=(0, 0, 180)))
    g += box((1.0, 1.3, .16), DARK, (0, -3.6, 3.46), bevel=.04, seg=1) + sum((strut((q*.4, -3.1, 3.5), (q*.4, -4.2, 4.0), .08, STEEL) + strut((q*.4, -4.2, 4.0), (q*.4, -3.3, 4.5), .08, STEEL) for q in (-1, 1)), Geo()) + box((1.7, .2, .1), P_CORAL, (0, -3.3, 4.52), bevel=.03, seg=1)
    a.node('body', g); a.save(ao_dist=.8, ground=True)
def bench():
    """Slatted park bench with curly iron ends."""
    a = Asset('ci_bench'); g = sum((box((2.1, .16, .08), WOOD, (0, -.28 + .2*i, .5), bevel=.025, seg=1) for i in range(3)), Geo()) + sum((box((2.1, .07, .17), WOOD, (0, .24 + .05*i, .74 + .22*i), (-12, 0, 0), .025, 1) for i in range(2)), Geo())
    for s in (-1, 1): g += tube([(s*.85, -.42, .025), (s*.85, -.34, .42), (s*.85, .12, .44), (s*.85, .24, .7), (s*.85, .34, 1.12)], .05, P_TEAL, 6, 3) + tube([(s*.85, .34, .03), (s*.85, .2, .2), (s*.85, .1, .44)], .05, P_TEAL, 6, 2) + tube([(s*.85, -.36, .42), (s*.85, -.44, .7), (s*.85, -.2, .76), (s*.85, .26, .74)], .045, P_TEAL, 6, 2)
    a.node('body', g); a.save(ground=True)
def cone():
    """Road cone."""
    a = Asset('ci_cone'); g = box((.62, .62, .08), P_CORAL, (0, 0, .04), bevel=.03, seg=1) + spin([(.07, .25), (.3, .195), (.31, .197), (.48, .157), (.49, .152), (.62, .122), (.63, .124), (.74, .098), (.75, .09), (.86, .065), (.9, .035), (.9, 0)], [P_CORAL, WHITE], 16, lambda k, i: k in (2, 6))
    a.node('body', g); a.save(ground=True)
def planter():
    """Painted planter with tulips and a round bush."""
    a = Asset('ci_planter'); g = rr([(0, .85, .38, .1), (.08, .95, .45, .14), (.5, 1.0, .5, .16), (.52, 1.08, .56, .18), (.66, 1.08, .56, .18), (.68, .95, .43, .1), (.6, .93, .42, .1)], [P_CORAL, P_CREAM, WOOD2], [0, 0, 1, 1, 1, 2], 2) + bush(.36, LEAF, (0, .05, .55), 2, 5, 7) + bush(.27, LEAF2, (-.62, .05, .55), 4, 4, 6) + bush(.27, LEAF2, (.62, .05, .55), 6, 4, 6)
    for i, x in enumerate((-.8, -.42, .4, .78)): m = [P_BUTTER, PINK, P_CREAM, P_BUTTER][i]; z = 1.12 + .1 * (i % 2); g += strut((x, -.18, .6), (x, -.18, z), .05, LEAF2) + spin([(0, .05), (.06, .13), (.18, .14), (.27, .09), (.22, .05)], [m], 7).at((x, -.18, z - .02))
    a.node('body', g); a.save(ground=True)
def balloon():
    """Striped hot-air balloon with a basket."""
    a = Asset('ci_balloon'); cols = [P_CORAL, P_CREAM, P_TEAL, P_CREAM, P_BUTTER, P_CREAM]; pr = [(4.0, 1.15), (4.4, 1.5), (5.4, 2.55), (6.6, 3.55), (8.0, 4.35), (9.4, 4.7), (10.8, 4.5), (12.1, 3.75), (13.1, 2.6), (13.75, 1.3), (14, .02)]; S = 24
    g = spin(pr, cols + [P_ROSE], S, lambda k, i: 6 if k in (0,) else i // 2 % 6, 60) + torus(4.72, .16, P_BUTTER, (0, 0, 9.4), seg=28, seg2=5)
    g += ring_of(12, lambda i: extrude([(-.62, 0), (.62, 0), (0, -.95)], .1, [P_CORAL, P_BUTTER, P_TEAL][i % 3], .02, 1).at((0, -4.72, 9.35), (84, 0, 0)))
    g += spin([(4.02, 1.1), (4.35, .8), (4.35, 0)], [NIGHT], 12) + rr([(0, .75, .75, .25), (.1, .9, .9, .3), (1.15, 1.0, 1.0, .35), (1.18, 1.12, 1.12, .4), (1.4, 1.12, 1.12, .4), (1.42, .88, .88, .3), (.7, .85, .85, .3)], [WOOD, P_CORAL, WOOD2], [0, 0, 1, 1, 1, 2], 2)
    for k in range(4): g += face(bar(1.5, .1, .06, WOOD2, 0, .45), k, .96) + face(bar(1.5, .1, .06, WOOD2, 0, .8), k, .985)
    for sx in (-1, 1):
        for sy in (-1, 1): g += strut((sx*.92, sy*.92, 1.35), (sx*.95, sy*.95, 4.4), .09, NIGHT) + blob(.24, STONE2, (sx*1.12, sy*.5, .85), 6, 1.35)
    g += cyl((0, 0, 2.5), (0, 0, 3.0), .28, STEEL, seg=8) + spin([(3.0, .16), (3.3, .22), (3.9, .02)], [glow('#ffb03a', .9)], 8) + sum((strut((sx*.92, 0, 2.6), (sx*.2, 0, 2.7), .07, STEEL) for sx in (-1, 1)), Geo()) + sum((strut((sx*.93, -.93, 2.6), (sx*.93, .93, 2.6), .07, STEEL) for sx in (-1, 1)), Geo())
    a.node('body', g); a.save(ao_dist=1.5)
def blimp():
    """Zoomberry blimp, nose towards -Y; the gondola touches z=0."""
    a = Asset('ci_blimp'); C = 5.6; prof = [(-11, .05), (-10.8, .75), (-10, 1.75), (-8, 2.95), (-5, 3.75), (-1.5, 4.0), (2, 3.75), (5.5, 2.95), (8.5, 1.8), (10, 1.0), (10.4, .6), (10.4, 0)]; S = 24
    fn = lambda k, i: 1 if k < 2 else 2 if k > 8 else (1 if i % 6 == 0 else 0); q = 7.5
    g = spin(prof, [P_CREAM, P_CORAL, P_TEAL], S, fn, 60).at(rot=(0, 0, q)).at((0, 0, C), (-90, 0, 0))
    rad = lambda y: np.interp(y, [p[0] for p in prof], [p[1] for p in prof])
    for s in (-1, 1):
        def wrap(p, s=s): u, v, d = p[:, 0], p[:, 1], p[:, 2]; y = u * s - .9; r = rad(y) + d + .02; t = v / 3.9; return np.stack([s * r * np.cos(t), y, C + r * np.sin(t)], 1)
        g += warp(text('ZOOMBERRY', 2.1, .2, P_ROSE), wrap)
    for t in (0, 90, 180, 270): g += extrude([(0, 0), (1.9, 1.0), (2.7, 3.1), (2.5, 3.7), (.5, 3.5), (-.6, 2.6)], .3, P_CORAL if t % 180 else P_TEAL, .08, 1).at(rot=(0, 90, 0)).at((0, 0, 0)).at((0, 0, 0), (0, 0, 0)).xf(Matrix.Translation((0, 6.7, C)) @ Matrix.Rotation(math.radians(t), 4, 'Y') @ Matrix.Translation((0, 0, 1.3)) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))))
    g += loft([(-2.9, .6, .5, .85), (-2, .95, .8, .95), (1, .95, .8, .95), (2.4, .6, .55, 1.05)], P_TEAL, .35, .35, 18, 5, exp=3.4) + box((1.5, 3.6, .7), P_CREAM, (0, -.5, 1.75), bevel=.1, seg=1)
    for s in (-1, 1): g += sum((tile(.72, .6, .08, WARM, 0, 0, 0, .04).at(rot=(0, 0, 90*s)).at((s*.93, y, 1.08)) for y in (-1.7, -.8, .1, 1.0)), Geo()) + cyl((s*.9, 1.4, .7), (s*1.7, 1.4, .9), .1, STEEL, seg=6) + lathe([(-.6, .12), (-.4, .3), (.35, .34), (.5, .2)], P_CORAL, 10, 'Y').at((s*1.8, 1.4, .95))
    g += tile(1.0, .55, .1, WARM, 0, 1.15, -2.72, .05) + cyl((0, 10.3, C), (0, 10.75, C), .3, STEEL, seg=10)
    a.node('body', g); pr = lathe([(-.15, .32), (.2, .32), (.5, .05)], GOLD, 10) + ring_of(3, lambda i: ball((.26, 1.0, .07), P_BUTTER, (0, 1.05, 0), (0, 24, 0), seg=8)); a.node('spin_prop', pr, (0, 10.85, C), 'body', (-90, 0, 0)); a.save(ao_dist=1.5)
def arch():
    """Start and finish gate built from giant toy blocks. Panel for the game's text: 9 x 1.8 m."""
    a = Asset('ci_arch'); g = Geo(); c = 2.55; X = 12.25; m = [P_CORAL, P_BUTTER, P_TEAL, P_SKY]; sq = [(-.9, .36), (.9, .36), (.9, c-.36), (-.9, c-.36)]
    icons = [lambda t: extrude(star(5, .78, .4), .14, t, .03, 1), lambda t: lathe([(-.05, .66), (.07, .64), (.07, .34), (-.05, .32)], t, 16, caps=False), lambda t: extrude([(-.65, -.55), (.65, -.55), (0, .7)], .14, t, .04, 1), lambda t: extrude([(0, -.72), (.72, .05), (.68, .45), (.36, .62), (0, .38), (-.36, .62), (-.68, .45), (-.72, .05)], .14, t, .04, 1)]
    for s in (-1, 1):
        for i in range(4):
            b = block(c, c, c, m[(i + (s > 0)) % 4], .32, .2, 0, 2, 1); t = [P_CREAM, P_CORAL, P_CREAM, P_CREAM][(i + (s > 0)) % 4]
            for k in (0, 1, 2, 3): b += face(frame(sq, t, .14, .09, .03, -.02), k, c/2) + (face(icons[(i + k + (s > 0)) % 4](t).at((0, 0, c/2), (90, 0, 0)), k, c/2 + .05) if k != (1 if s > 0 else 3) else Geo())
            g += b.at((s * (X + .05 * (-1) ** i), 0, c * i * .995), (0, 0, s * (-3, 2.5, -2, 3)[i]))
    z = 4 * c * .995; g += block(28.2, 2.3, 2.6, P_CREAM, .4, .25, z, 2, 2) 
    for s in (-1, 1): # chequers beside the panel
        for i in range(8):
            for j in range(2): g += tile(.86, .86, .1, NIGHT if (i + j) % 2 else P_CORAL, s * (5.6 + .9 * i), z + .86 + .9 * j, -1.15, .03) if 5.6 + .9 * i < 13.4 else Geo()
    g += box((9, .16, 1.8), Mat('#1d2036', .4), (0, -1.21, z + 1.3), bevel=0) + frame([(-4.5, z + .4), (4.5, z + .4), (4.5, z + 2.2), (-4.5, z + 2.2)], P_CORAL, .2, .26, .06, -.05).at((0, -1.13, 0))
    for i, ch in enumerate('ZOOMBERRY'):
        w = 1.55; mm = m[i % 4]; g += (block(w, w, w, mm, .2, .13, 0, 2, 1) + sign(ch, 1.45, P_CREAM if i % 4 != 1 else P_ROSE, w/2, -w/2 - .04, d=.14)).at(((i - 4) * 1.95, 0, z + 2.58 + .02), (0, (-4, 3, -2, 5, 0, -5, 3, -3, 4)[i] * .35, (5, -4, 3, -6, 2, 5, -4, 6, -5)[i]))
    for s in (-1, 1): g += cyl((s*12.4, 0, z + 2.5), (s*12.4, 0, z + 5), .1, GOLD, seg=6) + flag(P_CORAL if s < 0 else P_TEAL, 1.9, 1.1).at((s*12.4 , 0, z + 4.4)) + blob(.22, GOLD, (s*12.4, 0, z + 5.05), 7)
    # bunting in three swags, all of it above 8 m
    for q in range(3):
        x0 = -10.8 + 7.2 * q; f = lambda t: (x0 + 7.2 * t, -.9, z - .05 - .72 * math.sin(pi * t)); g += tube([f(t) for t in (0, .25, .5, .75, 1)], .04, NIGHT, 4, 3)
        for i in range(8): p = f((i + .5) / 8); g += extrude([(-.36, 0), (.36, 0), (0, -.85)], .06, [P_CORAL, P_BUTTER, P_TEAL, P_SKY, P_CREAM][(i + q) % 5], .012, 1).at(p, (90, 0, 0))
    a.node('body', g); a.save(ao_dist=1.2, ground=True)

ALL = {'ci_' + f.__name__: f for f in (tower_a, tower_b, tower_c, tower_d, tower_e, shop_a, shop_b, shop_c, shop_d, clocktower, bridge_tower, tunnel, crane, watertower, billboard, fountain, tree_a, tree_b, lamp, car_a, car_b, tram, bench, cone, planter, balloon, blimp, arch)}
if __name__ == '__main__':
    for n, f in ALL.items():
        if want(n): f()
    if len(sys.argv) < 2: write_blend('city', 1.2)
