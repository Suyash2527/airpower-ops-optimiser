"""AirPower YouTube thumbnail, 1280x720. Text only; no performance numbers (HONESTY.md)."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1280 * S, 720 * S
F = "C:/Windows/Fonts/"
def font(name, size): return ImageFont.truetype(F + name, int(size * S))

BG1, BG2 = (6, 11, 24), (11, 22, 44)
ICE, TEAL, AMBER = (226, 236, 250), (94, 200, 230), (245, 183, 64)
MUTED = (132, 150, 180)

# ---------- background ----------
img = Image.new("RGB", (W, H))
px = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    px.line([(0, y), (W, y)], fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3)))
img = img.convert("RGBA")

def glow(layer_draw_fn, blur, strength=1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer_draw_fn(ImageDraw.Draw(layer))
    g = layer.filter(ImageFilter.GaussianBlur(blur * S))
    out = img
    for _ in range(int(strength)):
        out = Image.alpha_composite(out, g)
    return Image.alpha_composite(out, layer)

# soft light pools
def pools(d):
    d.ellipse([W * 0.55, -H * 0.25, W * 1.15, H * 0.75], fill=(40, 110, 180, 70))
    d.ellipse([W * 0.35, H * 0.55, W * 0.95, H * 1.3], fill=(30, 70, 140, 50))
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pools(ImageDraw.Draw(layer))
img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(120 * S)))

# dot grid
d = ImageDraw.Draw(img)
for x in range(0, W, 40 * S):
    for y in range(0, H, 40 * S):
        d.ellipse([x - S, y - S, x + S, y + S], fill=(60, 84, 120, 90))

# ---------- right-side network ----------
nodes = {"A": (0.58, 0.78), "B": (0.68, 0.36), "C": (0.84, 0.62), "D": (0.94, 0.46), "E": (0.74, 0.88)}
P = lambda k: (nodes[k][0] * W, nodes[k][1] * H)

def arc(a, b, lift, steps=80):
    (x0, y0), (x1, y1) = P(a), P(b)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * lift * S, my + dx / L * lift * S
    pts = []
    for i in range(steps + 1):
        t = i / steps
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    return pts

planned = [arc("A", "C", 70), arc("B", "C", -60), arc("C", "D", 40)]
retask = [arc("E", "C", -50), arc("C", "D", 40)]

def draw_paths(dr):
    for p in planned:
        dr.line(p, fill=TEAL + (200,), width=3 * S, joint="curve")
img = glow(draw_paths, 8)
d = ImageDraw.Draw(img)

def dashed(pts, col, w, on=14, off=10):
    acc, draw = 0, True
    for i in range(len(pts) - 1):
        seg = math.dist(pts[i], pts[i + 1])
        if draw:
            d.line([pts[i], pts[i + 1]], fill=col, width=w * S)
        acc += seg
        if acc > (on if draw else off) * S:
            acc, draw = 0, not draw

def draw_retask(dr):
    for p in retask:
        for i in range(0, len(p) - 1, 3):
            dr.line([p[i], p[i + 1]], fill=AMBER + (230,), width=4 * S)
img = glow(draw_retask, 9)
d = ImageDraw.Draw(img)
for p in retask:
    dashed(p, AMBER + (255,), 4)

# nodes
def node(k, col, r=11):
    x, y = P(k)
    def g(dr): dr.ellipse([x - r * S * 2, y - r * S * 2, x + r * S * 2, y + r * S * 2], fill=col + (140,))
    global img, d
    img = glow(g, 14)
    d = ImageDraw.Draw(img)
    d.ellipse([x - r * S * 1.9, y - r * S * 1.9, x + r * S * 1.9, y + r * S * 1.9], outline=col + (120,), width=2 * S)
    d.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], fill=col)
    d.ellipse([x - r * S * 0.4, y - r * S * 0.4, x + r * S * 0.4, y + r * S * 0.4], fill=(8, 14, 28))
for k in "ABD": node(k, TEAL)
for k in "CE": node(k, AMBER)

def plane(x, y, ang, size, col):
    pts = [(0, -1), (0.2, -0.2), (1, 0.35), (1, 0.55), (0.2, 0.3), (0.13, 0.85), (0.5, 1.05), (0.5, 1.2),
           (0, 1.05), (-0.5, 1.2), (-0.5, 1.05), (-0.13, 0.85), (-0.2, 0.3), (-1, 0.55), (-1, 0.35), (-0.2, -0.2)]
    c, s = math.cos(ang), math.sin(ang)
    d.polygon([(x + (a * c - b * s) * size * S, y + (a * s + b * c) * size * S) for a, b in pts], fill=col)
def plane_on(path, t, col, size=26):
    i = int(t * (len(path) - 1)); (x0, y0), (x1, y1) = path[i], path[min(i + 1, len(path) - 1)]
    plane(x0, y0, math.atan2(y1 - y0, x1 - x0) + math.pi / 2, size, col)
plane_on(planned[0], 0.38, ICE)
plane_on(retask[0], 0.42, AMBER)

# glass card: mini timeline with proposal
cx0, cy0, cw, ch = int(W * 0.60), int(H * 0.055), int(W * 0.36), int(H * 0.19)
card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
cd.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], 20 * S, fill=(14, 26, 50, 215), outline=(90, 130, 190, 140), width=2 * S)
img = Image.alpha_composite(img, card); d = ImageDraw.Draw(img)
d.ellipse([cx0 + 26 * S, cy0 + 26 * S, cx0 + 38 * S, cy0 + 38 * S], fill=AMBER)
d.text((cx0 + 50 * S, cy0 + 16 * S), "RETASKING PROPOSAL", font=font("segoeuisl.ttf" if False else "segoeuib.ttf", 21), fill=ICE)
rows = [(0.02, 0.38, TEAL, 0.0), (0.30, 0.72, TEAL, 1.0), (0.52, 0.94, AMBER, 2.0)]
for a, b, col, r in rows:
    y = cy0 + int((62 + r * 30) * S)
    d.rounded_rectangle([cx0 + 26 * S, y, cx0 + cw - 26 * S, y + 16 * S], 8 * S, fill=(30, 46, 78))
    x0 = cx0 + 26 * S + (cw - 52 * S) * a; x1 = cx0 + 26 * S + (cw - 52 * S) * b
    d.rounded_rectangle([x0, y, x1, y + 16 * S], 8 * S, fill=col)

# ---------- left typography ----------
def spaced(xy, text, f, fill, tracking=3):
    x, y = xy
    for ch_ in text:
        d.text((x, y), ch_, font=f, fill=fill)
        x += d.textlength(ch_, font=f) + tracking * S
    return x

# readability gradient
shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = ImageDraw.Draw(shade)
for x in range(int(W * 0.66)):
    a = int(215 * (1 - x / (W * 0.66)) ** 1.1)
    sh.line([(x, 0), (x, H)], fill=(5, 9, 20, a))
img = Image.alpha_composite(img, shade); d = ImageDraw.Draw(img)

spaced((72 * S, 74 * S), "SMART INDIA HACKATHON 2026", font("segoeuib.ttf", 22), TEAL, 3)
d.line([(72 * S, 118 * S), (136 * S, 118 * S)], fill=AMBER, width=4 * S)

title = font("bahnschrift.ttf", 188)
d.text((66 * S, 150 * S), "AirPower", font=title, fill=ICE)

d.text((74 * S, 372 * S), "Explainable AI for", font=font("segoeui.ttf", 56), fill=ICE)
d.text((74 * S, 442 * S), "air-ops retasking", font=font("segoeuib.ttf", 56), fill=AMBER)

# footer
y = 600
x = spaced((74 * S, y * S), "HUMAN-IN-THE-LOOP", font("segoeuib.ttf", 21), MUTED, 3)
d.ellipse([x + 16 * S, (y + 13) * S, x + 22 * S, (y + 19) * S], fill=AMBER); x += 38 * S
x = spaced((x, y * S), "ADVISORY ONLY", font("segoeuib.ttf", 21), MUTED, 3)
d.ellipse([x + 16 * S, (y + 13) * S, x + 22 * S, (y + 19) * S], fill=AMBER); x += 38 * S
spaced((x, y * S), "SYNTHETIC DATA", font("segoeuib.ttf", 21), MUTED, 3)
d.text((74 * S, 646 * S), "Problem SIH26250  ·  Ministry of Defence", font=font("segoeui.ttf", 22), fill=(96, 114, 146))

# fine inner frame
d.rounded_rectangle([14 * S, 14 * S, W - 14 * S, H - 14 * S], 18 * S, outline=(70, 100, 150, 90), width=2 * S)

out = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
out.save("D:/AirPower/thumbnail/airpower_thumbnail.png", optimize=True)
import os; print(os.path.getsize("D:/AirPower/thumbnail/airpower_thumbnail.png") // 1024, "KB")
