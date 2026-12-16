"""Castle (3 fortress tiers, 2 frames), map props/hazards, mythic sigil, elemental AoE / stun VFX."""
import math, json, os
from common import *

CW, CH = 72, 68
C = dict(outline=(9, 6, 8), s0=(26, 17, 20), s1=(48, 36, 42), s2=(79, 57, 65), s3=(107, 79, 88), s4=(138, 108, 116),
         g0=(124, 90, 36), g1=(201, 156, 60), g2=(240, 200, 88), flame=(255, 170, 60), flame2=(255, 230, 150), gate=(14, 9, 11), iron=(70, 74, 84), iron2=(110, 114, 126))

def brick(p, x0, y0, x1, y1, base, dark, light, off=0):
    p.rect(x0, y0, x1, y1, base)
    for y in range(y0, y1 + 1):
        if (y - y0) % 4 == 3: p.line(x0, y, x1, y, dark)
    for r, y in enumerate(range(y0, y1 + 1, 4)):
        for x in range(x0 + (off + r * 3) % 6, x1 + 1, 6): p.line(x, y, x, min(y + 2, y1), dark)
    p.line(x0, y0, x1, y0, light)

def box(p, x0, y0, w, hf, dp, top, face, dark, light, gold=None):
    fy = y0 + dp; brick(p, x0, fy, x0 + w - 1, fy + hf - 1, face, dark, light)
    p.rect(x0, y0, x0 + w - 1, fy - 1, top); p.line(x0, y0, x0 + w - 1, y0, light); p.line(x0, fy - 1, x0 + w - 1, fy - 1, dark)
    for (a, b, c2, d2) in ((x0, y0, x0 + w - 1, y0), (x0, fy + hf - 1, x0 + w - 1, fy + hf - 1), (x0, y0, x0, fy + hf - 1), (x0 + w - 1, y0, x0 + w - 1, fy + hf - 1)): p.line(a, b, c2, d2, C['outline'])
    if gold: p.line(x0 + 1, fy, x0 + w - 2, fy, gold[1]); p.line(x0 + 1, fy + hf - 2, x0 + w - 2, fy + hf - 2, gold[0])

def merlons(p, x0, y, w, col):
    for x in range(x0, x0 + w, 4): p.rect(x, y - 2, min(x + 1, x0 + w - 1), y, col); p.set(x, y - 2, C['outline'])

def slit(p, x, y, f, tier):
    """glowing, torch-lit arrow slit"""
    p.rect(x, y, x + 1, y + 4, C['gate'])
    g = C['flame2'] if (f == 0 or tier >= 3) else C['flame']
    p.set(x, y + 2, g); p.set(x + 1, y + 2, C['flame']); p.set(x, y + 1, lit(C['flame'], 0.7)); p.set(x + 1, y + 3, lit(C['flame'], 0.6))

def crack(p, x, y, n, seed):
    for i in range(n):
        dx = 1 if hsh(i, seed, 3) > .5 else -1
        p.set(x, y + i, C['s0']); p.set(x + dx * (i % 2), y + i, C['s0'])

def pad(p, cx, cy, gold):
    p.ell(cx, cy, 6, 2, C['s0']); p.ell(cx, cy, 5, 1, C['s2'])
    for x in range(cx - 5, cx + 5): p.set(x, cy + 2 if False else cy, C['g1'] if gold else C['s4']) if abs(x - cx) == 5 else None

def banner(p, x, y, col, f, ln=9):
    p.rect(x, y, x + 3, y + ln, col); p.line(x - 1, y - 1, x + 4, y - 1, C['g1'])
    sh = 1 if f else 0
    p.set(x + 1 + sh, y + ln + 1, col); p.set(x + 2 + sh, y + ln + 1, col); p.set(x + sh, y + ln, lit(col, 0.7)); p.set(x + 3, y + 3, C['g2'])

def castle(tier, f):
    p = P(CW, CH); gold = tier >= 2; G = (C['g0'], C['g2']) if gold else None; t = tier - 1
    p.ell(36, 58, 35, 8, (0, 0, 0), 90)
    for bx in (3, 55):
        box(p, bx, 8 - t * 3, 14, 14 + t * 3, 6, C['s3'], C['s2'], C['s1'], C['s3'], G); merlons(p, bx, 9 - t * 3, 14, C['s3'])
        slit(p, bx + 6, 18 - t * 3, f, tier)
    p.rect(10, 22, 61, 40, C['s3']); p.rect(14, 25, 57, 37, C['s1'])
    for x in range(16, 56, 6): p.line(x, 26, x, 36, C['s0'])
    p.line(14, 25, 57, 25, C['s0'])
    kx, kw = 24, 24; ky = 4 - t * 3; kh = 22 + t * 3
    box(p, kx, ky, kw, kh, 8, C['g1'] if tier >= 3 else C['s4'], C['s2'], C['s1'], C['s3'], G); merlons(p, kx, ky + 1, kw, C['s4'])
    for wx in (kx + 5, kx + 16): slit(p, wx, ky + 13, f, tier)
    if tier >= 2: banner(p, kx + 10, ky + 9, (130, 26, 44), f, 8)
    if tier >= 3:
        p.poly([(kx + 12, ky - 11), (kx + 3, ky + 1), (kx + 21, ky + 1)], C['g1']); p.line(kx + 12, ky - 11, kx + 12, ky - 1, C['g2']); p.line(kx + 12, ky - 11, kx + 12, ky - 14, C['g2']); p.set(kx + 12, ky - 15, C['flame2'] if f == 0 else C['flame'])
        p.line(kx + 4, ky + 1, kx + 20, ky + 1, C['outline'])
    fw = 40; box(p, 6, fw - 6, 60, 18, 6, C['s3'], C['s2'], C['s1'], C['s3'], G); merlons(p, 6, fw - 5, 60, C['s3'])
    # gatehouse with iron portcullis
    gx0, gx1, gy0 = 29, 42, fw + 6
    p.rect(gx0, gy0 + 2, gx1, fw + 17, C['gate']); p.ell(36, gy0 + 3, 7, 4, C['gate']); p.rect(gx0 - 1, gy0 + 2, gx0 - 1, fw + 17, C['g1'] if gold else C['s4']); p.rect(gx1 + 1, gy0 + 2, gx1 + 1, fw + 17, C['g1'] if gold else C['s4'])
    if tier >= 2:
        for x in range(gx0 + 1, gx1, 3): p.line(x, gy0 + 1, x, fw + 16, C['iron2'] if x % 2 else C['iron'])
        for y in range(gy0 + 3, fw + 17, 4): p.line(gx0, y, gx1, y, C['iron'])
    else:
        for x in range(gx0 + 2, gx1, 4): p.line(x, gy0 + 1, x, fw + 16, C['s1'])
    p.line(gx0 - 1, gy0 + 1, gx1 + 1, gy0 + 1, C['s4'])
    for tx in (26, 45):
        p.line(tx, fw + 9, tx, fw + 11, C['g0']); p.set(tx, fw + 8, C['flame2'] if f == 0 else C['flame']); p.set(tx, fw + 7, C['flame'] if f == 0 else C['flame2']); p.set(tx + (1 if f else -1), fw + 7, lit(C['flame'], 0.7))
    for bx in (1, 57):
        ty = 28 - t * 3; box(p, bx, ty, 14, 22 + t * 3, 6, C['s4'], C['s3'], C['s1'], C['s4'], G); merlons(p, bx, ty + 1, 14, C['s4'])
        slit(p, bx + 6, ty + 14, f, tier); slit(p, bx + 6, ty + 22, f, tier) if tier >= 2 else None
        if tier >= 2: banner(p, bx + 5, ty + 8, (130, 26, 44) if bx == 1 else (36, 52, 120), f, 4 + t)
    # cracked masonry: heavy on tier 1, patched later
    for i, (x, y) in enumerate(((12, 41), (23, 45), (49, 44), (60, 43), (8, 33), (63, 35))):
        if tier == 1 or (tier == 2 and i % 2 == 0): crack(p, x, y, 4 + i % 3, i)
    bt = 8 - t * 3; ft = 28 - t * 3
    socks = [[10, bt + 3], [62, bt + 3], [8, ft + 3], [64, ft + 3], [17, 31], [55, 31], [kx + 12, ky + 6 + (1 if tier == 3 else 0)]]
    shade(p, 0.1, 0.12, 0.04, tier); 
    # lit pads under soldiers (drawn after shading so they stay bright)
    for (x, y) in socks: pad(p, x, y, gold)
    return p, socks

def props():
    P_ = []
    def decor(m):
        p = P(16, 16)
        if m == 0:
            for (x, y) in ((4, 11), (9, 12), (11, 8)): p.rect(x, y, x + 1, y + 3, (216, 208, 176)); p.set(x, y - 1, (255, 190, 80)); p.set(x, y - 2, (255, 230, 150))
            p.ell(8, 14, 6, 1, (30, 18, 20))
        elif m == 1: p.poly([(2, 14), (14, 14), (12, 6), (5, 7)], (150, 110, 48)); p.line(5, 7, 12, 6, (210, 170, 80)); p.rect(6, 10, 9, 12, (16, 10, 6))
        elif m == 2:
            for (x, y, r) in ((5, 11, 3), (10, 12, 2), (8, 8, 2)): p.disc(x, y, r, (200, 210, 190))
            p.set(4, 10, (20, 30, 30)); p.set(6, 10, (20, 30, 30)); p.line(11, 11, 14, 8, (200, 210, 190))
        elif m == 3: p.rect(5, 4, 10, 14, (70, 58, 60)); p.disc(7, 4, 3, (84, 70, 72)); p.line(4, 14, 11, 14, (40, 32, 34)); p.set(7, 4, (255, 130, 60)); p.set(8, 8, (255, 130, 60))
        elif m == 4:
            for i in range(5): p.disc(3 + i * 2, 11 + (i % 2) * 2, 2, (120, 124, 136)); p.set(3 + i * 2, 10 + (i % 2) * 2, (170, 174, 186))
        else:
            for (x, y, r) in ((6, 12, 4), (11, 13, 3), (9, 9, 3)): p.disc(x, y, r, (212, 166, 48)); p.set(x - 1, y - 1, (255, 240, 160))
        shade(p, .2, .3, .06, m); outline(p, (14, 8, 12)); return p
    def hazard(m, f):
        p = P(20, 24)
        if m == 0:   # sarcophagus (lid slides open on frame 1)
            p.rect(3, 12, 16, 22, (84, 72, 80)); p.rect(4, 13, 15, 21, (110, 98, 106)); p.rect(3, 10 - (2 if f else 0), 16, 13, (64, 54, 62)); p.line(10, 14, 10, 20, (60, 50, 56)); p.line(7, 16, 13, 16, (60, 50, 56))
            if f: p.rect(5, 13, 14, 14, (10, 8, 10)); p.set(8, 13, (125, 255, 122)); p.set(12, 13, (125, 255, 122))
        elif m == 1:   # bell on a stand (swing)
            p.rect(2, 20, 17, 23, (74, 56, 40)); p.rect(3, 2, 4, 21, (74, 56, 40)); p.rect(15, 2, 16, 21, (74, 56, 40)); p.rect(3, 2, 16, 3, (96, 74, 52))
            o = 2 if f else 0; p.poly([(7 + o, 6), (12 + o, 6), (15 + o, 17), (4 + o, 17)], (184, 136, 58)); p.rect(4 + o, 17, 15 + o, 18, (230, 190, 90)); p.set(9 + o, 20, (110, 80, 30))
        elif m == 2:   # drain grate with rising water
            p.ell(10, 18, 8, 3, (20, 40, 46)); p.ell(10, 18, 6, 2, (40, 90, 96)); p.line(5, 18, 15, 18, (150, 210, 214))
            if f: p.ell(10, 18, 3, 1, (170, 230, 234))
            p.rect(7, 8, 12, 17, (120, 124, 120)); p.disc(9, 7, 3, (160, 164, 158))
        elif m == 3:   # ash vent
            p.ell(10, 20, 6, 3, (50, 40, 42)); p.ell(10, 20, 3, 1, (10, 6, 8)); s = 4 if f else 0
            for (x, y, r) in ((10, 15 - s, 3), (8, 11 - s, 2), (12, 9 - s, 3), (10, 5 - s, 2)): p.disc(x, y, r, (110, 98, 98)); 
            p.set(10, 19, (255, 120, 50))
        elif m == 4:   # armoured pillar (f0 sealed, f1 cracked open)
            p.rect(5, 2, 14, 22, (96, 100, 112)); p.rect(4, 2, 15, 4, (130, 134, 146)); p.rect(4, 20, 15, 22, (130, 134, 146))
            for y in (7, 12, 17): p.line(5, y, 14, y, (60, 64, 74))
            if f: p.line(10, 4, 8, 12, (12, 12, 16)); p.line(8, 12, 12, 20, (12, 12, 16)); p.set(9, 8, (255, 210, 90)); p.set(10, 15, (255, 210, 90))
            else: p.set(9, 12, (232, 200, 96)); p.set(10, 12, (232, 200, 96))
        else:           # idol chest (greedy)
            p.rect(3, 12, 16, 22, (122, 74, 34)); p.rect(3, 14, 16, 14, (216, 168, 56)); p.rect(9, 12, 10, 22, (216, 168, 56)); p.rect(3, 8, 16, 12, (138, 90, 42)); p.rect(3, 10, 16, 10, (216, 168, 56))
            p.set(9, 17, (255, 255, 200) if f else (216, 168, 56)); p.set(10, 16, (255, 255, 200) if f else (216, 168, 56))
        shade(p, .2, .3, .06, m + 5); outline(p, (14, 8, 12)); return p
    names = ['crypt', 'belfry', 'ossuary', 'nave', 'reliquary', 'vault']
    for m, n in enumerate(names):
        save_png(decor(m), f'props/{n}_decor.png'); reg(f'pd{m}', f'props/{n}_decor.png', 16, 16, 1)
        save_png(strip([hazard(m, 0), hazard(m, 1)]), f'props/{n}_hazard.png'); reg(f'ph{m}', f'props/{n}_hazard.png', 20, 24, 2)

def sigil():
    fr = []
    for f in range(3):
        p = P(16, 16); c = (8, 8)
        p.poly([(8, 1), (14, 8), (8, 15), (2, 8)], (110, 40, 150)); p.poly([(8, 3), (12, 8), (8, 13), (4, 8)], (190, 90, 255)); p.poly([(8, 5), (10, 8), (8, 11), (6, 8)], (250, 200, 255))
        p.set(8, 8, (255, 255, 255)); sp = [(2, 2), (13, 3), (13, 13), (2, 13)][f % 4]; p.set(*sp, (255, 230, 255)); p.set(sp[0] + (1 if sp[0] < 8 else -1), sp[1], (200, 120, 255))
        shade(p, .15, .2, .03, 70 + f); outline(p, (20, 6, 30)); fr.append(p)
    save_png(strip(fr), 'props/sigil.png'); reg('sigil', 'props/sigil.png', 16, 16, 3)
    save_png(fr[0], 'ui/sigil.png')

ELC = {'light': (255, 240, 170), 'fire': (255, 120, 50), 'dark': (176, 110, 255), 'tree': (92, 207, 106), 'rock': (201, 184, 154)}
def vfx():
    for el, col in ELC.items():
        fr = []
        for t in range(5):
            p = P(48, 48); r = 5 + t * 4; a = 255 - t * 40
            for ang in range(0, 360, 4):
                x = 24 + math.cos(math.radians(ang)) * r; y = 24 + math.sin(math.radians(ang)) * r
                p.set(round(x), round(y), col, a)
                if el == 'light' and ang % 24 == 0:
                    for k in range(1, 5): p.set(round(24 + math.cos(math.radians(ang)) * (r + k)), round(24 + math.sin(math.radians(ang)) * (r + k)), (255, 255, 230), a)
                elif el == 'fire' and ang % 16 == 0:
                    for k in range(1, 4): p.set(round(24 + math.cos(math.radians(ang)) * (r - k)), round(24 + math.sin(math.radians(ang)) * (r - k) - k), (255, 190 - k * 30, 60), a)
                elif el == 'dark' and ang % 20 == 0:
                    p.set(round(24 + math.cos(math.radians(ang + t * 12)) * (r - 3)), round(24 + math.sin(math.radians(ang + t * 12)) * (r - 3)), (230, 170, 255), a)
                elif el == 'tree' and ang % 30 == 0:
                    for k in range(1, 4): p.set(round(24 + math.cos(math.radians(ang)) * (r + k)), round(24 + math.sin(math.radians(ang)) * (r + k)), (150, 255, 130), a)
                elif el == 'rock' and ang % 36 == 0:
                    p.rect(round(x) - 1, round(y) - 2, round(x), round(y), (240, 226, 184), a)
            fr.append(p)
        save_png(strip(fr), f'vfx/aoe_{el}.png'); reg(f'aoe_{el}', f'vfx/aoe_{el}.png', 48, 48, 5)
    fr = []
    for t in range(4):   # mythic stun zone: thorn field
        p = P(64, 64)
        for ang in range(0, 360, 6):
            for rr in (28, 29):
                p.set(round(32 + math.cos(math.radians(ang)) * rr), round(32 + math.sin(math.radians(ang)) * rr), (92, 207, 106), 220)
            if ang % 24 == (t * 6) % 24:
                for k in range(0, 7): p.set(round(32 + math.cos(math.radians(ang)) * (28 - k)), round(32 + math.sin(math.radians(ang)) * (28 - k)), (150, 255, 130), 230 - k * 25)
        fr.append(p)
    save_png(strip(fr), 'vfx/stun_zone.png'); reg('stun_zone', 'vfx/stun_zone.png', 64, 64, 4)
    fr = []
    for t in range(3):
        p = P(16, 8)
        for i in range(3):
            a = (t * 2 + i * 2.1); x = 8 + round(math.cos(a) * 5); y = 4 + round(math.sin(a) * 1.5); p.set(x, y, (255, 240, 120)); p.set(x + 1, y, (255, 200, 60))
        fr.append(p)
    save_png(strip(fr), 'vfx/stun_stars.png'); reg('stun_stars', 'vfx/stun_stars.png', 16, 8, 3)

def run():
    data = {}
    for tier in (1, 2, 3):
        fr = []; socks = None
        for f in range(2): c, socks = castle(tier, f); outline(c, C['outline']); fr.append(c)
        save_png(strip(fr), f'castle/castle_{tier}.png'); reg(f'castle{tier}', f'castle/castle_{tier}.png', CW, CH, 2); data[tier] = socks
    props(); sigil(); vfx()
    with open(os.path.join(ROOT, 'src', 'castle_data.js'), 'w') as fh:
        fh.write('/* GENERATED by tools/gen/world.py */\nwindow.OB=window.OB||{};\nOB.CASTLE={w:%d,h:%d,gate:[36,58],sockets:%s};\n' % (CW, CH, json.dumps(data)))
    print('world ok')

if __name__ == '__main__':
    run()
