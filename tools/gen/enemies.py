"""Enemy + boss models. 6 maps x (2 unique archetypes) + shared elites (tinted per map) + carrier/mimic/corpse + 6 multi-tile bosses (48..64 px)."""
from common import *

OUT = (30, 4, 10)       # hostile outline: blood-dark, so foes never read like the warm-outlined soldiers
EYE = ['#7dff7a', '#ffa030', '#40f0e0', '#ff4030', '#ffe030', '#ff2850']
MAPS = ['crypt', 'belfry', 'ossuary', 'nave', 'reliquary', 'vault']
TINT = [(0.9, 1.0, 0.9), (1.1, 0.9, 0.7), (0.75, 0.95, 1.1), (1.1, 0.8, 0.8), (0.9, 0.9, 1.0), (1.15, 1.0, 0.65)]

def tint(p, t):
    for y in range(p.h):
        for x in range(p.w):
            c = p.px[x, y]
            if c[3]: p.px[x, y] = (min(255, int(c[0] * t[0])), min(255, int(c[1] * t[1])), min(255, int(c[2] * t[2])), c[3])

def eyes(p, pts, col, big=False):
    for (x, y) in pts:
        p.set(x, y, col)
        if big: p.set(x + 1, y, lit(col, 1.6)); p.set(x, y + 1, col)

def swarm(m, f):
    p = P(20, 20); b = -1 if f else 0; ec = hx(EYE[m]); ey = []
    if m == 0:    # crypt crawler: big skull, rib torso, forward arms
        bone = hx('#d8d0b0'); p.ell(10, 8 + b, 5, 4, bone); p.rect(7, 12 + b, 13, 12 + b, bone)
        p.rect(7, 13 + b, 13, 15, hx('#8a8470'));  [p.set(x, 14, hx('#4a4438')) for x in (8, 10, 12)]
        p.rect(4, 12 + b, 6, 13 + b, bone); p.rect(14, 12 + b, 16, 13 + b, bone)
        legs = ((7, 16, 8, 18), (12, 16, 13, 18)) if f == 0 else ((6, 16, 7, 18), (13, 16, 14, 18))
        for l in legs: p.rect(*l, hx('#8a8470'))
        p.rect(8, 9 + b, 9, 10 + b, hx('#1a1410')); p.rect(12, 9 + b, 13, 10 + b, hx('#1a1410')); ey = [(9, 10 + b), (13, 10 + b)]
    elif m == 1:  # bell imp
        br = hx('#b8883a'); p.poly([(5, 14), (15, 14), (13, 5 + b), (7, 5 + b)], br); p.rect(4, 14, 16, 15, lit(br, 1.2))
        p.rect(7, 3 + b, 13, 4 + b, lit(br, 0.8)); p.rect(9, 1 + b, 11, 2 + b, lit(br, 1.2))
        p.rect(7, 8 + b, 13, 10 + b, hx('#1a1008')); ey = [(8, 9 + b), (12, 9 + b)]
        p.rect(9, 16 + (1 if f else 0), 11, 17 + (1 if f else 0), hx('#6a4a1a')); p.rect(6, 16, 7, 18, hx('#5a4020')); p.rect(13, 16, 14, 18, hx('#5a4020'))
    elif m == 2:  # drowned wretch
        sk = hx('#4a7a78'); p.ell(10, 8 + b, 4, 4, sk); p.rect(6, 11 + b, 14, 16, hx('#35605c'))
        for x in (6, 9, 12, 14): p.rect(x, 7 + b - (x % 3), x, 4 + b, hx('#2a5a3a'))
        p.rect(3, 12 + b, 5, 16, sk); p.rect(15, 12 + b, 17, 16, sk)
        p.rect(7, 17, 8, 18 + (0 if f else 1), hx('#35605c')); p.rect(12, 17, 13, 18 + (1 if f else 0), hx('#35605c'))
        for (x, y) in ((6, 17), (14, 18), (10, 19)): p.set(x, y, hx('#60d0d0'))
        ey = [(8, 8 + b), (12, 8 + b)]
    elif m == 3:  # ash wraith
        gr = hx('#6a5a5a'); p.poly([(10, 2 + b), (15, 8), (16, 16), (13, 18 - f), (10, 16), (7, 18 - f), (4, 16), (5, 8)], gr)
        p.ell(10, 11, 3, 4, hx('#c05028')); p.ell(10, 11, 1, 2, hx('#ffb040')); ey = [(8, 7 + b), (12, 7 + b)]
        for (x, y) in ((3, 4 + b), (16, 5), (10, 0)): p.set(x, y, hx('#ff8040'))
    elif m == 4:  # clockwork scarab
        fe = hx('#7a7e88'); p.ell(10, 12 + b, 7, 4, fe); p.ell(10, 12 + b, 3, 2, hx('#3a3e48')); p.ell(10, 7 + b, 3, 3, lit(fe, 1.2))
        for x in (4, 8, 12, 16): p.rect(x, 16, x, 18 - ((x // 4 + f) % 2), hx('#4a4e58'))
        p.set(10, 12 + b, hx('#e8c860')); p.set(6, 11 + b, hx('#e8c860')); p.set(14, 11 + b, hx('#e8c860'))
        p.line(7, 4 + b, 5, 2 + b, fe); p.line(13, 4 + b, 15, 2 + b, fe); ey = [(9, 7 + b), (11, 7 + b)]
    else:         # gilded skeleton servant
        bone = hx('#e0d8b8'); gold = hx('#d8a838'); p.ell(10, 6 + b, 3, 3, bone); p.rect(6, 10 + b, 14, 15, hx('#3a2a30'))
        p.rect(6, 10 + b, 14, 10 + b, gold); p.rect(9, 11 + b, 11, 15, gold); p.rect(4, 11 + b, 5, 15, bone); p.rect(15, 11 + b, 16, 15, bone)
        p.rect(7, 16, 8, 18 + f, bone); p.rect(12, 16, 13, 18 + (1 - f), bone); p.set(10, 3 + b, gold); p.set(8, 3 + b, gold); p.set(12, 3 + b, gold)
        ey = [(9, 6 + b), (11, 6 + b)]
    shade(p, 0.22, 0.3, 0.06, m + 3); outline(p, OUT); eyes(p, ey, ec, True); return p, ey[0] if ey else (10, 8)

def brute(m, f):
    p = P(20, 20); b = -1 if f else 0; ec = hx(EYE[m]); ey = []
    if m == 0:    # bone brute + coffin lid shield
        bone = hx('#cfc6a4'); p.rect(6, 4 + b, 13, 9 + b, bone); p.rect(5, 10 + b, 14, 16, hx('#8a8470')); p.rect(2, 8 + b, 7, 17, hx('#5a3a22')); p.rect(3, 9 + b, 6, 16, hx('#7a5230'))
        p.set(4, 12 + b, hx('#c8a040')); p.rect(15, 10 + b, 17, 14 + b, bone); p.line(16, 14 + b, 18, 6 + b, hx('#a0a0a8'))
        p.rect(6, 17, 8, 18, hx('#8a8470')); p.rect(11, 17, 13, 18 + 0, hx('#8a8470')); p.rect(7, 6 + b, 8, 7 + b, hx('#1a1410')); p.rect(11, 6 + b, 12, 7 + b, hx('#1a1410')); ey = [(8, 7 + b), (12, 7 + b)]
    elif m == 1:  # bell-ringer monk with hammer
        rb = hx('#6a4a2a'); p.poly([(5, 17), (15, 17), (13, 6 + b), (7, 6 + b)], rb); p.ell(10, 5 + b, 3, 3, hx('#e0c8a0')); p.rect(7, 2 + b, 13, 3 + b, rb)
        p.rect(4, 9 + b, 5, 15, rb); p.line(16, 8 + b, 17, 17, hx('#8a7a60')); p.rect(15, 4 + b, 19, 8 + b, hx('#b8883a')); p.rect(8, 13, 12, 13, hx('#c8a040')); ey = [(9, 5 + b), (11, 5 + b)]
    elif m == 2:  # bloated drowner with ribs and anchor
        sk = hx('#6a9a96'); p.ell(10, 11 + b, 7, 6, sk); p.ell(10, 5 + b, 3, 3, hx('#7aaaa4'))
        for y in (9, 11, 13): p.line(6, y + b, 14, y + b, hx('#d8e0d0'))
        p.line(4, 10 + b, 2, 16, sk); p.line(16, 10 + b, 18, 16, sk); p.line(18, 12, 18, 18, hx('#8a8a90')); p.rect(16, 18, 19, 18, hx('#8a8a90'))
        p.rect(6, 17, 8, 18, hx('#4a7a76')); p.rect(12, 17, 14, 18, hx('#4a7a76')); ey = [(9, 5 + b), (12, 5 + b)]
    elif m == 3:  # cinder knight
        ch = hx('#3a3030'); p.rect(6, 3 + b, 13, 8 + b, ch); p.rect(5, 9 + b, 14, 16, ch); p.rect(7, 14, 8, 18, hx('#2a2222')); p.rect(11, 14, 12, 18, hx('#2a2222'))
        p.rect(7, 5 + b, 12, 5 + b, hx('#100808')); p.line(7, 11 + b, 12, 14, hx('#ff7a30')); p.line(12, 9 + b, 9, 12, hx('#ff9a40'))
        p.rect(15, 7 + b, 16, 15, hx('#a0a0a8')); p.rect(14, 6 + b, 17, 7 + b, hx('#e08040')); p.rect(2, 9 + b, 4, 14, hx('#4a3a3a')); ey = [(8, 5 + b), (11, 5 + b)]
    elif m == 4:  # iron reliquary guard + tower shield
        ir = hx('#7a7e8a'); p.rect(6, 3 + b, 13, 8 + b, ir); p.rect(5, 9 + b, 14, 16, lit(ir, 0.85)); p.rect(1, 6 + b, 6, 17, hx('#5a5e6a')); p.rect(2, 7 + b, 5, 16, hx('#8a8e9a'))
        p.set(3, 11 + b, hx('#e8c860')); p.line(14, 8 + b, 17, 3 + b, hx('#b0b0b8')); p.rect(7, 17, 8, 18, ir); p.rect(11, 17, 12, 18, ir); p.rect(7, 5 + b, 12, 6 + b, hx('#101218')); ey = [(8, 5 + b), (11, 5 + b)]
    else:         # royal gold guard + halberd
        gd = hx('#d4a030'); p.rect(6, 3 + b, 13, 8 + b, gd); p.rect(5, 9 + b, 14, 16, hx('#a87820')); p.rect(9, 9 + b, 10, 16, gd)
        p.rect(7, 1 + b, 12, 2 + b, hx('#b02030')); p.set(9, 0 + b, gd); p.set(10, 0 + b, gd); p.rect(7, 5 + b, 12, 6 + b, hx('#1a0808'))
        p.line(16, 17, 16, 1 + b, hx('#8a6a30')); p.poly([(16, 0 + b), (19, 3 + b), (16, 5 + b)], hx('#d8d8e0')); p.rect(7, 17, 8, 18, gd); p.rect(11, 17, 12, 18, gd); ey = [(8, 5 + b), (11, 5 + b)]
    shade(p, 0.2, 0.3, 0.06, m + 9); outline(p, OUT); eyes(p, ey, ec, True); return p, ey[0]

def elite_blade(m, f):
    p = P(20, 20); b = -1 if f else 0; ec = hx(EYE[m])
    ar = hx('#4a3a52'); p.rect(6, 4 + b, 12, 9 + b, ar); p.rect(5, 10 + b, 13, 15, lit(ar, 0.85)); p.rect(7, 16, 8, 18, ar); p.rect(11, 16, 12, 18 - f, ar)
    p.set(5, 2 + b, hx('#c8c8d0')); p.set(13, 2 + b, hx('#c8c8d0')); p.set(5, 3 + b, hx('#c8c8d0')); p.set(13, 3 + b, hx('#c8c8d0')); p.rect(7, 6 + b, 11, 7 + b, hx('#10080c'))
    p.line(14, 10 + b, 18, 5 + b, hx('#e0e0ea')); p.line(4, 10 + b, 1, 5 + b, hx('#e0e0ea')); p.set(18, 4 + b, hx('#ffffff')); p.set(1, 4 + b, hx('#ffffff'))
    p.rect(8, 11 + b, 10, 12 + b, hx('#b02a3a'))
    shade(p, 0.2, 0.3, 0.06, m + 21); outline(p, OUT); tint(p, TINT[m]); eyes(p, [(8, 6 + b), (10, 6 + b)], ec, True); return p, (8, 6 + b)

def elite_caster(m, f):
    p = P(20, 20); b = -1 if f else 0; ec = hx(EYE[m])
    rb = hx('#3a2a4a'); p.poly([(10, 3 + b), (15, 9), (16, 18), (4, 18), (5, 9)], rb); p.rect(8, 5 + b, 12, 9 + b, hx('#0c060c'))
    p.line(9, 12, 11, 12, hx('#b090e0')); p.line(16, 18, 16, 3 + b, hx('#6a4a2a')); p.disc(16, 2 + b, 2, hx('#c070ff')); p.set(16, 2 + b, hx('#ffffff'))
    p.rect(3, 10 + b, 5, 12 + b, hx('#e0c8a0')); p.line(7, 18, 8, 15, lit(rb, 0.7))
    shade(p, 0.2, 0.3, 0.06, m + 31); outline(p, OUT); tint(p, TINT[m]); eyes(p, [(9, 7 + b), (11, 7 + b)], ec, True); return p, (9, 7 + b)

def carrier(f):
    p = P(20, 20); b = -1 if f else 0; bone = hx('#d8d0b0')
    p.ell(8, 6 + b, 3, 3, bone); p.rect(5, 9 + b, 11, 15, hx('#6a4a30')); p.rect(6, 16, 7, 18, bone); p.rect(10, 16, 11, 18 - f, bone)
    p.ell(14, 10 + b, 4, 5, hx('#9a7a30')); p.ell(14, 10 + b, 3, 4, hx('#ffd860')); p.set(13, 9 + b, hx('#ffffff')); p.set(15, 11 + b, hx('#fff0a0')); p.rect(13, 5 + b, 15, 6 + b, hx('#6a4a1a'))
    shade(p, 0.25, 0.3, 0.06, 41); outline(p, OUT); eyes(p, [(8, 6 + b)], hx('#ffd040'), True); return p, (8, 6 + b)

def mimic(f):
    p = P(20, 20); op = 3 + 2 * f
    p.rect(2, 10, 17, 17, hx('#7a4a22')); p.rect(2, 12, 17, 12, hx('#d8a838')); p.rect(9, 10, 10, 17, hx('#d8a838'))
    p.rect(2, 4 - op // 2, 17, 9 - op // 2, hx('#8a5a2a')); p.rect(2, 7 - op // 2, 17, 7 - op // 2, hx('#d8a838'))
    p.rect(3, 9 - op // 2 + 1, 16, 10, hx('#2a0810'))
    for x in range(3, 17, 3): p.poly([(x, 10), (x + 2, 10), (x + 1, 13)], hx('#f0f0e0')); p.poly([(x, 9 - op // 2 + 1), (x + 2, 9 - op // 2 + 1), (x + 1, 11 - op // 2 + 1)], hx('#f0f0e0'))
    p.rect(8, 11, 11, 12, hx('#e0405a')); p.rect(3, 18, 5, 18, hx('#5a3a1a')); p.rect(14, 18, 16, 18, hx('#5a3a1a'))
    shade(p, 0.2, 0.3, 0.06, 43); outline(p, OUT); eyes(p, [(6, 6 - op // 2), (13, 6 - op // 2)], hx('#ff2850'), True); return p, (6, 6 - op // 2)

def corpse(m):
    p = P(20, 20); bone = hx('#cfc6a4')
    p.ell(10, 16, 7, 2, hx('#3a2a2a')); p.ell(7, 15, 2, 2, bone); p.line(9, 16, 16, 15, bone); p.line(10, 14, 14, 17, bone); p.line(8, 17, 15, 17, hx('#8a8470')); p.set(7, 15, hx(EYE[m]))
    outline(p, OUT); return p

def enemies():
    for m, nm in enumerate(MAPS):
        for key, fn in (('a', swarm), ('b', brute)):
            fr, eye = [], None
            for f in range(2): s, e = fn(m, f); fr.append(s); eye = eye or e
            save_png(strip(fr), f'enemies/{nm}_{key}.png'); reg(f'e{m}{key}', f'enemies/{nm}_{key}.png', 20, 20, 2, eye + (EYE[m],))
        for key, fn in (('blade', elite_blade), ('caster', elite_caster)):
            fr, eye = [], None
            for f in range(2): s, e = fn(m, f); fr.append(s); eye = eye or e
            save_png(strip(fr), f'enemies/{nm}_elite_{key}.png'); reg(f'e{m}_{key}', f'enemies/{nm}_elite_{key}.png', 20, 20, 2, eye + (EYE[m],))
        save_png(corpse(m), f'enemies/{nm}_corpse.png'); reg(f'corpse{m}', f'enemies/{nm}_corpse.png', 20, 20, 1)
    fr = [carrier(f) for f in range(2)]; save_png(strip([x[0] for x in fr]), 'enemies/carrier.png'); reg('carrier', 'enemies/carrier.png', 20, 20, 2, fr[0][1] + ('#ffd040',))
    fr = [mimic(f) for f in range(2)]; save_png(strip([x[0] for x in fr]), 'enemies/mimic.png'); reg('mimic', 'enemies/mimic.png', 20, 20, 2, fr[0][1] + ('#ff2850',))

# ------------------------------------------------------------------ bosses
def boss(m, f):
    S = (48, 56, 56, 64, 64, 64)[m]; p = P(S, S); b = -1 if f == 1 else 0; w = f == 2; c = S // 2; ec = hx(EYE[m]); ey = []
    if m == 0:    # ASHEN DEACON: hooded ash-priest swinging a censer, cross staff
        rb = hx('#58525c'); p.poly([(c, 4 + b), (c + 12, 14 + b), (c + 17, S - 3), (c - 17, S - 3), (c - 12, 14 + b)], rb)
        for x in range(c - 16, c + 17, 4): p.poly([(x, S - 3), (x + 2, S - 3), (x + 1, S - 1 - (x % 3))], lit(rb, 0.8))
        p.ell(c, 17 + b, 7, 7, hx('#14101a')); p.ell(c, 20 + b, 4, 4, hx('#d8d0b0')); p.rect(c - 3, 22 + b, c + 3, 24 + b, hx('#d8d0b0'))
        for x in range(c - 3, c + 4, 2): p.set(x, 23 + b, hx('#2a2420'))
        p.rect(c - 8, 30 + b, c + 8, 31 + b, hx('#a08040')); p.rect(c - 2, 28 + b, c + 2, S - 8, lit(rb, 1.3))
        ax = -4 if w else 0; p.rect(c + 14, 22 + b - (8 if w else 0), c + 16, 34, rb); p.line(c + 22, 8, c + 22, S - 4, hx('#7a5a30')); p.rect(c + 19, 12, c + 25, 14, hx('#7a5a30')); p.rect(c + 20, 6, c + 24, 8, hx('#a08040'))
        p.line(c - 15, 26 + b, c - 22, 36 + (6 if f == 1 else 0), hx('#6a6a70')); p.disc(c - 22, 40 + (6 if f == 1 else 0), 4, hx('#8a6a30')); p.disc(c - 22, 40 + (6 if f == 1 else 0), 2, hx('#ff9a40'))
        ey = [(c - 3, 17 + b), (c + 3, 17 + b)]
    elif m == 1:  # BELL KEEPER: bronze bell-golem
        br = hx('#b8883a'); p.poly([(c - 10, 8 + b), (c + 10, 8 + b), (c + 24, S - 14), (c - 24, S - 14)], br); p.ell(c, 10 + b, 10, 6, lit(br, 1.2))
        p.rect(c - 26, S - 15, c + 26, S - 11, lit(br, 1.3)); p.rect(c - 3, 1 + b, c + 3, 6 + b, hx('#6a4a1a'))
        p.rect(c - 14, 22 + b, c + 14, 32 + b, hx('#1a0a06')); p.ell(c, 41 + b, 8, 6, hx('#2a1208'))
        for x in range(c - 12, c + 13, 4): p.poly([(x, 32 + b), (x + 2, 32 + b), (x + 1, 36 + b)], hx('#e8e0c8'))
        p.disc(c, S - 8 + b, 3, hx('#6a4a1a')); p.rect(c - 34 - (6 if w else 0), 24 + b - (10 if w else 0), c - 26, 34 + b, br); p.rect(c + 26, 24 + b - (10 if w else 0), c + 34 + (6 if w else 0), 34 + b, br)
        p.rect(c - 18, S - 10, c - 10, S - 2, hx('#5a4020')); p.rect(c + 10, S - 10, c + 18, S - 2, hx('#5a4020'))
        for x in (c - 20, c + 20): p.line(x, 12 + b, x, 22 + b, hx('#6a6a70'))
        ey = [(c - 7, 26 + b), (c + 7, 26 + b)]
    elif m == 2:  # DROWNED ABBOT: bloated bone-horror, mitre, tentacle arms
        sk = hx('#6a9a96'); p.ell(c, 34 + b, 20, 18, sk); p.ell(c, 14 + b, 9, 9, hx('#7ab0aa'))
        p.poly([(c - 8, 8 + b), (c + 8, 8 + b), (c + 4, -1 + 2), (c - 4, -1 + 2)], hx('#d8c890')); p.rect(c - 9, 8 + b, c + 9, 10 + b, hx('#c8a840'))
        for y in range(26, 46, 4): p.line(c - 12, y + b, c + 12, y + b, hx('#e0e8d8')); p.line(c, 24 + b, c, 44 + b, hx('#e0e8d8'))
        for s in (-1, 1):
            for i in range(6): p.disc(c + s * (18 + i * 3 + (4 if w else 0)), 30 + b + i * 3 + (i % 2) * (2 if f == 1 else -1), 3 - i // 3, sk)
        for x in (c - 14, c - 5, c + 5, c + 14): p.line(x, 50, x + (x % 3) - 1, S - 1, hx('#3a6a66'))
        ey = [(c - 4, 14 + b), (c + 4, 14 + b), (c, 11 + b)]
    elif m == 3:  # CINDER SERAPH: burnt angel, ragged wings, ember halo
        wg = hx('#3a2a2c')
        for s in (-1, 1):
            for i in range(7):
                ax2 = c + s * (14 + i * 5 + (3 if w else 0)); p.poly([(c + s * 8, 24 + b), (ax2, 2 + i * 3 + (2 if f == 1 else 0)), (ax2 - s * 6, 10 + i * 4 + 14)], lit(wg, 0.9 + 0.1 * (i % 2)))
                p.set(ax2, 3 + i * 3, hx('#ff8030'))
        p.rect(c - 9, 20 + b, c + 9, 44 + b, hx('#2a2022')); p.rect(c - 6, 24 + b, c + 6, 36 + b, hx('#463638')); p.line(c, 26 + b, c, 40 + b, hx('#ff7a30'))
        p.line(c - 5, 28 + b, c + 5, 34 + b, hx('#ff9a40')); p.ell(c, 14 + b, 6, 6, hx('#3a2e30'))
        for a in range(0, 360, 30):
            import math; p.set(c + round(math.cos(math.radians(a)) * 10), 6 + b + round(math.sin(math.radians(a)) * 3), hx('#ffb040') if a % 60 == 0 else hx('#ff6a20'))
        p.rect(c - 8, 44 + b, c + 8, S - 3, hx('#1e1618')); p.line(c + 12, 26 + b, c + 12, 4 + b - (6 if w else 0), hx('#ffcc60')); p.rect(c + 11, 2 + b - (6 if w else 0), c + 13, 8 + b, hx('#ffe9a0'))
        p.rect(c - 14, 24 + b, c - 10, 38 + b, hx('#2a2022'))
        ey = [(c - 3, 14 + b), (c + 3, 14 + b)]
    elif m == 4:  # IRON RELIQUARY COLOSSUS: riveted iron golem w/ glowing reliquary core
        ir = hx('#6a6e7a'); p.rect(c - 16, 12 + b, c + 16, 44 + b, ir); p.rect(c - 20, 10 + b, c - 12, 22 + b, lit(ir, 1.2)); p.rect(c + 12, 10 + b, c + 20, 22 + b, lit(ir, 1.2))
        p.rect(c - 9, 2 + b, c + 9, 14 + b, lit(ir, 1.15)); p.rect(c - 7, 6 + b, c + 7, 8 + b, hx('#0c0e14')); p.rect(c - 6, 22 + b, c + 6, 36 + b, hx('#16181e'))
        p.disc(c, 29 + b, 4, hx('#e8c860')); p.disc(c, 29 + b, 2, hx('#fffbe0')); p.line(c - 6, 22 + b, c + 6, 22 + b, hx('#e8c860')); p.line(c - 6, 36 + b, c + 6, 36 + b, hx('#e8c860'))
        for x in range(c - 14, c + 15, 6):
            for y in (14, 40): p.set(x, y + b, lit(ir, 1.5))
        dy = -10 if w else 0
        p.rect(c - 30, 22 + b + dy, c - 20, 46 + b + dy, lit(ir, 0.9)); p.rect(c + 20, 22 + b + dy, c + 30, 46 + b + dy, lit(ir, 0.9))
        p.rect(c - 32, 44 + b + dy, c - 18, 54 + b + dy, lit(ir, 1.2)); p.rect(c + 18, 44 + b + dy, c + 32, 54 + b + dy, lit(ir, 1.2))
        p.rect(c - 14, 44, c - 4, S - 2, hx('#4a4e5a')); p.rect(c + 4, 44, c + 14, S - 2, hx('#4a4e5a'))
        ey = [(c - 4, 7 + b), (c + 4, 7 + b)]
    else:         # GILDED KING: skeleton king, gold plate, crown spikes, crimson cape, scepter
        gd = hx('#d4a030'); p.poly([(c - 14, 14 + b), (c + 14, 14 + b), (c + 22, S - 2), (c - 22, S - 2)], hx('#8a1828'))
        p.rect(c - 11, 18 + b, c + 11, 40 + b, gd); p.rect(c - 7, 22 + b, c + 7, 34 + b, hx('#a87820')); p.line(c, 18 + b, c, 40 + b, lit(gd, 1.4)); p.disc(c, 28 + b, 3, hx('#e0405a'))
        p.rect(c - 16, 14 + b, c - 9, 20 + b, lit(gd, 1.15)); p.rect(c + 9, 14 + b, c + 16, 20 + b, lit(gd, 1.15))
        p.ell(c, 10 + b, 6, 6, hx('#e8e0c8')); p.rect(c - 3, 14 + b, c + 3, 16 + b, hx('#e8e0c8'))
        for i, x in enumerate(range(c - 8, c + 9, 4)): p.poly([(x, 6 + b), (x + 3, 6 + b), (x + 1, -1 + (1 if i % 2 else 0))], gd)
        p.rect(c - 8, 5 + b, c + 8, 7 + b, lit(gd, 1.2))
        p.rect(c - 9, 41 + b, c + 9, 52, hx('#5a3a1a')); p.rect(c - 10, 52, c - 4, S - 2, gd); p.rect(c + 4, 52, c + 10, S - 2, gd)
        dy = -8 if w else 0; p.rect(c + 14, 22 + b + dy, c + 17, 36 + b, hx('#e8e0c8')); p.line(c + 22, 10 + dy, c + 22, 52, gd); p.disc(c + 22, 8 + dy, 4, hx('#e0405a')); p.disc(c + 22, 8 + dy, 2, hx('#ffd0d8'))
        p.rect(c - 17, 22 + b, c - 14, 38 + b, hx('#e8e0c8'))
        for (x, y) in ((c - 20, S - 4), (c + 24, S - 3), (c + 28, S - 5), (c - 26, S - 3)): p.disc(x, y, 2, hx('#ffd860'))
        ey = [(c - 3, 10 + b), (c + 3, 10 + b)]
    shade(p, 0.24, 0.32, 0.07, m + 51); outline(p, OUT, diag=True)
    for (x, y) in ey:
        p.set(x, y, lit(ec, 1.7))
        for dx, dy2 in ((1, 0), (-1, 0), (0, 1)): p.set(x + dx, y + dy2, ec)
    if w:   # wind-up: hot rim glow so the telegraph reads
        for y in range(p.h):
            for x in range(p.w):
                if p.px[x, y][3] == 0 and any(p.get(x + dx, y + dy)[3] > 200 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): p.set(x, y, ec, 150)
    return p, ey[0]

def bosses():
    for m, nm in enumerate(MAPS):
        fr, eye = [], None
        for f in range(3): s, e = boss(m, f); fr.append(s); eye = eye or e
        S = fr[0].w; save_png(strip(fr), f'bosses/{nm}.png'); reg(f'boss{m}', f'bosses/{nm}.png', S, S, 3, eye + (EYE[m],))

def run():
    enemies(); bosses(); print('enemies+bosses ok')

if __name__ == '__main__':
    run()
