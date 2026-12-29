"""Meyve modelleri. Kullanım: python fruits.py <çıktı> [ad...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
R = math.radians
STEM = dict(color='#6b7a2a', noise='#5a3a1c', nscale=6, rough=.5)


def cherry():
    m = mat('#c00218', noise='#96000f', nscale=1.3, rough=.16, coat=1, sss=.12, sssr=(1, .1, .1), bump=.05, bscale=60)
    prof = [(0.001, -.93), (.3, -.9), (.7, -.62), (.93, -.05), (.88, .45), (.6, .76), (.28, .78), (.08, .66), (.001, .62)]
    for x, y, z, s, r in ((-.72, 0, -.42, .92, -.12), (.76, -.3, -.62, .86, .16)):
        o = lathe(prof, m); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = (R(16), r, 0)
    g = mat(**STEM)
    sweep([(-.70, -.02, .12), (-.6, 0, .5), (-.2, .02, .9), (.25, .05, 1.12)], [.06, .055, .055, .085], g)
    sweep([(.72, -.32, -.08), (.7, -.2, .4), (.5, -.05, .85), (.25, .05, 1.12)], [.06, .055, .055, .085], g)
    ball(.12, (.25, .05, 1.13), g, (1.2, 1, .8), 3)
    leaf((.25, 0, 1.12), 1.1, .66, (R(66), R(8), R(-80)))


def lemon():
    m = mat('#ffcf0a', noise='#ffe23c', nscale=2, rough=.34, coat=.35, sss=.2, sssr=(1, .7, .1), bump=.35, bscale=16, voronoi=True)
    o = lathe([(.001, -1.36), (.13, -1.33), (.2, -1.2), (.42, -1.03), (.78, -.62), (.93, 0), (.78, .62), (.42, 1.0), (.22, 1.12), (.15, 1.2), (.001, 1.22)], m)
    o.rotation_euler = (R(-8), R(38), 0); o.location = (0, 0, -.1)
    d = Euler(o.rotation_euler).to_matrix() @ Vector((0, 0, 1.18)); d += o.location
    g = mat(**STEM); ball(.1, d, g, (1, 1, .7), 3)
    leaf(d, 1.1, .6, (R(52), R(-10), R(62))); 


def blueberry():
    m = mat('#163cb4', noise='#5f8cec', nscale=1.6, rough=.42, coat=.18, sss=.08, sssr=(.2, .3, 1), bump=.06, bscale=50, nlo=.35, nhi=.72)
    k = mat('#16265e', rough=.6)
    for x, y, z, s, rx, ry in ((-.62, .1, -.42, .74, 62, -20), (.66, .05, -.45, .72, 66, 26), (.02, -.1, .56, .80, 50, 4)):
        fl = []
        o = lathe([(.001, -.95), (.5, -.85), (.95, -.25), (.98, .2), (.72, .68), (.42, .84), (.33, .82), (.27, .72), (.001, .68)], m); fl.append(o)
        for i in range(5):
            a = TAU * i / 5
            p = mesh([(.0, -.17, 0), (.0, .17, 0), (.26, .1, .10), (.26, -.1, .10), (.40, 0, .17)], [(0, 1, 2, 3), (3, 2, 4)], m, True)
            mod(p, 'SOLIDIFY', thickness=.05); mod(p, 'SUBSURF', levels=2, render_levels=2)
            p.location = (.24 * math.cos(a), .24 * math.sin(a), .80); p.rotation_euler = (0, 0, a); fl.append(p)
        fl.append(ball(.25, (0, 0, .73), k, (1, 1, .22), 3))
        join_parent(fl, (x, y, z), (R(rx), R(ry), 0), s)
    leaf((-.35, .3, 1.0), .95, .55, (R(58), R(0), R(58)))


def apple():
    m = mat('#58b010', noise='#a4dc2c', nscale=1.6, stretch=(1.6, 1.6, .35), rough=.18, coat=1, sss=.12, sssr=(.5, 1, .1), bump=.04, bscale=50)
    fl = lambda a, t: 1 + .035 * math.cos(5 * a) * (1 - t) ** 2 * 1.4
    o = lathe([(.001, -.80), (.18, -.86), (.42, -.98), (.68, -.9), (.95, -.45), (1.10, .12), (1.02, .6), (.72, .88), (.38, .86), (.14, .66), (.001, .52)], m, flute=fl)
    o.rotation_euler = (R(14), 0, 0); o.location = (0, 0, -.18)
    g = mat('#5b3a1a', noise='#7a5a2a', nscale=8, rough=.6)
    sweep([(0, -.12, .36), (.03, -.12, .75), (.16, -.12, 1.18)], [.055, .05, .085], g)
    leaf((.06, -.14, .82), 1.15, .62, (R(66), R(6), R(-64)), '#2f8f1e', '#7fd23a')


def grape():
    m = mat('#5f12a0', noise='#8a35cf', nscale=1.4, rough=.16, coat=.9, sss=.35, sssr=(.8, .2, 1), bump=.02)
    rows = [(.78, 5, .0), (.42, 6, .05), (.04, 5, .0), (-.34, 4, .0), (-.70, 3, .0), (-1.02, 1, 0)]
    rnd = random.Random(4)
    for z, n, _ in rows:
        w = {5: .80, 6: .88, 4: .60, 3: .38, 1: 0}[n]
        for y in (0, .35):
            for i in range(n):
                x = 0 if n == 1 else (i / (n - 1) * 2 - 1) * w
                yy = -.55 * math.sqrt(max(0, 1 - (x / 1.05) ** 2)) * (.55 + .45 * (n / 6)) + y * 1.6
                ball(.275 + rnd.uniform(-.015, .02), (x + rnd.uniform(-.03, .03), yy, z + rnd.uniform(-.05, .05)), m, (1, 1, 1.08), 4)
    g = mat(**STEM); sweep([(0, 0, .9), (.03, 0, 1.15), (.2, 0, 1.42)], [.06, .06, .08], g)
    sweep([(-.32, -.02, 1.42), (0, 0, 1.3), (.42, .02, 1.45)], [.04, .05, .04], g)
    leaf((.02, -.05, 1.24), 1.0, .85, (R(60), R(0), R(-66))); leaf((0, -.05, 1.22), .8, .66, (R(56), 0, R(70)))


def citrus_tex(N=768, seg=10, col=('#ff8a08', '#ffb23a'), pith='#fff0cf', rind='#ff9210'):
    yy, xx = np.mgrid[0:N, 0:N]; x = xx / N * 2 - 1; y = yy / N * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x)
    rng = np.random.default_rng(3); C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    u = (a / TAU * seg) % 1; d = np.minimum(u, 1 - u) / seg * TAU * r           # zar mesafesi
    f = np.zeros_like(r)                                                       # özsu keseleri
    for k in range(1, 7): f += np.sin(a * (38 * k + 7) + rng.uniform(0, 6) + 3 * np.sin(r * (5 + k)) + r * 4) / k
    f = (f - f.min()) / (f.max() - f.min()); rad = np.clip((r - .1) / .75, 0, 1)
    c0, c1 = C(col[0]), C(col[1]); base = c0 + (c1 - c0) * np.clip(f * .8 + (1 - rad) * .25, 0, 1)[..., None]
    sm = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((v - e0) / (e1 - e0), 0, 1))
    flesh = sm(.012, .035, d) * (1 - sm(.80, .84, r)) * sm(.07, .12, r)
    img = C(pith) + (base - C(pith)) * flesh[..., None]
    img = img + (C(rind) - img) * sm(.91, .945, r)[..., None]
    h = .35 + .5 * flesh * (.7 + .3 * f) + .1 * sm(.9, .95, r)
    return img, np.repeat(h[..., None], 3, 2)


def cutdisc(texs, R0=1.15, back=.75, rindmat=None, facemat=None):
    """Yarım meyve: kameraya bakan kesik yüz + arkada kubbe."""
    n = 128; v = [(0, 0, 0)]; uv = [(.5, .5)]; f = []
    for j in range(1, 25):
        for i in range(n):
            a = TAU * i / n; r = j / 24; v.append((r * R0 * math.cos(a), 0, r * R0 * math.sin(a))); uv.append((.5 + r * .5 * math.cos(a), .5 + r * .5 * math.sin(a)))
    for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
    for j in range(23):
        for i in range(n):
            a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    o = mesh(v, f, facemat, uvs=uv); fixn(o); o.location = (0, -.03, 0)
    prof = [(R0, 0)] + [(R0 * math.cos(t) + .018 * math.sin(t * 2), back * R0 * math.sin(t)) for t in np.linspace(.08, math.pi / 2 - .01, 14)] + [(.001, back * R0)]
    b = lathe(prof, rindmat); b.rotation_euler = (R(-90), 0, 0)
    t = torus(R0 - .025, .03, (0, 0, 0), rindmat, (R(90), 0, 0))
    return [o, b, t]


def orange():
    im, h = citrus_tex()
    face = mat(rough=.14, coat=.8, sss=.25, sssr=(1, .5, .1), img=image(im), bimg=image(h, 'h'), bstr=.55)
    rind = mat('#ff8412', noise='#ff9d2a', nscale=3, rough=.35, coat=.3, sss=.1, bump=.35, bscale=16, voronoi=True)
    o = cutdisc(None, 1.18, .8, rind, face)
    join_parent(o, (0, 0, -.05), (R(-4), 0, R(24)))
    leaf((.45, .45, .98), 1.0, .56, (R(64), R(0), R(-58)))


def watermelon():
    N = 768; yy, xx = np.mgrid[0:N, 0:N]; x = xx / N * 2 - 1; y = yy / N; r = np.hypot(x, y)
    rng = np.random.default_rng(1); C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    g = rng.normal(size=(48, 48)); from PIL import Image
    g = np.asarray(Image.fromarray(((g - g.min()) / np.ptp(g) * 255).astype('uint8')).resize((N, N), 3)) / 255.
    sm = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1)
    img = C('#ff2f45') + (C('#ff6a6e') - C('#ff2f45')) * np.clip((g - .35) * 1.6, 0, 1)[..., None]
    for c, a, b in (('#ff9a92', .74, .80), ('#f6ffd8', .80, .845), ('#bfe88a', .87, .92), ('#1f8a2c', .925, .95)): img = img + (C(c) - img) * sm(a, b, r)[..., None]
    face = mat(rough=.2, coat=.6, sss=.3, sssr=(1, .2, .2), img=image(img), bimg=image(np.repeat(g[..., None], 3, 2), 'h'), bstr=.4)
    # yarım daire dilim: yüz (y=0 üstte), kalınlık d
    R0, d, n = 1.35, .62, 96; v = []; uv = []; f = []
    for side in (0, 1):
        yb = -d / 2 if side == 0 else d / 2
        for j in range(0, 25):
            for i in range(n + 1):
                a = math.pi * i / n; q = j / 24; X = q * R0 * math.cos(a); Z = -q * R0 * math.sin(a)
                v.append((X, yb, Z)); uv.append((.5 + X / R0 / 2, 1 + Z / R0))
    m1 = n + 1
    for s in (0, 1):
        o0 = s * 25 * m1
        for j in range(24):
            for i in range(n): a = o0 + j * m1 + i; f.append((a, a + 1, a + m1 + 1, a + m1))
    top = [j * m1 + n for j in range(24, 0, -1)] + [j * m1 for j in range(0, 25)]
    o1 = 25 * m1
    o = mesh(v, f, face, uvs=uv); fixn(o)
    tm = mat('#ff3a4c', noise='#ff7a78', nscale=5, rough=.22, coat=.6, sss=.25, sssr=(1, .2, .2), bump=.25, bscale=14)
    tp = box((2 * R0 * .82, d - .03, .06), (0, 0, -.025), tm, .02)
    tw = [box((.13 * R0, d - .03, .058), (sg * R0 * .865, 0, -.025), mat('#f0ffd0', rough=.25, coat=.5), .012) for sg in (-1, 1)]
    S = 512; sy, sx = np.mgrid[0:S, 0:S]; w = np.sin(sx / S * TAU * 9 + 1.6 * np.sin(sy / S * 16) + .7 * np.sin(sy / S * 41 + sx / S * 30))
    st = C('#3fb544') + (C('#0f5a22') - C('#3fb544')) * np.clip(w * 1.6, 0, 1)[..., None]
    rind = mat(rough=.18, coat=.9, img=image(st)); v = []; uv = []; f = []
    prof = [(R0 - .05, -d / 2 - .012), (R0 + .02, -d / 2 + .02), (R0 + .06, -d / 4), (R0 + .075, 0), (R0 + .06, d / 4), (R0 + .02, d / 2 - .02), (R0 - .05, d / 2 + .012)]
    for i in range(n + 1):
        a = math.pi * i / n
        for k, (r_, yv) in enumerate(prof): v.append((r_ * math.cos(a), yv, -r_ * math.sin(a))); uv.append((i / n, k / 6 * .5))
    for i in range(n):
        for k in range(6): a = i * 7 + k; f.append((a, a + 7, a + 8, a + 1))
    ri = mesh(v, f, rind, uvs=uv); fixn(ri)
    sd = mat('#1c0d08', rough=.12, coat=1); objs = [o, ri, tp] + tw
    for rr_, aa in ((.42, 60), (.42, 120), (.80, 32), (.78, 68), (.80, 108), (.80, 148), (.40, 90)):
        a = R(aa); s = ball(.085, (rr_ * R0 * math.cos(a), -d / 2 - .005, -rr_ * R0 * math.sin(a) + (.12 if aa == 90 else 0)), sd, (.62, .4, 1.1), 3); s.rotation_euler = (0, a + math.pi / 2, 0); objs.append(s)
    join_parent(objs, (0, 0, .42), (R(6), R(-20), R(26)))


def banana():
    objs = []
    N = 512; yy, xx = np.mgrid[0:N, 0:64]
    for k, (rot, y, sc) in enumerate(((16, .26, .94), (-4, -.02, 1.0), (-24, -.3, 1.0))):
        P = [(-.98, 0, 1.02), (-1.02, 0, .55), (-.86, 0, -.08), (-.38, 0, -.62), (.28, 0, -.84), (.92, 0, -.72), (1.1, 0, -.62)]
        m = mat('#ffcb12', noise='#ffe04a', nscale=1.5, rough=.36, coat=.2, sss=.15, sssr=(1, .7, .1), bump=.05, bscale=20)
        b = sweep(P, [.10, .13, .31, .37, .33, .15, .07], m, n=40, seg=90, shape=lambda a: 1 + .045 * math.cos(5 * a) + .015 * math.cos(10 * a))
        t = ball(.085, (1.12, 0, -.61), mat('#4a3216', rough=.7), (1, 1, 1), 3)
        for o in (b, t): o.location = Vector(o.location) + Vector((.98, 0, -1.02))
        e = join_parent([b, t], (-.98, y * .55, 1.02), (0, R(rot * .75), R(k * 9 - 9)), sc); objs.append(e)
    s = sweep([(-.98, 0, .92), (-1.0, 0, 1.2), (-.92, 0, 1.46)], [.22, .15, .17], mat('#b8a02a', noise='#7a6420', nscale=5, rough=.5)); objs.append(s)
    c = ball(.155, (-.915, 0, 1.47), mat('#5a4420', rough=.8), (1, 1, .3), 3); objs.append(c)
    join_parent(objs, (.1, 0, -.1), (0, R(14), 0))


ALL = dict(fr0=cherry, fr1=lemon, fr2=blueberry, fr3=apple, fr4=grape, fr5=orange, fr6=watermelon, fr7=banana)
if __name__ == '__main__':
    out = sys.argv[1]
    for k in sys.argv[2:] or ALL:
        reset(ortho=4.4, res=512, key=.85); ALL[k](); render(f'{out}/{k}.png')
