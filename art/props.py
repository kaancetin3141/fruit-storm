"""Özel şekerler, engeller, güçlendiriciler ve menü ikonları."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = math.radians
gold = lambda: mat('#ffb914', rough=.2, metal=.45, coat=1)
gloss = lambda c, c2=None: mat(c, rough=.18, coat=1, sss=.08)
steel = lambda c='#c9d2de': mat(c, rough=.25, metal=1)
circ = lambda r, n=48, x=0, y=0: [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def star_pts(n=5, r0=1, r1=.52, rot=90): return [((r0 if i % 2 == 0 else r1) * math.cos(R(rot + i * 180 / n)), (r0 if i % 2 == 0 else r1) * math.sin(R(rot + i * 180 / n))) for i in range(2 * n)]
def heart_pts(s=1, n=80): return [(s * .0625 * 16 * math.sin(t) ** 3, s * .0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + .1 * s) for t in [TAU * i / n for i in range(n)]]
def round_poly(pts, r=.12, n=6):
    out = []; m = len(pts)
    for i in range(m):
        p, a, b = [np.array(q, float) for q in (pts[i], pts[i - 1], pts[(i + 1) % m])]
        da, db = a - p, b - p; k = min(r, np.linalg.norm(da) * .45, np.linalg.norm(db) * .45)
        s, e = p + da / np.linalg.norm(da) * k, p + db / np.linalg.norm(db) * k
        for j in range(n + 1): t = j / n; out.append(tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e))
    return out


# ---- özel şekerler ----
def rocket_body(rot):
    """Çift başlı roket: satır/sütun temizler."""
    red, wh = gloss('#f0123c', '#ff3558'), gloss('#ffffff')
    o = []
    for i in range(5): o.append(cyl(.66, .262, (0, 0, -.52 + i * .26), red if i % 2 == 0 else wh, .0))
    for s in (1, -1):
        t = lathe([(.76, 0), (.78, .06), (.75, .12), (.62, .32), (.38, .56), (.12, .74), (.001, .78)], gold()); t.location = (0, 0, s * .62); t.rotation_euler = (0 if s > 0 else math.pi, 0, 0); o.append(t)
        o.append(torus(.73, .08, (0, 0, s * .66), gold()))
    join_parent(o, (0, 0, 0), (0, rot, 0) if rot else (0, 0, 0), 1.0)
def rocket_v(): rocket_body(0)
def rocket_h(): rocket_body(R(90))
def bomb():
    b = mat('#20242f', noise='#2c3242', nscale=2, rough=.2, coat=1)
    ball(1, (0, 0, -.12), b, sub=6)
    t = torus(.985, .085, (0, 0, -.12), gold(), (R(14), R(14), 0))
    c = join_parent([cyl(.36, .3, (0, 0, 0), gold(), .05), torus(.36, .06, (0, 0, .13), gold())], (.42, -.1, .80), (R(4), R(26), 0))
    sweep([(.47, -.1, .9), (.62, -.12, 1.2), (.92, -.12, 1.28), (1.1, -.12, 1.08)], [.075] * 4, mat('#e8d6b0', noise='#a98a55', nscale=14, rough=.8, bump=.6, bscale=26))
    ball(.17, (1.12, -.14, 1.05), mat('#ff9a1a', emit=5), sub=3)
    p = puffy(star_pts(8, .36, .15, 0), .06, .02, mat('#ffe14a', emit=3)); p.location = (1.12, -.3, 1.05)
def discoball():
    cols = ['#ff2d55', '#ff8a00', '#ffd60a', '#2fd158', '#0a9bff', '#a83bff']; ms = [mat(c, rough=.12, coat=1, metal=.35) for c in cols]
    ball(.98, (0, 0, 0), mat('#f3e9ff', rough=.2, metal=.8), sub=5); o = []
    n = 11
    for j in range(n):
        th = math.pi * (j + .5) / n; m = max(3, round(2 * n * math.sin(th)))
        for i in range(m):
            a = TAU * (i + .5 * (j % 2)) / m; d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
            if d.y > .35: continue
            q = box((TAU * math.sin(th) / m * .92, math.pi / n * .90, .10), d * 1.0, ms[int((a / TAU * 6 + j * .55)) % 6], .025, 3)
            q.rotation_euler = Matrix((Vector((-math.sin(a), math.cos(a), 0)), Vector((-math.cos(th) * math.cos(a), -math.cos(th) * math.sin(a), math.sin(th))), d)).transposed().to_euler(); o.append(q)
    join_parent(o, (0, 0, 0), (R(18), R(14), 0))


# ---- engeller ----
def rock(crack):
    m = mat('#7d8794', noise='#b9c0c8', nscale=2.4, rough=.75, bump=.5, bscale=9)
    o = box((1.9, .9, 1.9), (0, 0, 0), m, .34, 8); mod(o, 'REMESH', mode='VOXEL', voxel_size=.03, use_smooth_shade=True)
    displace(o, .16, .42); displace(o, .05, .12)
    if crack:
        c = mat('#20242b', rough=1)
        for pts in ([(-.5, -.52, 1), (-.25, -.56, .45), (-.45, -.58, .1), (-.05, -.6, -.3), (-.2, -.56, -.95)], [(-.05, -.6, -.3), (.4, -.58, -.1), (.9, -.5, -.35)], [(-.25, -.56, .45), (.25, -.6, .6), (.55, -.52, .98)], [(-.45, -.58, .1), (-.95, -.5, .2)]):
            sweep(pts, [.02, .07, .06, .02], c, 8, 40)
    else:
        g = mat('#5da32a', noise='#8fd13f', nscale=9, rough=.9, bump=.8, bscale=30)
        for x, z, s in ((-.6, .86, .34), (-.2, .95, .27), (-.88, .55, .24), (.72, -.86, .24)):
            b = ball(s, (x, -.16, z), g, (1.3, .9, .55), 4); displace(b, .1, .1)
def stone2(): rock(False)
def stone1(): rock(True)
def ice(layers):
    m = mat('#bfe9ff', rough=.05, trans=.0, coat=1, sss=.4, sssr=(.3, .7, 1), bump=.25, bscale=2.2)
    # çerçeve: ortası saydam kalır, meyve görünür
    out = round_poly([(-1.02, -1.02), (1.02, -1.02), (1.02, 1.02), (-1.02, 1.02)], .34); k = .70 if layers == 1 else .56
    inn = round_poly([(-k, -k), (-k + .1, k - .06), (k - .06, k), (k, -k + .12)], .30)
    o = puffy(out, .42, .14, m, holes=(inn,)); bpy.context.view_layer.update()
    rnd = random.Random(5 + layers)
    for i in range(9 if layers == 1 else 17):
        a = rnd.uniform(0, TAU); r = rnd.uniform(.86, 1.0); x, z = [max(-.92, min(.92, 1.25 * r * f(a))) for f in (math.cos, math.sin)]
        c = cyl(.13 * rnd.uniform(.8, 1.4), .5 * rnd.uniform(.7, 1.3), (x, -.22, z), m, .02, (R(90) + rnd.uniform(-.5, .5), rnd.uniform(-.6, .6), 0), 6, .02)
def ice1(): ice(1)
def ice2(): ice(2)
def choco():
    m = mat('#4a2110', noise='#6a3218', nscale=1.4, rough=.22, coat=.7, bump=.05, bscale=12)
    box((2, .5, 2), (0, .1, 0), m, .14)
    for x in (-.47, .47):
        for z in (-.47, .47):
            box((.82, .35, .82), (x, -.2, z), m, .13, 6)
            s = puffy(star_pts(4, .24, .10, 90), .1, .035, mat('#7a3d1e', rough=.2, coat=.8), (x, -.38, z))
def crate():
    """Renkli kasa: ortadaki açık pencereye oyun meyveyi çizer."""
    w = mat('#c47a34', noise='#dd9a4e', nscale=3, stretch=(1, 3, 9), rough=.45, coat=.35, bump=.35, bscale=8); d = mat('#8e4f1e', noise='#a8642a', nscale=3, stretch=(9, 3, 1), rough=.5, coat=.3, bump=.35, bscale=8)
    box((1.8, .3, 1.8), (0, .3, 0), mat('#5d3212', rough=.7), .06)
    for x in (-.55, 0, .55): box((.5, .2, 1.7), (x, .1, 0), mat('#f0d3a4', noise='#e2bd84', nscale=3, stretch=(9, 3, 1), rough=.6, bump=.3, bscale=8), .05)
    for s in (1, -1):
        box((2.0, .5, .36), (0, -.1, s * .82), w, .09); box((.36, .46, 1.36), (s * .82, -.08, 0), d, .08)
        for x in (-.84, .84): cyl(.085, .12, (x, -.36, s * .84), steel('#ffd98a'), .03, (R(90), 0, 0), 24)
def acorn():
    n = mat('#c9742a', noise='#a4541a', nscale=2, stretch=(3, 3, .6), rough=.22, coat=1, sss=.1)
    c = mat('#6d4526', noise='#8d6238', nscale=5, rough=.7, bump=.9, bscale=9, voronoi=True); o = []
    o.append(lathe([(.001, -1.22), (.05, -1.12), (.30, -.95), (.62, -.55), (.76, -.05), (.74, .30), (.60, .42)], n))
    o.append(lathe([(.70, .10), (.93, .16), (.98, .34), (.86, .60), (.55, .80), (.20, .88), (.001, .89)], c))
    o.append(sweep([(0, 0, .82), (.03, 0, 1.05), (.16, 0, 1.28)], [.10, .085, .11], c))
    l = puffy([(.12, 1.0), (.42, 1.30), (.86, 1.36), (1.14, 1.12), (.82, .94), (.42, .88)], .14, .05, gloss('#4fb52a'), (0, -.12, 0), smooth_pts=True); o.append(l)
    join_parent(o, rot=(R(6), R(14), 0))
def basket():
    b = mat('#d99a4a', noise='#b87530', nscale=3, stretch=(9, 9, 2), rough=.55, coat=.3, bump=.4, bscale=10); o = []
    o.append(lathe([(.001, -.62), (.72, -.62), (.80, -.50), (.98, .20), (.94, .22), (.72, -.44), (.001, -.46)], b))
    for i, z in enumerate((-.48, -.27, -.06, .15)): o.append(torus(.83 + .062 * i, .085, (0, 0, z), b))
    for k in range(22): a = TAU * k / 22; o.append(sweep([(.84 * math.cos(a), .84 * math.sin(a), -.58), (.94 * math.cos(a), .94 * math.sin(a), -.15), (1.04 * math.cos(a), 1.04 * math.sin(a), .24)], [.055] * 3, mat('#a8642a', rough=.5, coat=.3), 8, 10))
    o.append(torus(1.03, .10, (0, 0, .26), mat('#e8123c', rough=.25, coat=1)))
    join_parent(o, rot=(R(14), 0, 0))
def chest():
    w = mat('#8a4a1c', noise='#b8692c', nscale=3, stretch=(1, 3, 9), rough=.45, coat=.3, bump=.35, bscale=8); g = gold(); o = []
    o.append(box((2.0, 1.2, .95), (0, 0, -.5), w, .07))
    l = cyl(.60, 2.0, (0, 0, 0), w, .05, (0, R(90), 0)); l.location = (0, 0, .08); l.scale = (1.0, 1, 1); o.append(l)
    for x in (-.82, .82):
        o.append(box((.24, 1.28, 1.0), (x, 0, -.5), g, .05)); c = cyl(.65, .24, (x, 0, .08), g, .04, (0, R(90), 0)); o.append(c)
    o.append(box((2.06, 1.28, .14), (0, 0, .02), g, .04)); o.append(box((2.06, 1.28, .12), (0, 0, -.94), g, .04))
    o.append(box((.5, .16, .56), (0, -.66, -.06), g, .07)); k = mat('#2a1606', rough=.6)
    o.append(cyl(.085, .1, (0, -.73, .0), k, 0, (R(90), 0, 0))); o.append(box((.07, .1, .2), (0, -.73, -.12), k, 0))
    join_parent(o, (0, 0, .15), (R(12), 0, R(-16)))
def boss():
    m = mat('#4e240f', noise='#6d3519', nscale=1.3, rough=.2, coat=.9); g = gold(); w = gloss('#ffffff'); k = gloss('#140804')
    box((2.1, 1.1, 1.8), (0, 0, -.3), m, .42, 10)
    for s in (-1, 1):
        ball(.30, (s * .42, -.52, -.12), w, (1, .5, 1.05)); ball(.14, (s * .36, -.68, -.16), k, (1, .4, 1.1)); ball(.045, (s * .36 - .05, -.745, -.10), mat('#ffffff', emit=2), sub=3)
        sweep([(s * .78, -.62, .34), (s * .45, -.70, .22), (s * .14, -.66, .06)], [.06, .095, .05], k)
        ball(.17, (s * .75, -.5, -.5), mat('#c2452f', rough=.5), (1, .3, .7), 4)
    sweep([(-.38, -.57, -.72), (-.15, -.62, -.58), (.15, -.62, -.58), (.38, -.57, -.72)], [.03, .075, .075, .03], k)
    for x in (-.17, .17): puffy([(-.08, .07), (.08, .07), (0, -.12)], .08, .02, w, (x, -.67, -.67))
    cr = []
    n = 120; v = []; f = []
    for i in range(n):
        a = TAU * i / n; h = .34 + .36 * abs(math.cos(a * 2.5)) ** 1.6; r = .68
        v += [(r * math.cos(a), r * .72 * math.sin(a), 0), (r * 1.08 * math.cos(a), r * .78 * math.sin(a), h)]
    for i in range(n): a, b = 2 * i, 2 * ((i + 1) % n); f.append((a, b, b + 1, a + 1))
    c = mesh(v, f, g); mod(c, 'SOLIDIFY', thickness=.09); mod(c, 'BEVEL', width=.02, segments=3); cr.append(c)
    t = torus(.70, .075, (0, 0, .03), g); t.scale = (1, .73, 1); cr.append(t)
    for i in range(5):
        a = TAU * i / 5 - math.pi / 2 - TAU / 10 * 0; cr.append(ball(.085, (.735 * math.cos(a), .53 * math.sin(a), .12), gloss(['#ff2d55', '#18a8ff', '#2fd158'][i % 3]), sub=3))
        a = TAU * i / 5; cr.append(ball(.08, (.735 * math.cos(a), .53 * math.sin(a), .74), g, sub=3))
    join_parent(cr, (0, 0, .56), (R(4), R(-7), 0))
def honey(l):
    m = mat('#ffa200', noise='#ffc22e', nscale=1.4, rough=.06, coat=1, sss=.5, sssr=(1, .5, .05))
    pts = [(-1, 1), (1, 1), (1, .45)]
    dr = [(.86, -.15 if l == 1 else -.75, .13), (.44, .28, 0), (.18, -.42 if l == 1 else -.95, .15), (-.2, .30, 0), (-.5, -.05 if l == 1 else -.62, .14), (-.78, .32, 0), (-.95, .1, .06)]
    q = [(-1.0, .95), (-.6, 1.02), (0, 1.0), (.6, 1.02), (1.0, .95), (1.02, .5)]
    for x, z, w in dr: q += [(x + w, z + .12), (x, z - .06), (x - w, z + .12)] if w else [(x, z)]
    puffy(q, .36, .13, m, smooth_pts=True)
    if l == 2: puffy(round_poly([(-1, -1), (1, -1), (1, -.72), (.5, -.80), (0, -.7), (-.5, -.82), (-1, -.7)], .12), .3, .1, m)
def honey1(): honey(1)
def honey2(): honey(2)


# ---- ikonlar ----
def coin():
    g = gold(); o = [cyl(1.0, .26, (0, 0, 0), g, .07, (R(90), 0, 0), 96), torus(.82, .075, (0, -.13, 0), g, (R(90), 0, 0)), puffy(star_pts(5, .56, .27), .16, .05, mat('#fff3b0', rough=.25, coat=1), (0, -.17, -.02))]
    join_parent(o, rot=(0, 0, R(-22)))
def heart(): puffy(heart_pts(1.1), .95, .42, gloss('#f2103c', '#ff3d5e'), seg=12)
def star(): puffy(round_poly(star_pts(5, 1.12, .60), .16), .66, .26, gloss('#ffb400', '#ffd23a'), rot=(0, R(6), 0), seg=12)
def crown():
    n = 160; v = []; f = []; g = gold()
    for i in range(n):
        a = TAU * i / n; h = .5 + .62 * abs(math.cos(a * 2.5 + math.pi / 2 * 0)) ** 1.5
        v += [(.9 * math.cos(a), .9 * math.sin(a), -.6), (1.08 * math.cos(a), 1.08 * math.sin(a), h - .6 + .1)]
    for i in range(n): a, b = 2 * i, 2 * ((i + 1) % n); f.append((a, b, b + 1, a + 1))
    c = mesh(v, f, g); mod(c, 'SOLIDIFY', thickness=.1); o = [c, torus(.92, .1, (0, 0, -.55), g), torus(.94, .06, (0, 0, -.25), g)]
    for i in range(5): a = TAU * i / 5; o.append(ball(.13, (1.09 * math.cos(a), 1.09 * math.sin(a), .66), gloss('#ff2d55'), sub=4))
    for i in range(10): a = TAU * i / 10 + .3; o.append(ball(.09, (.97 * math.cos(a), .97 * math.sin(a), -.4), gloss(['#18a8ff', '#ff2d55'][i % 2]), sub=3))
    join_parent(o, (0, 0, 0), (R(8), R(-6), R(-18)))
def bolt(): puffy(round_poly([(.25, 1.2), (-.72, -.12), (-.10, -.12), (-.34, -1.2), (.74, .26), (.10, .26), (.50, 1.2)], .09), .5, .17, gloss('#ffb300', '#ffd83a'), rot=(0, R(8), R(-14)))
def flame():
    puffy([(0, -1.05), (.55, -.92), (.82, -.42), (.66, .12), (.42, .42), (.36, .1), (.16, .62), (-.12, 1.2), (-.2, .7), (-.52, .28), (-.8, -.3), (-.6, -.88)], .6, .24, gloss('#ff4a12', '#ff7a1a'), smooth_pts=True)
    puffy([(0, -.92), (.38, -.8), (.46, -.42), (.22, -.12), (.05, .28), (-.14, -.02), (-.42, -.4), (-.36, -.8)], .4, .16, mat('#ffd21f', rough=.2, coat=1, emit=.35), (0, -.32, 0), smooth_pts=True)
def shield():
    P = [(0, 1.1), (.5, .92), (.95, .82), (.92, .0), (.6, -.7), (0, -1.15), (-.6, -.7), (-.92, 0), (-.95, .82), (-.5, .92)]
    puffy(P, .45, .18, gold(), smooth_pts=True); puffy([(x * .78, y * .78) for x, y in P], .4, .12, gloss('#1277f0', '#3aa0ff'), (0, -.15, 0), smooth_pts=True)
    puffy(star_pts(5, .42, .21), .2, .06, gold(), (0, -.38, .02))
def gift(c='#e8123c', r=None):
    m = gloss(c); g = r or gold(); o = [box((1.7, 1.7, 1.25), (0, 0, -.35), m, .08), box((1.86, 1.86, .42), (0, 0, .42), m, .08)]
    for sz, z in (((.38, 1.74, 1.27), -.35), ((.40, 1.90, .44), .42)): o += [box(sz, (0, 0, z), g, .02), box((sz[1], sz[0], sz[2]), (0, 0, z), g, .02)]
    for s in (-1, 1):
        l = torus(.27, .085, (0, 0, 0), g); l.scale = (1.55, .85, 1.7); l.rotation_euler = (R(90), R(s * -24), 0); l.location = (s * .42, -.05, .84); o.append(l)
    o.append(ball(.17, (0, -.05, .74), g)); join_parent(o, (0, 0, -.05), (R(8), 0, R(32)))
def trophy():
    g = gold(); lathe([(.001, -.28), (.18, -.26), (.42, -.08), (.68, .35), (.76, .85), (.80, 1.06), (.86, 1.1), (.80, 1.12), (.70, 1.0), (.3, .9), (.001, .88)], g)
    lathe([(.001, -1.2), (.5, -1.2), (.5, -1.02), (.24, -.92), (.13, -.62), (.2, -.36), (.001, -.2)], g); box((1.15, .9, .26), (0, 0, -1.2), gloss('#7a1d2e'), .06)
    for s in (-1, 1): sweep([(s * .74, 0, .9), (s * 1.12, 0, .95), (s * 1.18, 0, .5), (s * .86, 0, .12), (s * .5, 0, .05)], [.07, .09, .09, .08, .06], g)
    puffy(star_pts(5, .34, .16), .14, .05, mat('#fff3b8', rough=.25, coat=1), (0, -.76, .5), (R(-8), 0, 0))
def medal():
    puffy([(-.55, 1.2), (-.05, 1.2), (.28, .2), (-.12, .1)], .12, .04, gloss('#1277f0'), (0, .1, 0)); puffy([(.55, 1.2), (.05, 1.2), (-.28, .2), (.12, .1)], .12, .04, gloss('#f0123c'), (0, 0, 0))
    g = gold(); puffy(round_poly(star_pts(14, .82, .72), .05), .24, .08, g, (0, -.1, -.38)); torus(.55, .06, (0, -.24, -.38), g, (R(90), 0, 0)); puffy(star_pts(5, .42, .2), .16, .05, mat('#fff3b8', rough=.25, coat=1), (0, -.28, -.38))
def hammer():
    st = steel('#b9c4d6'); o = [box((1.5, .72, .72), (0, 0, .72), st, .12), box((.24, .84, .84), (.72, 0, .72), gold(), .07), box((.24, .84, .84), (-.72, 0, .72), gold(), .07)]
    o.append(sweep([(0, 0, .5), (0, 0, -.2), (0, 0, -1.2)], [.15, .15, .19], mat('#a35a22', noise='#c97c3a', nscale=3, stretch=(6, 6, 1), rough=.4, coat=.5))); o.append(sweep([(0, 0, -.75), (0, 0, -1.25)], [.205, .225], gloss('#d11a3a')))
    join_parent(o, (0, 0, 0), (0, R(32), R(-24)), .95)
def shuffle():
    for s, c in ((1, gloss('#19b45a', '#3ddc7c')), (-1, gloss('#1277f0', '#3aa0ff'))):
        P = [(-1.05, s * -.12, s * .48), (-.55, s * -.12, s * .48), (.0, s * -.12, 0), (.42, s * -.12, s * -.46), (.62, s * -.12, s * -.48)]
        sweep(P, [.17] * 5, c); puffy(round_poly([(0, .42), (.56, 0), (0, -.42)], .08), .36, .14, c, (.58, s * -.12, s * -.48))
def clock():
    g = gold(); o = [cyl(1.0, .36, (0, 0, 0), gloss('#f0123c'), .1, (R(90), 0, 0), 96), torus(.88, .11, (0, -.18, 0), g, (R(90), 0, 0)), cyl(.84, .06, (0, -.18, 0), mat('#fffdf4', rough=.3, coat=.6), .01, (R(90), 0, 0))]
    k = gloss('#23283a')
    for i in range(12): a = TAU * i / 12; o.append(box((.06, .05, .17), (.68 * math.sin(a), -.22, .68 * math.cos(a)), k, .01, rot=(0, a, 0)))
    o += [box((.10, .06, .56), (0, -.26, .24), k, .03), box((.10, .06, .42), (.17, -.28, -.08), gloss('#f0123c'), .03, rot=(0, R(118), 0)), ball(.1, (0, -.28, 0), g, sub=4)]
    o += [cyl(.16, .3, (0, 0, 1.12), g, .03), torus(.17, .05, (0, 0, 1.36), g, (R(90), 0, 0)), cyl(.11, .26, (.74, 0, .86), g, .02, (0, R(42), 0))]; join_parent(o, (0, 0, -.1), (0, 0, R(-16)))
def fish():
    m = gloss('#ff7a12', '#ffa22e'); w = gloss('#ffffff'); o = []; b = ball(1, (0, 0, 0), m, (1.0, .58, .74), 6); o.append(b)
    for x, r in ((-.28, .62), (.42, .60)):
        t = torus(.53, .085, (x, 0, 0), w, (0, R(90), 0)); k = math.sqrt(max(0, 1 - (x / 1.0) ** 2)); t.scale = (.74 * k / .56, .58 * k / .56, 1.3); o.append(t)
    o.append(puffy([(0, 0), (.5, .56), (.62, .3), (.5, 0), (.62, -.3), (.5, -.56)], .2, .08, m, (.82, 0, 0), smooth_pts=True)); o.append(puffy([(-.5, 0), (-.2, .42), (.35, .38), (.45, 0)], .16, .06, m, (0, 0, .62), smooth_pts=True)); o.append(puffy([(0, 0), (.42, .12), (.36, -.26)], .12, .05, gloss('#ff5a00'), (.05, -.55, -.12), smooth_pts=True))
    o += [ball(.2, (-.62, -.38, .18), w, (1, .6, 1)), ball(.11, (-.67, -.49, .18), gloss('#10131c'), (1, .5, 1)), ball(.035, (-.71, -.54, .23), mat('#ffffff', emit=2), sub=3)]
    o.append(sweep([(-.9, -.26, -.12), (-.78, -.38, -.2), (-.62, -.44, -.18)], [.02, .035, .02], gloss('#8a2a00'))); join_parent(o, (-.1, 0, 0), (0, R(6), R(12)))
def bulb():
    lathe([(.32, -.62), (.36, -.4), (.66, .02), (.84, .45), (.70, .92), (.36, 1.16), (.001, 1.2)], mat('#ffc91f', rough=.08, coat=1, sss=.3, sssr=(1, .7, .1), emit=.12))
    for i in range(4): torus(.33 - i * .02, .075, (0, 0, -.68 - i * .125), steel())
    ball(.22, (0, 0, -1.14), mat('#30343f', rough=.4), (1, 1, .6))
def cart():
    m = gloss('#19b45a', '#3ddc7c'); g = steel(); o = [mesh([(-.72, -.45, -.35), (.62, -.45, -.35), (.62, .45, -.35), (-.72, .45, -.35), (-.95, -.6, .55), (.85, -.6, .55), (.85, .6, .55), (-.95, .6, .55)], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, False)]
    mod(o[0], 'SOLIDIFY', thickness=.12); mod(o[0], 'BEVEL', width=.05, segments=4)
    o.append(sweep([(.85, -.0, .5), (1.05, 0, .85), (1.42, 0, .92)], [.08] * 3, g))
    for x in (-.45, .45):
        for y in (-.42, .42): o.append(torus(.17, .08, (x, y, -.72), mat('#23283a', rough=.4), (R(90), 0, 0))); o.append(cyl(.1, .1, (x, y, -.72), gold(), .02, (R(90), 0, 0)))
    for x, z, c in ((-.5, .62, '#f0123c'), (0, .72, '#ffb400'), (.45, .6, '#a83bff')): o.append(ball(.32, (x, 0, z), gloss(c)))
    join_parent(o, (-.1, 0, 0), (R(6), 0, R(-20)))
def clipboard():
    o = [box((1.6, .18, 2.0), (0, 0, 0), mat('#a35a22', noise='#c97c3a', nscale=3, stretch=(6, 1, 1), rough=.4, coat=.6), .08), box((1.3, .06, 1.62), (0, -.12, -.08), mat('#fffdf4', rough=.5), .02), box((.7, .2, .28), (0, -.14, .92), gold(), .07)]
    for i, z in enumerate((.4, -.05, -.5)):
        o.append(sweep([(-.46, -.19, z), (-.38, -.19, z - .1), (-.2, -.19, z + .12)], [.045] * 3, gloss('#19b45a'))); o.append(box((.62, .05, .1), (.22, -.17, z), mat('#8a93ab', rough=.5), .02))
    join_parent(o, (0, 0, 0), (0, R(6), R(-18)))
def tree():
    g = mat('#2f9a2a', noise='#74cf3c', nscale=3, rough=.6, bump=.6, bscale=7)
    lathe([(.34, -1.15), (.2, -.8), (.17, -.3), (.24, .1)], mat('#7a4a22', noise='#9c6532', nscale=6, stretch=(4, 4, .6), rough=.8))
    for x, y, z, r in ((0, 0, .55, .72), (-.55, -.05, .2, .5), (.55, -.05, .22, .5), (-.3, -.1, .85, .45), (.35, -.1, .85, .42)): b = ball(r, (x, y, z), g, sub=5); displace(b, .14, .16)
    for x, y, z in ((-.5, -.55, .25), (.12, -.78, .5), (.55, -.55, .3), (-.2, -.62, .95), (.42, -.5, .9)): ball(.12, (x, y, z), gloss('#f0123c'), sub=4)
    cyl(.75, .12, (0, 0, -1.18), mat('#6cc23a', rough=.8), .05)
def people():
    for x, y, s, c in ((-.62, .3, .84, '#19b45a'), (.62, .3, .84, '#a83bff'), (0, -.25, 1.0, '#1277f0')):
        lathe([(.62 * s, -1.0), (.64 * s, -.75), (.5 * s, -.3), (.2 * s, -.05), (.001, 0)], gloss(c)).location = (x, y, .0); ball(.42 * s, (x, y, .38 * s), mat('#ffc79a', rough=.35, coat=.4, sss=.2))
        ball(.44 * s, (x, y + .06, .46 * s), mat('#5a3216', rough=.4, coat=.3), (1, .98, .86))
def wheel():
    cs = ['#f0123c', '#ffb400', '#19b45a', '#1277f0', '#a83bff', '#ff7a12', '#12c2c2', '#ff4f9a']; o = []
    for i, c in enumerate(cs):
        a0, a1 = TAU * i / 8, TAU * (i + 1) / 8; o.append(puffy([(0, 0)] + [(.92 * math.cos(a0 + (a1 - a0) * k / 10), .92 * math.sin(a0 + (a1 - a0) * k / 10)) for k in range(11)], .24, .03, gloss(c)))
    o += [torus(.98, .12, (0, -.02, 0), gold(), (R(90), 0, 0)), ball(.2, (0, -.14, 0), gold(), (1, .7, 1))]
    for i in range(8): a = TAU * i / 8; o.append(ball(.055, (.98 * math.cos(a), -.14, .98 * math.sin(a)), mat('#ffffff', emit=.6), sub=3))
    o.append(puffy([(-.17, .22), (.17, .22), (0, -.2)], .2, .06, gloss('#f0123c'), (0, -.24, 1.0))); join_parent(o, rot=(0, 0, R(-14)))
def castle():
    s = mat('#d9cdbb', noise='#c2b39c', nscale=4, rough=.7, bump=.3, bscale=8); r = gloss('#d11a3a'); o = [box((1.3, .8, 1.0), (0, 0, -.4), s, .03)]
    for x in (-.8, .8): o += [cyl(.36, 1.5, (x, 0, -.15), s, .03), cyl(.46, .75, (x, 0, .95), r, .02, r2=.02), ball(.07, (x, 0, 1.33), gold(), sub=3)]
    o += [cyl(.34, 1.1, (0, .1, .4), s, .03), cyl(.45, .75, (0, .1, 1.3), gloss('#1277f0'), .02, r2=.02)]
    for x in (-.4, 0, .4): o.append(box((.22, .84, .2), (x, 0, .2), s, .02))
    d = mat('#6b3a16', rough=.6); o += [box((.42, .1, .5), (0, -.4, -.65), d, .02), cyl(.21, .1, (0, -.4, -.4), d, .01, (R(90), 0, 0))]
    for x in (-.8, .8): o.append(box((.12, .1, .26), (x, -.34, .15), d, .03))
    join_parent(o, (0, 0, -.15), (R(8), 0, R(-16)))
def calendar():
    o = [box((1.9, .3, 1.8), (0, 0, -.1), gloss('#ffffff'), .14), box((1.92, .34, .52), (0, 0, .62), gloss('#f0123c'), .12)]
    for x in (-.5, .5): o.append(sweep([(x, -.2, .95), (x, -.1, 1.12), (x, .1, 1.12), (x, .2, .95)], [.06] * 4, steel()))
    for i in range(9): o.append(box((.34, .06, .28), (-.52 + .52 * (i % 3), -.16, .12 - .38 * (i // 3)), gloss('#ffb400' if i == 4 else '#c7d0e2'), .05))
    join_parent(o, rot=(0, R(4), R(-20)))
def honeyjar():
    h = mat('#ff9d00', noise='#ffbf2a', nscale=1.2, rough=.08, coat=1, sss=.4, sssr=(1, .5, .05)); lathe([(.001, -1.05), (.6, -1.05), (.86, -.8), (.94, -.2), (.86, .35), (.62, .6), (.6, .72), (.001, .72)], h)
    cyl(.7, .3, (0, 0, .82), mat('#fff0cf', rough=.4, coat=.4), .08); cyl(.45, .05, (0, -.0, .98), gold(), .02); puffy(round_poly([(.5 * math.cos(TAU * i / 6), .5 * math.sin(TAU * i / 6)) for i in range(6)], .08), .1, .03, mat('#fff6df', rough=.4, coat=.5), (0, -.93, -.2)); puffy(heart_pts(.26), .1, .04, gloss('#f0123c'), (0, -1.0, -.22))
def target():
    o = []
    for i, (r, c) in enumerate(((1.05, '#f0123c'), (.80, '#ffffff'), (.55, '#f0123c'), (.28, '#ffffff'))): o.append(cyl(r, .2, (0, -.05 * i, 0), gloss(c), .04, (R(90), 0, 0), 96))
    d = Vector((.62, -1, .5)).normalized(); s = Vector((0, -.25, 0)); o.append(sweep([s, s + d * .7, s + d * 1.35], [.045] * 3, gold()))
    join_parent(o, rot=(0, 0, R(-18)))
def dice():
    o = [box((1.5, 1.5, 1.5), (0, 0, 0), gloss('#ffffff'), .24, 8)]; k = gloss('#f0123c'); e = .745
    for x, z in ((-.38, .38), (.38, -.38), (0, 0), (.38, .38), (-.38, -.38)): o.append(ball(.15, (x, -e, z), k, (1, .25, 1), 4))
    for y, z in ((-.35, .35), (.35, -.35), (0, 0)): o.append(ball(.15, (e, y, z), k, (.25, 1, 1), 4))
    o.append(ball(.2, (0, 0, e), k, (1, 1, .25), 4)); join_parent(o, rot=(R(20), 0, R(-36)))
def boom():
    puffy(round_poly(star_pts(10, 1.2, .74, 5), .05), .3, .1, gloss('#ff3d12')); puffy(round_poly(star_pts(10, .92, .56, 20), .05), .3, .1, gloss('#ffa000', '#ffc020'), (0, -.18, 0)); puffy(round_poly(star_pts(9, .58, .34, 0), .05), .25, .08, mat('#fff4b0', rough=.2, coat=1, emit=.5), (0, -.36, 0))
def sparkle():
    m = gloss('#ffb400', '#ffd84a')
    for x, z, s in ((-.18, -.1, 1.0), (.82, .72, .42), (.78, -.78, .3)): puffy([(s * a, s * b) for a, b in star_pts(4, 1.05, .30)], .42 * s, .13 * s, m, (x, 0, z))
def hand():
    m = mat('#ffc79a', noise='#ffb98a', nscale=1.5, rough=.35, coat=.5, sss=.3); 
    a = [sweep([(-.22, 0, -.35), (-.22, 0, .4), (-.22, 0, 1.12)], [.24, .22, .17], m), ball(.17, (-.22, 0, 1.12), m)]
    for i, x in enumerate((.14, .47, .76)): a += [ball(.235 - i * .015, (x, -.14, .02 - i * .06), m, (1, 1.1, 1.35))]
    a += [ball(.68, (.24, .05, -.42), m, (.98, .5, .85)), sweep([(-.2, -.1, -.6), (-.6, -.15, -.25), (-.78, -.15, .1)], [.27, .22, .15], m), ball(.15, (-.78, -.15, .1), m), cyl(.46, .36, (.24, .05, -1.08), gloss('#1277f0'), .08)]
    join_parent(a, rot=(0, R(-14), 0))
def house():
    o = [box((1.35, 1.1, 1.0), (0, 0, -.45), mat('#fff0d6', rough=.5), .05), puffy(round_poly([(-1.05, 0), (0, .95), (1.05, 0)], .06), 1.35, .07, gloss('#f0123c'), (0, 0, .0)), box((.36, .1, .62), (0, -.56, -.62), gloss('#1277f0'), .05), box((.24, .24, .6), (.55, 0, .62), gloss('#c9d2de'), .03)]
    join_parent(o, rot=(R(8), 0, R(-24)))
def gem():
    n = 8; v = [(0, 0, -1.0)]; 
    for r, z in ((1.05, .25), (.66, .68)): v += [(r * math.cos(TAU * (i + .5) / n), r * math.sin(TAU * (i + .5) / n), z) for i in range(n)]
    f = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for i in range(n): a, b = 1 + i, 1 + (i + 1) % n; f += [(a, b, 9 + i), (b, 9 + (i + 1) % n, 9 + i)]
    f.append(tuple(range(9, 17))); o = mesh(v, f, mat('#18b8ff', rough=.03, coat=1, metal=.25, noise='#7be0ff', nscale=1.2), False); fixn(o); o.rotation_euler = (R(12), 0, R(10))


SPEC = dict(sp_h=rocket_h, sp_v=rocket_v, sp_b=bomb, sp_r=discoball, stone2=stone2, stone1=stone1, ice1=ice1, ice2=ice2, choco=choco, chest=chest, boss=boss, honey1=honey1, honey2=honey2, crate=crate, acorn=acorn)
ICON = {k: globals()[k] for k in 'coin heart star crown bolt flame shield gift trophy medal hammer shuffle clock fish bulb cart clipboard tree people wheel castle calendar honeyjar target dice boom sparkle hand house gem basket'.split()}
FLAT = {'stone2', 'stone1', 'ice1', 'ice2', 'choco', 'honey1', 'honey2', 'crate'}
if __name__ == '__main__':
    out = sys.argv[1]; A = {**SPEC, **ICON}
    for k in sys.argv[2:] or A:
        reset(ortho=3.6, res=448, key=.8, samples=48, elev=0 if k in FLAT else 12)
        try: A[k](); render(f'{out}/{k}.png')
        except Exception as e: import traceback; print('FAIL', k); traceback.print_exc()
