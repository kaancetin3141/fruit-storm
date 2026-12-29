"""Ham renderlar → oyun varlıkları (webp). build.py <ham klasör> <public klasörü>"""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from post import post
raw, pub = sys.argv[1:3]
SPEC = 'sp_h sp_v sp_b sp_r stone2 stone1 ice1 ice2 choco chest boss honey1 honey2 crate acorn'.split()
ICON = 'coin heart star crown bolt flame shield gift trophy medal hammer shuffle clock fish bulb cart clipboard tree people wheel castle calendar honeyjar target dice boom sparkle hand house gem basket'.split()
def out(k, dst, size=256, **kw):
    post(f'{raw}/{k}.png', '/tmp/_b.png', size, **kw); im = Image.open('/tmp/_b.png')
    if k.startswith('ice'):                      # orta bölge: saydam buz camı, meyve görünür kalır
        a = np.asarray(im).astype(float); g = Image.new('L', im.size, 0); ImageDraw.Draw(g).rounded_rectangle((16, 16, 240, 240), 40, fill=255)
        g = np.asarray(g.filter(ImageFilter.GaussianBlur(3))) / 255 * (.30 if k == 'ice1' else .46)
        yy, xx = np.mgrid[0:256, 0:256]; st = np.clip(1 - np.abs(((xx + yy) % 128) - 40) / 13, 0, 1) * .35 * (xx + yy > 150) * (xx + yy < 330)
        ga = np.clip(g + st * (g > .1), 0, 1); fa = a[..., 3] / 255 * .93; o = fa + ga * (1 - fa)
        col = np.array([205, 238, 255.]); rgb = (a[..., :3] * fa[..., None] + col * (ga * (1 - fa))[..., None]) / np.maximum(o, 1e-3)[..., None]
        im = Image.fromarray(np.dstack([rgb, o * 255]).clip(0, 255).astype('uint8'))
    if k.startswith('honey'):
        im.putalpha(im.getchannel('A').point(lambda v: int(v * .88)))
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst, 'WEBP', quality=90, method=6)
for k in SPEC: out(k, f'{pub}/assets/sp/{k}.webp', fill=1.0 if k[:3] in ('sto', 'ice', 'cho', 'hon', 'cra') else .97)
for k in ICON: out(k, f'{pub}/assets/ic/{k}.webp', 128)
for t, p in (('default', 'fr'), ('christmas', 'c'), ('halloween', 'h'), ('valentine', 'v')):
    for i in range(8): out(f'{p}{i}', f'{pub}/themes/{t}/fr{i}.webp', fill=.98)
