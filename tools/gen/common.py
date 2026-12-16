"""Shared pixel helpers for the Roguesidian asset generators (PIL only, no antialiasing)."""
import os, json, random
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RS = os.path.join(ROOT, 'assets', 'rs')
MANIFEST = []   # [id, path, w, h, frames, eyeX, eyeY, eyeColor]

def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def lit(c, k):
    """k>1 lightens, k<1 darkens"""
    if k >= 1: return tuple(min(255, int(v + (255 - v) * (k - 1))) for v in c[:3])
    return tuple(int(v * k) for v in c[:3])

def hsh(x, y, s=0):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffffff) / 4294967295

class P:
    """tiny RGBA pixel buffer with clipped draws"""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); self.px = self.im.load()
    def set(self, x, y, c, a=255):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            d = self.px[x, y]
            if a < 255 and d[3] > 0:
                t = a / 255.0; c = tuple(int(d[i] * (1 - t) + c[i] * t) for i in range(3)); a = max(d[3], a)
            self.px[x, y] = (c[0], c[1], c[2], a)
    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h: return self.px[x, y]
        return (0, 0, 0, 0)
    def rect(self, x0, y0, x1, y1, c, a=255):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1): self.set(x, y, c, a)
    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
        for i in range(n + 1):
            t = i / n; self.set(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)
    def disc(self, cx, cy, r, c, a=255):
        for y in range(int(-r), int(r) + 1):
            for x in range(int(-r), int(r) + 1):
                if x * x + y * y <= r * r + 0.3: self.set(cx + x, cy + y, c, a)
    def ell(self, cx, cy, rx, ry, c, a=255):
        for y in range(int(-ry), int(ry) + 1):
            for x in range(int(-rx), int(rx) + 1):
                if (x * x) / (rx * rx + .01) + (y * y) / (ry * ry + .01) <= 1.02: self.set(cx + x, cy + y, c, a)
    def poly(self, pts, c):
        ys = [p[1] for p in pts]; n = len(pts)
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(round(xs[i]), round(xs[i + 1]) + 1): self.set(x, y, c)
    def paste(self, o, ox, oy):
        for y in range(o.h):
            for x in range(o.w):
                p = o.px[x, y]
                if p[3]: self.set(ox + x, oy + y, p[:3], p[3])
    def flipx(self):
        r = P(self.w, self.h); r.im = self.im.transpose(Image.FLIP_LEFT_RIGHT); r.px = r.im.load(); return r

def shade(p, rim=0.22, under=0.28, noise=0.07, seed=1):
    """cheap pseudo-lighting: rim light on top edges, darker underside, grain"""
    src = p.im.copy(); sp = src.load()
    for y in range(p.h):
        for x in range(p.w):
            c = sp[x, y]
            if not c[3]: continue
            up = sp[x, y - 1][3] if y > 0 else 0
            dn = sp[x, y + 1][3] if y < p.h - 1 else 0
            lf = sp[x - 1, y][3] if x > 0 else 0
            k = 1.0
            if not up: k += rim
            elif not lf: k += rim * 0.5
            if not dn: k -= under
            k += (hsh(x, y, seed) - 0.5) * noise * 2
            p.px[x, y] = (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))), c[3])

def outline(p, col, diag=False):
    src = p.im.copy(); sp = src.load()
    for y in range(p.h):
        for x in range(p.w):
            if sp[x, y][3]: continue
            ns = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)] + ([(x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)] if diag else [])
            for nx, ny in ns:
                if 0 <= nx < p.w and 0 <= ny < p.h and sp[nx, ny][3] > 200:
                    p.px[x, y] = (col[0], col[1], col[2], 255); break

def save_png(p, rel, scale=1):
    path = os.path.join(RS, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
    im = p.im if isinstance(p, P) else p
    if scale != 1: im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path); return path

def strip(frames):
    """horizontal strip from list of P"""
    w, h = frames[0].w, frames[0].h
    out = P(w * len(frames), h)
    for i, f in enumerate(frames): out.paste(f, i * w, 0)
    return out

def reg(id_, rel, w, h, frames, eye=None):
    MANIFEST.append([id_, 'rs/' + rel, w, h, frames] + (list(eye) if eye else []))
