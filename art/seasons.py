"""Sezon temaları: Noel (c), Cadılar Bayramı (h), Sevgililer (v)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import fruits as F
snow = lambda: mat('#f4f9ff', rough=.55, sss=.4, sssr=(.6, .8, 1), bump=.3, bscale=30)
def pic(fn, N=768):
    yy, xx = np.mgrid[0:N, 0:N]; return image(fn(xx / N * 2 - 1, 1 - yy / N * 2))
C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def mixp(*cw):
    r = C(cw[0])
    for c, w in cw[1:]: r = r + (C(c) - r) * np.clip(w, 0, 1)[..., None]
    return r
def disc(img, r=1.0, d=.34, rim=None, loc=(0, 0, 0)):
    m = mat(rough=.12, coat=1, sss=.12, img=img); n = 96; v = []; uv = []; f = []; K = 14
    for j in range(K + 1):
        t = j / K * math.pi / 2; q = math.sin(t)
        for i in range(n): a = TAU * i / n; v.append((r * q * math.cos(a), -d * math.cos(t) ** .8 * .9 - .02, r * q * math.sin(a))); uv.append((.5 + q * .5 * math.cos(a), .5 + q * .5 * math.sin(a)))
    for j in range(K):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    o = mesh(v, f, m, uvs=uv); fixn(o); o2 = o.copy(); bpy.context.scene.collection.objects.link(o2); o2.scale = (1, -1, 1); return join_parent([o, o2], loc)
def lolli(c1, c2, stick='#ffffff', loc=(0, 0, .32), arms=5):
    im = pic(lambda x, y: mixp(c1, (c2, (np.sin(arms * np.arctan2(y, x) + 9 * np.hypot(x, y) ** .8) * 6) + .5)))
    disc(im, .98, .34, loc=loc); cyl(.085, 1.5, (0, 0, -.95), gloss(stick), .02)
def bow(c, loc, s=1):
    g = gloss(c); o = []
    for k in (-1, 1): o += [puffy([(0, 0), (k * .3, .3), (k * .62, .28), (k * .66, 0), (k * .55, -.24), (k * .28, -.2)], .22, .1, g, smooth_pts=True, res=60), puffy([(0, 0), (k * .1, -.3), (k * .34, -.62), (k * .5, -.5), (k * .2, -.1)], .12, .05, g, res=60)]
    o.append(ball(.14, (0, -.08, 0), g, sub=4)); join_parent(o, loc, scale=s)
def wrapped(c1, c2, tw):
    im = pic(lambda x, y: mixp(c1, (c2, np.sin(6 * np.arctan2(y, x) + 5 * np.hypot(x, y)) * 6 + .5))); m = mat(rough=.14, coat=1, img=im, sss=.1)
    d = disc(im, .72, .62); t = gloss(tw); o = [d]
    for s in (-1, 1):
        v = []; f = []; n = 72; K = 10
        for j in range(K + 1):
            q = j / K
            for i in range(n): a = TAU * i / n; r = .12 + .50 * q ** .8 * (1 + .16 * math.cos(9 * a)); v.append((s * (.62 + .62 * q + .05 * q * math.cos(9 * a)), r * .55 * math.cos(a), r * math.sin(a)))
        for j in range(K):
            for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
        k = mesh(v, f, t); fixn(k); mod(k, 'SOLIDIFY', thickness=.03); o.append(k)
    join_parent(o, rot=(0, R(-28), 0))


# ---- Noel ----
def c0():
    a = mat('#d40a20', rough=.14, coat=1, sss=.1); fl = lambda a_, t: 1 + .035 * math.cos(5 * a_) * (1 - t) ** 2 * 1.4
    pr = [(.001, -.80), (.18, -.86), (.42, -.98), (.68, -.9), (.95, -.45), (1.10, .12), (1.02, .6), (.72, .88), (.38, .86), (.14, .66), (.001, .52)]
    o = lathe(pr, a, flute=fl); o.location = (0, 0, -.18); o.rotation_euler = (R(14), 0, 0)
    s = lathe([(.001, .60), (.14, .74), (.38, .95), (.76, .98), (1.03, .78), (1.13, .55), (1.09, .48), (.98, .55)], snow(), n=160, flute=lambda a_, t: 1 if t < .5 else 1 + .0 * t); s.location = (0, 0, -.18); s.rotation_euler = (R(14), 0, 0)
    for v in s.data.vertices:
        a_ = math.atan2(v.co.y, v.co.x)
        if v.co.z < .80: v.co.z -= (.80 - v.co.z) * (.35 + .55 * math.sin(a_ * 6 + 1))
    sweep([(0, -.12, .36), (.03, -.12, .75), (.16, -.12, 1.18)], [.055, .05, .085], mat('#5b3a1a', rough=.6)); leaf((.06, -.14, .85), 1.1, .6, (R(66), R(6), R(-64)))
def c1(): lolli('#ffffff', '#e8102e'); bow('#19a34a', (0, -.2, -.72), .7)
def c2():
    P = [(0, 1.2), (.36, 1.08), (.46, .74), (.3, .46), (.62, .42), (1.0, .46), (1.08, .2), (.92, 0), (.46, -.06), (.46, -.36), (.68, -.86), (.62, -1.12), (.34, -1.16), (.12, -.86), (0, -.62)]
    P += [(-x, y) for x, y in P[-2:0:-1]]; puffy(P, .42, .16, mat('#b8641e', noise='#cf7c30', nscale=6, rough=.55, bump=.35, bscale=26), smooth_pts=True)
    w = gloss('#ffffff'); k = gloss('#2a1206'); zig = lambda p, q, n: [(p[0] + (q[0] - p[0]) * i / n, -.24, p[1] + (q[1] - p[1]) * i / n + (.05 if i % 2 else -.05)) for i in range(n + 1)]
    for a, b in (((.78, .40), (.80, .02)), ((-.80, .40), (-.78, .02)), ((.32, -.92), (.64, -.84)), ((-.64, -.84), (-.32, -.92))): sweep(zig(a, b, 5), [.04] * 6, w, 10)
    for s in (-1, 1): ball(.07, (s * .15, -.25, .84), k, sub=3); ball(.06, (s * .27, -.22, .66), gloss('#ff6a7a'), (1, .4, 1), 3)
    sweep([(-.17, -.25, .66), (0, -.26, .58), (.17, -.25, .66)], [.03] * 3, w, 10)
    for z, c in ((.24, '#e8102e'), (-.06, '#19a34a'), (-.36, '#e8102e')): ball(.1, (0, -.24, z), gloss(c), (1, .6, 1), 4)
def c3():
    m = mat('#1f8a30', noise='#2fae42', nscale=2, rough=.2, coat=.9)
    for a in (28, 152, -90):
        L = 1.25; P = []
        for i in range(9): t = i / 8; w = .46 * math.sin(math.pi * min(1, t * .92 + .06)) + (.13 if i % 2 else -.05); P.append((t * L, w))
        P = [(0, 0)] + P[1:-1] + [(L + .05, 0)] + [(x, -y) for x, y in P[-2:0:-1]]
        o = puffy(P, .2, .09, m, res=100); o.rotation_euler = (0, -R(a), 0); o.location = (0, .12, 0)
        d = Vector((math.cos(R(a)), 0, math.sin(R(a)))); sweep([d * .1 + Vector((0, 0, 0)), d * .6 + Vector((0, -.0, 0)), d * 1.15 + Vector((0, .02, 0))], [.04, .035, .015], mat('#7fd23a', rough=.3), 10)
    for x, z in ((-.24, .1), (.26, .14), (.02, -.26)): ball(.33, (x, -.34, z), mat('#d6081e', rough=.12, coat=1, sss=.1), sub=5); ball(.045, (x, -.67, z - .02), mat('#2a1206', rough=.6), sub=3)
def c4():
    ball(1.02, (0, 0, -.12), mat('#ff7f0e', rough=.34, coat=.4, sss=.12, bump=.4, bscale=15, voronoi=True), (1, 1, .95), 6)
    s = ball(1.06, (0, 0, -.10), snow(), (1, 1, .96), 6)
    import bmesh
    b = bmesh.new(); b.from_mesh(s.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < .46 + .12 * math.sin(6 * math.atan2(v.co.y, v.co.x))], context='VERTS'); b.to_mesh(s.data); b.free(); mod(s, 'SOLIDIFY', thickness=.09, offset=-1); mod(s, 'SMOOTH', factor=.5, iterations=5)
    cyl(.07, .25, (0, 0, .98), mat('#5b3a1a', rough=.6)); leaf((0, -.02, .96), .95, .55, (R(64), 0, R(-62))); leaf((0, -.02, .96), .8, .48, (R(64), 0, R(64)))
def c5():
    m = mat('#12692a', noise='#2a9a3c', nscale=5, rough=.55, bump=.5, bscale=16); cyl(.17, .5, (0, 0, -1.15), mat('#6b3a16', rough=.7), .02)
    for z, r, h in ((-.62, 1.0, .85), (-.12, .78, .75), (.36, .55, .68)):
        o = lathe([(.001, 0), (r * .8, .0), (r, .04), (r * .9, .14), (r * .5, h * .58), (.12, h), (.001, h + .04)], m, n=140, flute=lambda a, t: 1 + .07 * math.cos(10 * a) * (1 - t)); o.location = (0, 0, z)
        t = lathe([(r * .88, .12), (r * 1.0, .03), (r * .98, -.03), (r * .85, .02)], snow(), n=140, flute=lambda a, t: 1 + .07 * math.cos(10 * a)); t.location = (0, 0, z)
        for i in range(7): a = TAU * (i + z * 1.7) / 7; ball(.10, (r * .82 * math.cos(a), r * .82 * math.sin(a), z + .22), gloss(['#e8102e', '#ffb71a', '#1f7bff'][i % 3]), sub=4)
    puffy(round_poly(star_pts(5, .33, .16), .03), .2, .07, gold(), (0, 0, 1.12))
def c6():
    im = pic(lambda x, y: mixp('#1450e0', ('#ffd36a', np.where(np.abs(y - .1 * np.sin(x * 14)) < .05, 1, 0)), ('#ffd36a', np.where(np.abs(np.abs(y) - .34) < .035, 1, 0)), ('#ffffff', np.where(np.hypot((x * 6 + 12.5) % 1 - .5, (np.abs(y) - .2) * 6) < .22, 1, 0))))
    disc(im, 1.0, 1.0, loc=(0, 0, -.18)); cyl(.2, .22, (0, 0, .88), gold(), .04); torus(.13, .035, (0, 0, 1.12), gold(), (R(90), 0, 0))
def c7(): wrapped('#8a2be2', '#d9a8ff', '#a24ff0')


# ---- Cadılar Bayramı ----
def h0():
    lathe([(.001, -.72), (.4, -.86), (.85, -.7), (1.12, -.12), (1.02, .42), (.6, .72), (.2, .62), (.001, .56)], mat('#ff7a0a', noise='#ff9422', nscale=2, rough=.3, coat=.6, sss=.1), n=192, flute=lambda a, t: 1 - .10 * abs(math.sin(a * 5)) ** 6 - .02)
    sweep([(0, 0, .5), (.03, 0, .85), (.25, 0, 1.15)], [.16, .11, .13], mat('#5d7a1e', noise='#3f5a12', nscale=6, rough=.6), shape=lambda a: 1 + .12 * math.cos(6 * a)); y = mat('#ffd42a', emit=2.2)
    for s in (-1, 1): puffy([(s * .18, .02), (s * .62, .1), (s * .42, .44)], .5, .03, y, (0, -.88, 0), res=60)
    puffy([(-.09, -.12), (.09, -.12), (0, .04)], .5, .03, y, (0, -.95, 0), res=50); puffy([(-.68, -.16), (-.42, -.3), (-.3, -.2), (-.16, -.34), (.16, -.34), (.3, -.2), (.42, -.3), (.68, -.16), (.42, -.56), (.2, -.62), (.12, -.5), (-.12, -.5), (-.2, -.62), (-.42, -.56)], .5, .03, y, (0, -.86, 0), res=90)
def h1():
    im = pic(lambda x, y: mixp('#ffd21a', ('#ff7a0a', (y + .32) * 30), ('#ffffff', (y - .38) * 30))); P = [tuple(p) for p in round_poly([(0, 1.25), (1.0, -.95), (-1.0, -.95)], .55, 14)]
    o = puffy(P, .8, .34, mat(rough=.2, coat=.9, sss=.2, img=im)); u = o.data.uv_layers.new(name='UVMap')
    for lp in o.data.loops: c = o.data.vertices[lp.vertex_index].co; u.data[lp.index].uv = (c.x / 2.6 + .5, c.z / 2.6 + .5)
def h2():
    lathe([(.001, -1.0), (.55, -.99), (.92, -.6), (.92, -.2), (.62, .2), (.27, .42), (.25, .78), (.34, .84), (.34, .92), (.001, .92)], mat('#1d5cff', noise='#26b4ff', nscale=1.5, rough=.05, coat=1, sss=.4, sssr=(.2, .5, 1))); cyl(.23, .36, (0, 0, 1.06), mat('#b07a42', rough=.8, bump=.5, bscale=20), .04)
    puffy(round_poly(star_pts(5, .4, .2), .04), .12, .04, gold(), (0, -.90, -.38)); torus(.3, .05, (0, 0, .48), gold()); [ball(r, (x, -.86, z), mat('#bfe6ff', rough=.05, coat=1), sub=3) for x, z, r in ((-.5, -.1, .07), (.48, -.2, .05), (-.55, -.65, .05))]
def eyes(y, z, dx=.28, r=.2, look=0):
    for s in (-1, 1): ball(r, (s * dx, y, z), gloss('#ffffff'), (1, .5, 1.1), 4); ball(r * .52, (s * dx + look, y - r * .42, z - .01), gloss('#10131c'), (1, .5, 1.1), 4); ball(r * .16, (s * dx + look - .04, y - r * .66, z + .05), mat('#ffffff', emit=2), sub=3)
def h3():
    m = mat('#3fbf1e', noise='#6fe03a', nscale=1.5, rough=.12, coat=1, sss=.3, sssr=(.3, 1, .2)); lathe([(1.1, -1.0), (1.12, -.85), (.95, -.5), (.88, .1), (.74, .65), (.42, .95), (.001, 1.02)], m, flute=lambda a, t: 1 + .10 * math.cos(7 * a) * (1 - t) ** 3)
    eyes(-.80, .22, .3, .24); k = gloss('#12330a')
    for s in (-1, 1): sweep([(s * .62, -.72, .62), (s * .32, -.84, .52), (s * .12, -.86, .40)], [.05, .08, .04], k)
    sweep([(-.36, -.90, -.22), (0, -.96, -.34), (.36, -.90, -.22)], [.03, .06, .03], k); [puffy([(-.07, 0), (.07, 0), (0, -.17)], .08, .02, gloss('#ffffff'), (x, -.95, -.26), res=30) for x in (-.18, .18)]
def h4():
    m = mat('#7a2be0', rough=.2, coat=.9, sss=.15); ball(.78, (0, 0, 0), m, (1, .9, 1.02), 5); w = mat('#5313a8', rough=.3, coat=.6)
    for s in (-1, 1): puffy([(s * .5, .35), (s * 1.0, .85), (s * 1.5, .75), (s * 1.42, .1), (s * 1.18, -.2), (s * 1.0, .0), (s * .82, -.38), (s * .6, -.1)], .14, .06, w, (0, .15, 0)); puffy([(s * .2, .55), (s * .62, .5), (s * .56, 1.15)], .25, .1, m, res=60)
    eyes(-.62, .12, .27, .22); sweep([(-.2, -.70, -.24), (0, -.74, -.31), (.2, -.70, -.24)], [.02, .04, .02], gloss('#1c0636')); [puffy([(-.05, 0), (.05, 0), (0, -.14)], .07, .02, gloss('#ffffff'), (x, -.73, -.28), res=30) for x in (-.11, .11)]
def h5():
    m = mat('#ff7a0a', noise='#e85f00', nscale=3, rough=.55, bump=.3, bscale=24); o = []
    o.append(lathe([(.001, -.10), (1.15, -.10), (1.3, -.04), (1.28, .05), (.8, .09), (.62, .2), (.5, .55), (.001, .55)], m)); o.append(sweep([(0, 0, .3), (0, 0, .75), (.12, 0, 1.2), (.45, 0, 1.5)], [.58, .40, .2, .04], m)); o.append(cyl(.65, .26, (0, 0, .24), mat('#5313a8', rough=.4), .03))
    for x, w, z, h in ((0, .42, .4, .07), (0, .42, .08, .07)): o.append(box((w, .1, h), (0, -.68, z), gold(), .02))
    for x in (-.18, .18): o.append(box((.07, .1, .38), (x, -.68, .24), gold(), .02))
    join_parent(o, (0, 0, -.6), (R(12), 0, R(-10)))
def h6():
    m = mat('#ff5fa2', rough=.14, coat=1, sss=.3, sssr=(1, .3, .5)); ball(.92, (0, 0, .05), m, (1, .85, .98), 5)
    for s in (-1, 1): ball(.24, (s * .46, -.1, -.85), m, (1.1, 1.2, .8), 4); ball(.22, (s * .95, -.2, -.1), m, (.8, .8, 1.2), 4); sweep([(s * .3, 0, .8), (s * .42, 0, 1.15)], [.05, .04], m); ball(.13, (s * .43, 0, 1.2), gloss('#ffd21a'), sub=4); ball(.13, (s * .52, -.68, -.12), mat('#ff2f7a', rough=.4), (1, .3, .7), 4)
    eyes(-.72, .22, .3, .22); ball(.2, (0, -.74, -.2), gloss('#7a0a34'), (1.1, .4, .9), 4); ball(.12, (0, -.80, -.28), gloss('#ff7a9a'), (1.1, .4, .6), 4)
def h7():
    m = mat('#eef2ff', rough=.4, coat=.5, sss=.4, sssr=(.7, .8, 1)); lathe([(1.02, -1.0), (.98, -.6), (.84, 0), (.74, .55), (.46, .98), (.001, 1.12)], m, n=160, flute=lambda a, t: 1 + .12 * math.cos(8 * a) * max(0, 1 - t * 1.4) ** 1.5)
    for s in (-1, 1): sweep([(s * .62, -.2, .15), (s * 1.02, -.35, .2), (s * 1.18, -.4, .5)], [.24, .2, .12], m); ball(.12, (s * 1.18, -.4, .5), m, sub=3); ball(.15, (s * .26, -.72, .42), gloss('#1a1c2c'), (1, .5, 1.35), 4); ball(.1, (s * .46, -.72, .12), mat('#ff9ab8', rough=.5), (1.2, .3, .7), 4)
    ball(.17, (0, -.78, .02), gloss('#1a1c2c'), (1, .5, 1.3), 4)


# ---- Sevgililer ----
def v0():
    o = lathe([(.001, -1.12), (.16, -1.06), (.55, -.6), (.92, .05), (.98, .48), (.72, .82), (.3, .86), (.001, .8)], mat('#e00d22', noise='#f5263a', nscale=2, rough=.16, coat=1, sss=.2, sssr=(1, .2, .1))); sd = mat('#ffd76a', rough=.35, coat=.5); P = [(-.88, .29), (-.58, .55), (-.24, .79), (.10, .94), (.45, .985)]
    for j, (z, r) in enumerate(P):
        n = int(5 + r * 9)
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n
            if math.sin(a) < .3: s = ball(.06, (r * .99 * math.cos(a), r * .99 * math.sin(a), z), sd, (.62, .62, 1.15), 3)
    for i in range(7): leaf((0, 0, .84), .82, .42, (R(6), 0, TAU * i / 7 + .2), curl=.5)
    sweep([(0, 0, .8), (.05, 0, 1.1), (.2, 0, 1.3)], [.06, .05, .07], mat(**F.STEM))
def v1(): lolli('#ff8ab8', '#ffffff', arms=3); bow('#e8102e', (0, -.2, -.72), .7)
def v2():
    puffy(heart_pts(1.12), .7, .28, mat('#54260f', rough=.18, coat=.9)); p = gloss('#ff7fb0')
    for k in range(5):
        x0 = -.78 + k * .39; sweep([(x0 - .1, -.36 + abs(x0) * .05, .62 - abs(k - 2) * .02), (x0 + .06, -.40, .1), (x0 + .16, -.36, -.42 + abs(k - 1.6) * .3)], [.055] * 3, p, 12)
def v3():
    m = mat('#d00d4a', noise='#f0306a', nscale=2, rough=.18, coat=1, sss=.35, sssr=(1, .2, .3)); rnd = random.Random(2)
    for j in range(8):
        z = .72 - j * .25; r = .86 * math.sqrt(max(.02, 1 - ((j + .2) / 8) ** 2.3)); n = max(1, int(TAU * r / .36))
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n
            if math.sin(a) < .4: ball(.215, (r * math.cos(a) * .9, r * math.sin(a) * .9, z), m, sub=4)
    ball(.8, (0, 0, .1), m, (.95, .95, .95), 4)
    for i in range(6): leaf((0, 0, .82), .85, .42, (R(8), 0, TAU * i / 6), curl=.4)
    sweep([(0, 0, .8), (.03, 0, 1.2)], [.06, .07], mat(**F.STEM))
def v4():
    m = mat('#c00218', rough=.14, coat=1, sss=.12)
    for x, y, z, r in ((-.62, 0, -.42, -.12), (.62, -.25, -.58, .16)): o = puffy(heart_pts(.72), .8, .32, m, (x, y, z), (R(6), r, 0))
    g = mat(**F.STEM); sweep([(-.60, 0, -.02), (-.45, 0, .5), (.1, .05, 1.1)], [.05, .04, .07], g); sweep([(.60, -.22, -.18), (.5, -.15, .5), (.1, .05, 1.1)], [.05, .04, .07], g); leaf((.1, 0, 1.08), 1.05, .6, (R(62), R(8), R(-74)))
def v5():
    lathe([(.52, -1.1), (.55, -1.08), (.82, -.2), (.80, -.16), (.001, -.16)], mat('#ff8a3a', rough=.5), n=192, flute=lambda a, t: 1 + .045 * math.cos(24 * a)); c = mat('#ff9ac4', rough=.35, coat=.5, sss=.3, sssr=(1, .4, .5))
    P = [Vector((math.cos(t) * r, math.sin(t) * r, z)) for t, r, z in [(TAU * 3.2 * i / 40, .66 * (1 - i / 40) ** .85 + .02, -.1 + 1.05 * i / 40) for i in range(41)]]; sweep(P, [.30] * 10 + [.27, .24, .2, .16, .05], c, 24, 260, shape=lambda a: 1 + .07 * math.cos(6 * a))
    puffy(heart_pts(.32), .24, .1, gloss('#e8102e'), (0, -.1, 1.15), res=60); rnd = random.Random(1)
    for i in range(16): a = rnd.uniform(-2.8, -.3); t = rnd.random(); r = .92 - .62 * t; s = sweep([(0, 0, -.06), (0, 0, .06)], [.028, .028], gloss(rnd.choice(['#ffd21a', '#1f9bff', '#ffffff', '#e8102e'])), 8, 6); s.location = (r * math.cos(a), r * math.sin(a), .02 + .8 * t); s.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
def v6():
    puffy(heart_pts(1.12), .7, .24, mat('#ffd84a', rough=.4, coat=.4, sss=.3)); puffy(heart_pts(.82), .3, .1, mat('#ff6fa5', rough=.35, coat=.5, sss=.2), (0, -.28, .0)); puffy(heart_pts(.42), .2, .07, gloss('#ffffff'), (0, -.42, .02))
def v7():
    m = mat('#d00a26', noise='#a80018', nscale=1.5, rough=.35, coat=.35, sss=.15); g = mat('#2f8f1e', rough=.4)
    for k in range(17):
        t = k / 16; a = k * 2.4; r = .08 + .62 * t; v = []; f = []; nx, ny = 14, 12; w = .55 + 1.0 * (1 - t) * .3
        for j in range(ny + 1):
            for i in range(nx + 1):
                u = (i / nx * 2 - 1); h = j / ny; ang = a + u * w; rr_ = r * (.35 + .65 * h ** .6) + .13 * t * max(0, h - .75) * 4 * (1 - .3 * abs(u)); v.append((rr_ * math.cos(ang), rr_ * math.sin(ang), (.98 - .42 * t) * h * (1 - .18 * u * u)))
        for j in range(ny):
            for i in range(nx): q = j * (nx + 1) + i; f.append((q, q + 1, q + nx + 2, q + nx + 1))
        p = mesh(v, f, m); mod(p, 'SOLIDIFY', thickness=.035); p.rotation_euler = (R(38), 0, 0); p.location = (0, .1, -.05)
    sweep([(0, .1, 0), (.02, .1, -.6), (-.05, .1, -1.35)], [.09, .06, .06], g); leaf((0, .05, -.6), .85, .5, (R(70), 0, R(-70))); leaf((0, .05, -.75), .8, .48, (R(70), 0, R(72)))


ALL = {k + str(i): globals()[k + str(i)] for k in 'chv' for i in range(8)}
if __name__ == '__main__':
    out = sys.argv[1]
    for k in sys.argv[2:] or ALL:
        reset(ortho=3.8, res=448, key=.8, samples=48, elev=12)
        try: ALL[k](); render(f'{out}/{k}.png')
        except Exception: import traceback; print('FAIL', k); traceback.print_exc()
