"""Gothic UI 9-slice frames, torch/citadel loading art, and the Roguesidian app icon (web, iOS, Android adaptive)."""
import math
from common import *
from PIL import Image

OB = [(10, 6, 14), (20, 12, 24)]
def stone_panel():
    p = P(24, 24)
    for y in range(24):
        for x in range(24):
            n = hsh(x, y, 5); b = 26 + int(n * 10)
            p.set(x, y, (b + 6, b, b + 8))
    for (x0, y0, x1, y1, c) in ((0, 0, 23, 0, (8, 4, 8)), (0, 23, 23, 23, (8, 4, 8)), (0, 0, 0, 23, (8, 4, 8)), (23, 0, 23, 23, (8, 4, 8))): p.line(x0, y0, x1, y1, c)
    # brass rim + inner stone bevel
    for (x0, y0, x1, y1) in ((1, 1, 22, 1), (1, 22, 22, 22), (1, 1, 1, 22), (22, 1, 22, 22)): p.line(x0, y0, x1, y1, (150, 112, 44))
    for (x0, y0, x1, y1) in ((2, 2, 21, 2), (2, 2, 2, 21)): p.line(x0, y0, x1, y1, (214, 172, 78))
    for (x0, y0, x1, y1) in ((2, 21, 21, 21), (21, 2, 21, 21)): p.line(x0, y0, x1, y1, (86, 62, 26))
    for (x0, y0, x1, y1) in ((3, 3, 20, 3), (3, 3, 3, 20)): p.line(x0, y0, x1, y1, (52, 42, 56))
    for (x0, y0, x1, y1) in ((3, 20, 20, 20), (20, 3, 20, 20)): p.line(x0, y0, x1, y1, (14, 8, 16))
    for (cx, cy) in ((4, 4), (19, 4), (4, 19), (19, 19)):   # corner rivets
        p.rect(cx - 1, cy - 1, cx + 1, cy + 1, (184, 142, 58)); p.set(cx - 1, cy - 1, (255, 232, 150)); p.set(cx + 1, cy + 1, (96, 66, 22))
    for x in range(10, 14): p.set(x, 1, (255, 224, 140))
    # inner fill darker so text reads
    for y in range(6, 18):
        for x in range(6, 18): p.set(x, y, (20 + int(hsh(x, y, 2) * 5), 14, 22))
    return p
def brass_btn():
    p = P(16, 16)
    p.rect(0, 0, 15, 15, (10, 6, 10)); p.rect(1, 1, 14, 14, (122, 88, 34)); p.rect(2, 2, 13, 13, (60, 44, 24))
    p.line(1, 1, 14, 1, (232, 190, 92)); p.line(1, 1, 1, 14, (200, 156, 66)); p.line(1, 14, 14, 14, (70, 48, 16)); p.line(14, 1, 14, 14, (70, 48, 16))
    for y in range(3, 13):
        for x in range(3, 13): p.set(x, y, (46 + int(hsh(x, y, 3) * 6), 30, 30))
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)): p.set(x, y, (255, 232, 150))
    return p
def banner():
    p = P(32, 24)
    p.rect(0, 0, 31, 3, (92, 66, 28)); p.line(0, 0, 31, 0, (222, 180, 80)); p.line(0, 3, 31, 3, (50, 34, 12))
    for y in range(4, 24):
        for x in range(0, 32):
            rag = 17 + int(hsh(x // 2, 3, 4) * 6)
            if y >= rag: continue
            n = hsh(x, y, 8); p.set(x, y, (92 + int(n * 14), 20 + int(n * 6), 34 + int(n * 8)))
    for y in range(4, 22): p.set(0, y, (60, 12, 22)); p.set(31, y, (60, 12, 22))
    return p

def torch(f):
    p = P(12, 22)
    p.rect(5, 10, 6, 21, (84, 56, 28)); p.rect(3, 8, 8, 10, (130, 96, 40)); p.line(3, 8, 8, 8, (220, 180, 80))
    h = (8, 9, 7)[f]; p.ell(5, 6, 3 + (f == 2), h // 2 + 1, (255, 120, 30)); p.ell(5, 6, 2, h // 2, (255, 190, 70)); p.ell(5, 7, 1, 2, (255, 245, 180))
    if f != 1: p.set(2 + f, 1 + f, (255, 160, 60)); p.set(8, 2, (255, 200, 90))
    outline(p, (20, 8, 4)); return p

def loading_castle():
    p = P(128, 72)
    for y in range(72):
        for x in range(128): p.set(x, y, (16, 8, 22) if y < 50 else (8, 4, 12))
    for (x, y) in ((10, 6), (30, 14), (60, 4), (96, 10), (116, 20), (84, 24), (44, 28), (20, 30)): p.set(x, y, (200, 190, 230))
    p.disc(104, 14, 7, (232, 220, 190)); p.disc(106, 13, 6, (16, 8, 22))
    sil = (6, 3, 9)
    p.poly([(0, 58), (20, 46), (44, 54), (70, 42), (100, 52), (128, 44), (128, 72), (0, 72)], (10, 5, 14))
    for (x, w, h) in ((38, 14, 26), (76, 14, 26)): p.rect(x, 54 - h, x + w, 58, sil); [p.rect(x + k, 54 - h - 3, x + k + 2, 54 - h, sil) for k in range(0, w, 5)]
    p.rect(48, 22, 76, 58, sil); [p.rect(48 + k, 18, 50 + k, 22, sil) for k in range(0, 28, 6)]
    p.poly([(52, 22), (62, 6), (72, 22)], sil); p.line(62, 6, 62, 0, sil)
    p.rect(30, 44, 98, 58, sil); [p.rect(30 + k, 41, 32 + k, 44, sil) for k in range(0, 70, 6)]
    for (x, y) in ((43, 36), (45, 36), (81, 36), (83, 36), (58, 30), (66, 30), (56, 48), (70, 48), (36, 50), (92, 50)): p.rect(x, y, x, y + 2, (255, 170, 60))
    p.rect(60, 50, 66, 58, (255, 150, 50)); p.rect(61, 52, 65, 58, (255, 210, 110))
    p.ell(64, 70, 54, 5, (8, 4, 12))
    return p

def sieg_icon(layer):
    """64x64 Roguesidian icon art. layer: 'all' (bg+art) | 'art' (transparent bg: fortress + ring)"""
    p = P(64, 64)
    if layer in ('all', 'bg'):
        for y in range(64):
            for x in range(64):
                d = math.hypot(x - 32, y - 36) / 46; n = hsh(x // 2, y // 2, 9)
                b = max(0, 1 - d); p.set(x, y, (int(8 + 16 * b + n * 5), int(4 + 8 * b + n * 3), int(14 + 26 * b + n * 7)))
        for i in range(10):
            a = i * 0.7; p.line(32, 36, round(32 + math.cos(a) * 46), round(36 + math.sin(a) * 46), (22, 14, 36))
        if layer == 'bg': return p
    gold = [(120, 82, 24), (210, 160, 54), (255, 224, 120)]
    def ring(front):
        for a in range(0, 360, 2):
            s = math.sin(math.radians(a))
            if (s >= 0) != front: continue
            x = 32 + math.cos(math.radians(a)) * 28; y = 49 + s * 8
            for (c, r) in ((gold[0], 2), (gold[1], 1)): p.rect(round(x), round(y) - (1 if r == 2 else 0), round(x) + 1, round(y) + (1 if r == 2 else 0), c)
            p.set(round(x), round(y), gold[2])
    glow = P(64, 64)
    for a in range(0, 360, 2):
        glow.ell(round(32 + math.cos(math.radians(a)) * 28), round(49 + math.sin(math.radians(a)) * 8), 3, 3, (255, 190, 70), 40)
    if layer == 'all' or layer == 'art': p.paste(glow, 0, 0)
    ring(False)
    ob = [(26, 20, 40), (44, 34, 64), (66, 52, 92), (92, 76, 124)]
    def tower(x, top, w):
        p.rect(x, top, x + w, 52, ob[1]); p.rect(x, top, x + 1, 52, ob[2]); p.rect(x + w - 1, top, x + w, 52, ob[0])
        for k in range(0, w + 1, 4): p.rect(x + k, top - 3, x + k + 1, top, ob[2]); p.set(x + k, top - 3, ob[3])
        p.line(x, top, x + w, top, ob[3])
    tower(10, 24, 12); tower(42, 24, 12)
    p.rect(18, 30, 46, 52, ob[1]); [p.rect(18 + k, 27, 19 + k, 30, ob[2]) for k in range(0, 28, 4)]; p.line(18, 30, 46, 30, ob[3])
    p.rect(24, 12, 40, 52, ob[1]); p.rect(24, 12, 26, 52, ob[2]); p.rect(38, 12, 40, 52, ob[0]); [p.rect(24 + k, 9, 25 + k, 12, ob[2]) for k in range(0, 16, 4)]; p.line(24, 12, 40, 12, ob[3])
    p.poly([(32, 0), (23, 12), (41, 12)], ob[2]); p.line(32, 0, 32, 12, ob[3]); p.set(32, 0, (255, 200, 90))
    for (x, y) in ((15, 32), (15, 40), (48, 32), (48, 40), (30, 20), (33, 20), (30, 30), (33, 30)):
        p.rect(x, y, x + 1, y + 4, (14, 8, 12)); p.rect(x, y + 1, x + 1, y + 3, (255, 176, 60)); p.set(x, y + 2, (255, 240, 170))
    p.ell(32, 52, 5, 4, (10, 6, 10)); p.rect(27, 48, 37, 52, (10, 6, 10)); [p.line(x, 47, x, 52, (110, 114, 126)) for x in (29, 32, 35)]
    for tx in (24, 41): p.rect(tx, 44, tx, 47, (130, 90, 40)); p.set(tx, 43, (255, 240, 150)); p.set(tx, 42, (255, 160, 50))
    p.line(10, 52, 54, 52, (10, 6, 10))
    ring(True)
    outline(p, (6, 3, 9))
    return p

def icons():
    full = sieg_icon('all'); art = sieg_icon('art')
    big = full.im.resize((512, 512), Image.NEAREST)
    def sz(im, n): return im.resize((n, n), Image.NEAREST if n >= 128 else Image.BOX)
    d = os.path.join(ROOT, 'assets', 'icons'); os.makedirs(d, exist_ok=True)
    big.save(f'{d}/icon-512.png'); sz(big, 192).save(f'{d}/icon-192.png'); sz(big, 180).save(f'{d}/apple-touch-icon.png'); sz(big, 32).save(f'{d}/favicon-32.png'); sz(big, 16).save(f'{d}/favicon-16.png')
    big.save(f'{d}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    # maskable: art inside the central safe zone on the obsidian background
    mk = Image.new('RGBA', (512, 512)); bg = sieg_icon('bg').im.resize((512, 512), Image.NEAREST); mk.paste(bg, (0, 0))
    a = art.im.resize((352, 352), Image.NEAREST); mk.alpha_composite(a, (80, 76)); mk.save(f'{d}/icon-maskable-512.png')
    # Android launcher + adaptive
    base = os.path.join(ROOT, 'resources', 'android'); dens = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
    for k, (l, fg) in dens.items():
        o = f'{base}/mipmap-{k}'; os.makedirs(o, exist_ok=True)
        ic = sz(big, l); ic.save(f'{o}/ic_launcher.png')
        m = Image.new('L', (l, l), 0); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse([0, 0, l - 1, l - 1], fill=255)
        rd = ic.copy(); rd.putalpha(m); rd.save(f'{o}/ic_launcher_round.png')
        f = Image.new('RGBA', (432, 432)); f.alpha_composite(art.im.resize((288, 288), Image.NEAREST), (72, 72))   # inside the 66% safe zone
        sz(f, fg).save(f'{o}/ic_launcher_foreground.png')
    print('icons ok')

def ui_art():
    save_png(stone_panel(), 'ui/stone_panel.png'); save_png(brass_btn(), 'ui/brass_btn.png'); save_png(banner(), 'ui/banner.png')
    save_png(strip([torch(i) for i in range(3)]), 'ui/torch.png'); save_png(loading_castle(), 'ui/loading_castle.png')

def run():
    ui_art(); icons(); print('ui ok')

if __name__ == '__main__':
    run()
