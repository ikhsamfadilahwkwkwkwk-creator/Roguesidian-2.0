"""210-soldier roster: 4 classes x 5 elements x 6 rarities, EXACTLY 7 distinct units per (rarity, element).
Writes assets/rs/units/soldiers.png (64x16 per unit, 4 frames: idle, step, attack, cast) + src/roster_data.js."""
import random, json, os
from common import *

RAR = ['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythical']
ELS = ['light', 'fire', 'dark', 'tree', 'rock']
CLS = ['melee', 'ranged', 'healer', 'mage']
CW = [3.2, 3.0, 2.0, 1.1]     # class roll weights: mage is the rarest class
STEM = {'light': ['Dawn', 'Halo', 'Lumen', 'Aurelian', 'Radiant', 'Seraph', 'Vesper'],
        'fire': ['Cinder', 'Ember', 'Pyre', 'Scorch', 'Blaze', 'Magma', 'Kindle'],
        'dark': ['Gloam', 'Umbral', 'Dusk', 'Wraith', 'Veil', 'Hollow', 'Nyx'],
        'tree': ['Thorn', 'Moss', 'Briar', 'Sylvan', 'Root', 'Bramble', 'Elder'],
        'rock': ['Granite', 'Slate', 'Basalt', 'Crag', 'Flint', 'Onyx', 'Cairn']}
NOUN = {'melee': ['Recruit', 'Guard', 'Knight', 'Champion', 'Warlord', 'Titan'],
        'ranged': ['Slinger', 'Archer', 'Marksman', 'Ranger', 'Deadeye', 'Windlord'],
        'healer': ['Acolyte', 'Medic', 'Priest', 'Bishop', 'Saint', 'Oracle'],
        'mage': ['Apprentice', 'Adept', 'Magus', 'Warlock', 'Archmage', 'Sovereign']}
PAL = {  # cloth, secondary, accent, metal
    'light': (hx('#e8d28a'), hx('#b8923c'), hx('#fff6c8'), hx('#d8d0b8')),
    'fire': (hx('#d0501e'), hx('#7a2410'), hx('#ffb040'), hx('#8a6858')),
    'dark': (hx('#7a46b8'), hx('#36205c'), hx('#e090ff'), hx('#58506a')),
    'tree': (hx('#47994a'), hx('#25522a'), hx('#b4f070'), hx('#85703c')),
    'rock': (hx('#a8905e'), hx('#5e4c34'), hx('#f0e0a8'), hx('#929298'))}
SKIN = (226, 190, 152); DK = (14, 8, 14)

def roll_roster():
    rng = random.Random(210)
    rows = []
    for ri, r in enumerate(RAR):
        while True:
            tier = {e: [rng.choices(CLS, CW)[0] for _ in range(7)] for e in ELS}
            flat = [c for e in ELS for c in tier[e]]
            if flat.count('mage') >= 2 and flat.count('healer') >= 4 and flat.count('melee') >= 6 and flat.count('ranged') >= 6: break
        for e in ELS:
            for n in range(1, 8):
                c = tier[e][n - 1]
                rows.append(dict(id=f'{r}_{e}_{n}', r=ri, e=e, n=n, c=c, name=f'{STEM[e][n - 1]} {NOUN[c][ri]}'.upper()))
    return rows

def unit(cls, el, ri, n, f):
    cl, sec, acc, met = PAL[el]
    v = (n - 1) % 7; w = (n - 1) % 3
    cloth = mix(cl, sec, (n % 4) * 0.12)
    p = P(16, 16)
    bob = -1 if f == 1 else 0
    cast = f == 3; atk = f == 2
    lx = 1 if atk else 0
    mage = cls == 'mage'; heal = cls == 'healer'
    # ---- back layer: wings (mythical), cape (rare+)
    if ri >= 5:
        wc = lit(acc, 0.8) if el != 'dark' else lit(sec, 1.2)
        fl = 1 if f in (1, 3) else 0
        if el == 'light':
            for i in range(5): p.line(5, 7 + bob, 0 + i // 2, 3 + i * 2 - fl, wc)
        elif el == 'fire':
            for i in range(4): p.line(5, 8 + bob, 1 + i, 2 + i - fl, mix(acc, cl, i / 4))
        elif el == 'dark':
            p.poly([(5, 7 + bob), (0, 3 - fl), (2, 7), (1, 10), (4, 9)], wc)
        elif el == 'tree':
            for i in range(4): p.disc(3 - i // 2, 4 + i * 2 - fl, 1, wc)
        else:
            for i in range(3): p.line(5, 8 + bob, 1 + i, 4 + i * 2, lit(met, 1.3)); p.set(1 + i, 4 + i * 2, acc)
    if ri >= 2:
        sw = 1 if f == 1 else 0
        p.rect(4 - sw, 7 + bob, 5, 12, lit(sec, 0.9 if f != 1 else 1.1))
    # ---- legs
    legc = lit(sec, 0.8) if not mage else lit(cloth, 0.85)
    if not mage:
        if f == 0 or f == 3: p.rect(6, 12, 7, 14, legc); p.rect(9, 12, 10, 14, legc)
        elif f == 1: p.rect(5, 12, 6, 13, legc); p.rect(10, 12, 11, 14, legc)
        else: p.rect(5, 12, 6, 14, legc); p.rect(10 + 0, 12, 11, 14, legc)
        for x in ((6, 9) if f in (0, 3) else (5, 10)): p.set(x, 14, DK); p.set(x + 1, 14, DK)
    # ---- torso
    if mage:
        p.poly([(5, 7 + bob), (10, 7 + bob), (11, 14), (4, 14)], cloth)
        p.rect(7, 12, 8, 14, lit(cloth, 0.7)); p.line(5, 11, 10, 11, acc)
        if f == 1: p.set(4, 14, DK); p.set(11, 14, DK)
    else:
        p.rect(5, 7 + bob, 10, 11 + bob, cloth)
        p.rect(5, 11 + bob, 10, 11 + bob, acc if ri >= 1 else lit(sec, 0.9))
        if cls == 'melee': p.rect(6, 7 + bob, 9, 9 + bob, lit(met, 1.0)); p.set(7, 8 + bob, acc)
        if cls == 'healer': p.set(7, 8 + bob, acc); p.set(8, 8 + bob, acc); p.set(7, 9 + bob, acc); p.set(8, 7 + bob, acc)
    if ri >= 3: p.set(4, 7 + bob, met); p.set(11, 7 + bob, met); p.set(4, 8 + bob, acc if ri >= 4 else met)
    # ---- head
    hy = 3 + bob
    p.rect(6, hy, 9, hy + 3, SKIN)
    hair = lit(sec, 0.7)
    if v == 0: p.rect(5, hy - 1, 10, hy + 1, cloth); p.rect(5, hy, 5, hy + 3, cloth); p.rect(10, hy, 10, hy + 3, cloth)
    elif v == 1: p.rect(5, hy - 1, 10, hy, met); p.rect(5, hy, 5, hy + 2, met); p.set(8, hy + 1, met); p.set(8, hy + 2, met)
    elif v == 2: p.rect(5, hy - 1, 10, hy, met); p.set(4, hy - 2, lit(met, 1.4)); p.set(11, hy - 2, lit(met, 1.4)); p.set(4, hy - 1, met); p.set(11, hy - 1, met)
    elif v == 3: p.rect(5, hy - 1, 10, hy, hair); p.set(5, hy + 1, hair); p.set(10, hy + 1, hair); p.line(6, hy - 1, 9, hy - 1, acc)
    elif v == 4: p.rect(4, hy, 11, hy, cloth); p.rect(6, hy - 2, 9, hy - 1, cloth); p.set(9, hy - 1, acc)
    elif v == 5: p.rect(6, hy, 9, hy + 3, (226, 222, 200)); p.set(6, hy + 1, DK); p.set(7, hy + 1, DK); p.set(9, hy + 2, DK)
    else: p.rect(5, hy - 1, 10, hy, hair); p.line(5, hy + 1, 10, hy + 1, acc); p.set(7, hy - 2, hair); p.set(8, hy - 2, hair)
    if ri >= 3 and v in (1, 2, 4): p.set(7, hy - 2 if v != 4 else hy - 3, acc); p.set(8, hy - 2 if v != 4 else hy - 3, acc)
    if mage:   # pointed hat
        hc = lit(cloth, 0.75); tip = 1 if n % 2 else 0
        p.poly([(4, hy), (11, hy), (8 + tip, hy - 5)], hc); p.line(4, hy, 11, hy, acc); p.set(8 + tip, hy - 5, acc if ri >= 3 else hc)
    eye = acc if ri >= 5 else DK
    if v != 5: p.set(9, hy + 1, eye)
    else: p.set(9, hy + 1, acc if ri >= 5 else DK)
    # ---- weapon / arm
    ay = 8 + bob
    if cls == 'melee':
        if w != 2: p.rect(3, 7 + bob, 4, 10 + bob, lit(met, 0.9)); p.set(3, 8 + bob, acc); p.line(3, 7 + bob, 4, 7 + bob, lit(met, 1.3))
        blade = lit(met, 1.5)
        if atk:
            p.rect(11, ay, 11, ay + 1, cloth)
            if w == 0: p.line(12, ay, 15, ay - 1, blade); p.set(15, ay, blade)
            elif w == 1: p.line(12, ay, 15, ay, lit(met, 0.8)); p.rect(14, ay - 2, 15, ay + 2, blade)
            else: p.line(12, ay, 15, ay, lit(met, 0.8)); p.set(15, ay, acc)
        elif cast:
            p.rect(11, ay - 2, 11, ay, cloth)
            if w == 0: p.line(12, ay - 2, 12, ay - 7, blade)
            elif w == 1: p.line(12, ay - 2, 12, ay - 7, lit(met, 0.8)); p.rect(12, ay - 7, 14, ay - 5, blade)
            else: p.line(12, ay - 2, 12, ay - 9, lit(met, 0.8)); p.set(12, ay - 10, acc)
        else:
            p.set(11, ay, cloth); p.set(11, ay + 1, cloth)
            if w == 0: p.line(12, ay + 1, 12, ay - 4, blade)
            elif w == 1: p.line(12, ay + 1, 12, ay - 4, lit(met, 0.8)); p.rect(12, ay - 4, 13, ay - 2, blade)
            else: p.line(12, ay + 2, 12, ay - 6, lit(met, 0.8)); p.set(12, ay - 7, acc)
    elif cls == 'ranged':
        p.rect(11, ay, 11, ay + 1, cloth)
        bc = lit(sec, 1.25) if w != 1 else lit(met, 0.9)
        if w == 1:   # crossbow
            p.line(11, ay + 1, 15, ay + 1, bc); p.line(13, ay - 1, 13, ay + 3, bc)
            if atk: p.line(11, ay + 1, 15, ay + 1, acc)
        else:
            for i, (bx, by) in enumerate([(12, ay - 3), (13, ay - 2), (13, ay - 1), (13, ay), (13, ay + 1), (13, ay + 2), (12, ay + 3)]): p.set(bx, by, bc)
            p.line(12, ay - 3, 12, ay + 3, lit(met, 1.5) if not atk else acc)
            if atk: p.line(10, ay, 15, ay, acc)
        if cast: p.disc(14, ay, 1, acc)
    elif cls == 'healer':
        up = 2 if cast else 0
        p.rect(11, ay - up, 11, ay + 1 - up, cloth)
        p.line(12, ay + 3, 12, ay - 3 - up, lit(sec, 1.4))
        tx, ty = 12, ay - 4 - up
        if w == 0: p.disc(tx, ty, 1, acc)
        elif w == 1: p.set(tx, ty, acc); p.set(tx, ty - 1, acc); p.set(tx - 1, ty, acc); p.set(tx + 1, ty, acc); p.set(tx, ty + 1, acc)
        else: p.rect(tx - 1, ty, tx + 1, ty + 1, lit(met, 1.2)); p.set(tx, ty, acc)
        if atk or cast:
            for (dx, dy) in ((-2, -1), (2, -1), (0, -3)): p.set(tx + dx, ty + dy, (170, 255, 190))
    else:  # mage
        up = 2 if cast else 0
        p.rect(11, ay - up, 11, ay + 1 - up, cloth)
        p.line(12, ay + 4, 12, ay - 3 - up, lit(sec, 1.5))
        tx, ty = 12, ay - 5 - up
        orb = acc
        if w == 0: p.disc(tx, ty, 1 + (1 if cast else 0), orb)
        elif w == 1: p.poly([(tx, ty - 2), (tx + 2, ty), (tx, ty + 2), (tx - 2, ty)], orb)
        else: p.rect(tx - 1, ty - 1, tx + 1, ty + 1, (226, 222, 200)); p.set(tx - 1, ty, DK); p.set(tx + 1, ty, DK)
        if cast or atk:
            for (dx, dy) in ((-3, 0), (3, 0), (0, -3), (-2, -2), (2, -2)): p.set(tx + dx, ty + dy, lit(acc, 1.3))
    # ---- sparkles / mythic aura
    if ri >= 4:
        s = [(2, 4), (13, 5), (3, 11)] if f % 2 == 0 else [(1, 6), (14, 3), (13, 11)]
        for (sx, sy) in s[:2 + (ri - 4)]: p.set(sx, sy, acc)
    if ri >= 5 and cast:   # unique cast silhouette per element
        if el == 'light': [p.set(7 + dx, 0, acc) for dx in (-1, 0, 1, 2)]; p.set(2, 2, acc); p.set(13, 2, acc)
        elif el == 'fire': [p.set(x, 14, acc) for x in range(3, 13, 2)]; [p.set(x, 13, hx('#ff7030')) for x in range(4, 13, 3)]
        elif el == 'dark': [p.set(x, 15, lit(acc, 0.8)) for x in range(1, 15, 2)]; p.set(1, 13, acc); p.set(14, 13, acc)
        elif el == 'tree': [p.set(x, 15, hx('#5ccf6a')) for x in range(2, 14)]; p.set(2, 13, acc); p.set(13, 13, acc)
        else: [p.set(x, 14, lit(met, 1.5)) for x in (2, 4, 11, 13)]; [p.set(x, 13, acc) for x in (2, 13)]
    shade(p, rim=0.2, under=0.22, noise=0.05, seed=n + ri * 11)
    outline(p, DK)
    return p

def run():
    rows = roll_roster()
    # invariants requested by the design brief
    assert len(rows) == 210 and len({r['id'] for r in rows}) == 210 and len({r['name'] for r in rows}) == 210
    for r in range(6):
        for e in ELS: assert sum(1 for x in rows if x['r'] == r and x['e'] == e) == 7
    sheet = P(64, 16 * len(rows))
    for i, u in enumerate(rows):
        u['row'] = i
        fr = strip([unit(u['c'], u['e'], u['r'], u['n'], f) for f in range(4)])
        sheet.paste(fr, 0, i * 16)
    save_png(sheet, 'units/soldiers.png')
    reg('soldiers', 'units/soldiers.png', 16, 16, 4)
    with open(os.path.join(ROOT, 'src', 'roster_data.js'), 'w') as f:
        f.write('/* GENERATED by tools/gen/units.py - 210 soldiers (6 rarities x 5 elements x 7). Do not edit. */\nwindow.OB=window.OB||{};\nOB.ROSTER=' + json.dumps([[u['id'], u['r'], u['e'], u['n'], u['c'], u['name'], u['row']] for u in rows], separators=(',', ':')) + ';\n')
    cnt = {c: sum(1 for u in rows if u['c'] == c) for c in CLS}
    print('units', len(rows), cnt)
    return rows

if __name__ == '__main__':
    run()
