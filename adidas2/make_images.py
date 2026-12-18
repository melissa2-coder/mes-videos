#!/usr/bin/env python3
"""Génère les 20 images stickman de l'histoire Adidas (1920x1080, doodle noir sur blanc).

Style : fond blanc, traits noirs légèrement tremblés (effet dessiné à la main),
personnages = têtes rondes blanches, yeux points, corps en lignes fines.
Le héros « gars de la dérive » garde son sweat bleu + t-shirt jaune (seules couleurs).
"""
import math, os, random
from PIL import Image, ImageDraw

W, H = 1920, 1080
INK = (28, 28, 34)
PAPER = (253, 252, 246)
BLUE = (52, 108, 217)
YELLOW = (255, 208, 40)
GROUND = 880

# ---------------------------------------------------------------- primitives
def densify(pts, n=4):
    res = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for k in range(n):
            t = k / n
            res.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    res.append(pts[-1])
    return res

def jitter(pts, rng, amp=3.0, keep_ends=True):
    out = []
    for i, (x, y) in enumerate(pts):
        if keep_ends and i in (0, len(pts) - 1):
            out.append((x, y))
        else:
            out.append((x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)))
    return out

def jline(dr, pts, rng, w=7, amp=3.0):
    dr.line(jitter(densify(pts), rng, amp), fill=INK, width=w, joint="curve")

def jcircle(dr, c, r, rng, w=7, fill=None, amp=2.5, n=30):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r + rng.uniform(-amp, amp)
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    if fill:
        dr.polygon(pts, fill=fill)
    dr.line(pts + [pts[0]], fill=INK, width=w, joint="curve")

def jrect(dr, x0, y0, x1, y1, rng, w=7, fill=None, amp=2.5, radius=0):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if fill:
        dr.polygon(pts, fill=fill)
    if radius:
        dr.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill,
                             outline=INK, width=w)
    else:
        jline(dr, pts + [pts[0]], rng, w, amp)

def ground(dr, rng, y=GROUND, x0=0, x1=W):
    jline(dr, [(x0, y), (x1, y)], rng, 8, 2.5)

def birds(dr, rng, x, y):
    for dx in (0, 70):
        dr.arc([x + dx, y, x + dx + 46, y + 26], 200, 340, fill=INK, width=5)

def sun(dr, rng, x, y, r=62):
    jcircle(dr, (x, y), r, rng, 7, amp=2)
    for i in range(8):
        a = math.pi * 2 * i / 8
        x2, y2 = x + (r + 34) * math.cos(a), y + (r + 34) * math.sin(a)
        x3, y3 = x + (r + 64) * math.cos(a), y + (r + 64) * math.sin(a)
        jline(dr, [(x2, y2), (x3, y3)], rng, 6, 1.5)

def cloud(dr, rng, x, y, s=1.0):
    for dx, r in ((-60, 38), (0, 52), (66, 36)):
        jcircle(dr, (x + dx * s, y), r * s, rng, 6, amp=2)

def tree(dr, rng, x, y, s=1.0):
    jline(dr, [(x, y), (x, y - 110 * s)], rng, 8, 2)
    jcircle(dr, (x, y - 150 * s), 62 * s, rng, 7, amp=4)

def house(dr, rng, x, y, s=1.0, spire=False):
    wd, ht = 170 * s, 110 * s
    jrect(dr, x - wd / 2, y - ht, x + wd / 2, y, rng, 7, fill=(255, 255, 255))
    if spire:
        pts = [(x - wd / 2 - 10, y - ht), (x, y - ht - 150 * s), (x + wd / 2 + 10, y - ht)]
        jline(dr, pts, rng, 7)
        jline(dr, [(x, y - ht - 150 * s), (x, y - ht - 190 * s)], rng, 6)
        jline(dr, [(x - 16, y - ht - 176 * s), (x + 16, y - ht - 176 * s)], rng, 6)
    else:
        jline(dr, [(x - wd / 2 - 14, y - ht), (x, y - ht - 80 * s), (x + wd / 2 + 14, y - ht)], rng, 7)
    jrect(dr, x - 20 * s, y - 56 * s, x + 20 * s, y, rng, 5)
    jrect(dr, x - 60 * s, y - 80 * s, x - 26 * s, y - 46 * s, rng, 4)

def factory(dr, rng, x, y, s=1.0, stripes=False):
    wd, ht = 260 * s, 150 * s
    jrect(dr, x - wd / 2, y - ht, x + wd / 2, y, rng, 7, fill=(255, 255, 255))
    for i in range(3):  # toit en dents de scie
        x0 = x - wd / 2 + i * wd / 3
        jline(dr, [(x0, y - ht), (x0 + wd / 6, y - ht - 60 * s), (x0 + wd / 3, y - ht)], rng, 6)
    jrect(dr, x + wd / 2 - 40 * s, y - ht - 120 * s, x + wd / 2 - 8 * s, y - ht, rng, 6)
    for i in range(2):  # fumée
        jcircle(dr, (x + wd / 2 - 24 * s, y - ht - 150 * s - i * 46 * s), 24 * s, rng, 5, amp=4)
    jrect(dr, x - 40 * s, y - 60 * s, x + 10 * s, y, rng, 5)
    if stripes:  # trois bandes sur le mur
        for i in range(3):
            jline(dr, [(x - 130 * s + i * 26 * s, y - 20 * s), (x - 96 * s + i * 26 * s, y - 130 * s)],
                  rng, 6)

def river(dr, rng, x0, x1, y0, y1):
    """rivière verticale (bande) ou horizontale selon les coordonnées"""
    jline(dr, [(x0, y0), (x1, y0)] if y0 == y1 else [(x0, y0), (x0, y1)], rng, 8)
    jline(dr, [(x0 + (x1 - x0), y0), (x0 + (x1 - x0), y1)] if y0 == y1 else [(x1, y0), (x1, y1)],
          rng, 8)
    for i in range(6):  # vaguelettes
        xx = x0 + (x1 - x0) / 2
        yy = y0 + (y1 - y0) * (i + 0.5) / 6
        jline(dr, [(xx - 40, yy), (xx + 40, yy)], rng, 5)

def bridge(dr, rng, x, y, s=1.0):
    jline(dr, [(x - 150 * s, y), (x + 150 * s, y)], rng, 8)
    dr.arc([x - 150 * s, y - 60 * s, x + 150 * s, y + 60 * s], 0, 180, fill=INK, width=8)
    for dx in (-90, 0, 90):
        jline(dr, [(x + dx * s, y), (x + dx * s, y - 50 * s)], rng, 5)

# ------------------------------------------------------------------ personnes
def person(dr, rng, x, y, s=1.0, pose="stand", hoodie=False, cap=None, glasses=False,
           beard=False, ponytail=False, sweatband=False, apron=False, angry=False,
           smile=False, stripes_shirt=False, lw_scale=1.0):
    """x = centre, y = pieds"""
    lw = max(4, int(8 * s * lw_scale))
    hip = y - 128 * s
    if pose == "sit":
        hip = y - 60 * s
    hcy = hip - 118 * s
    hr = 40 * s
    top = hcy + hr + 8 * s
    # jambes
    if pose == "walk":
        jline(dr, [(x, hip), (x - 44 * s, y)], rng, lw)
        jline(dr, [(x, hip), (x + 42 * s, y - 10 * s)], rng, lw)
    elif pose == "run":
        jline(dr, [(x, hip), (x - 58 * s, y)], rng, lw)
        jline(dr, [(x, hip), (x + 48 * s, y - 34 * s)], rng, lw)
    elif pose == "sit":
        jline(dr, [(x, hip), (x + 70 * s, hip + 6 * s)], rng, lw)
        jline(dr, [(x + 70 * s, hip + 6 * s), (x + 66 * s, y)], rng, lw)
    else:
        jline(dr, [(x, hip), (x - 26 * s, y)], rng, lw)
        jline(dr, [(x, hip), (x + 26 * s, y)], rng, lw)
    # torse
    jline(dr, [(x, top), (x, hip)], rng, lw)
    if hoodie:
        dr.rounded_rectangle([x - 52 * s, top + 4 * s, x + 52 * s, hip + 8 * s],
                             radius=18 * s, fill=BLUE, outline=INK, width=max(3, int(6 * s)))
        dr.polygon([(x - 26 * s, top + 6 * s), (x + 26 * s, top + 6 * s), (x, top + 50 * s)],
                   fill=YELLOW)
    elif apron:
        jrect(dr, x - 38 * s, top + 24 * s, x + 38 * s, hip, rng, 5, fill=(255, 255, 255))
    if stripes_shirt:
        for i in range(3):
            jline(dr, [(x - 20 * s + i * 16 * s, top + 14 * s), (x - 4 * s + i * 16 * s, hip - 10 * s)],
                  rng, max(3, int(4 * s)))
    # bras
    if pose == "wave":
        jline(dr, [(x, top + 16 * s), (x - 72 * s, top - 64 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 60 * s, hip - 16 * s)], rng, lw)
    elif pose == "celebrate":
        jline(dr, [(x, top + 16 * s), (x - 66 * s, top - 66 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 66 * s, top - 66 * s)], rng, lw)
    elif pose == "point":
        jline(dr, [(x, top + 16 * s), (x + 90 * s, top - 4 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x - 52 * s, hip - 4 * s)], rng, lw)
    elif pose == "carry":
        jline(dr, [(x, top + 16 * s), (x - 56 * s, hip + 2 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 56 * s, hip + 2 * s)], rng, lw)
    elif pose == "run":
        jline(dr, [(x, top + 16 * s), (x - 68 * s, top + 46 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 68 * s, top - 30 * s)], rng, lw)
    elif pose == "angry_fist":
        jline(dr, [(x, top + 16 * s), (x - 58 * s, hip - 2 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 62 * s, top - 44 * s)], rng, lw)
        jcircle(dr, (x + 66 * s, top - 52 * s), 14 * s, rng, lw, fill=(255, 255, 255), n=12)
    elif pose == "handshake":
        jline(dr, [(x, top + 16 * s), (x + 96 * s, hip - 34 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x - 52 * s, hip - 4 * s)], rng, lw)
    else:  # stand
        jline(dr, [(x, top + 16 * s), (x - 50 * s, hip - 4 * s)], rng, lw)
        jline(dr, [(x, top + 16 * s), (x + 50 * s, hip - 4 * s)], rng, lw)
    # tête
    jcircle(dr, (x, hcy), hr, rng, lw, fill=(255, 255, 255))
    ex = 15 * s
    for dx in (-ex, ex):
        r = 4.5 * s
        dr.ellipse([x + dx - r, hcy - 8 * s - r, x + dx + r, hcy - 8 * s + r], fill=INK)
    if angry:
        for dx in (-ex, ex):
            jline(dr, [(x + dx - 13 * s, hcy - 30 * s), (x + dx + 11 * s, hcy - 20 * s)], rng, max(3, int(5 * s)))
    if smile:
        dr.arc([x - 17 * s, hcy - 4 * s, x + 17 * s, hcy + 28 * s], 25, 155, fill=INK,
               width=max(3, int(5 * s)))
    if beard:
        dr.arc([x - 30 * s, hcy - 6 * s, x + 30 * s, hcy + 46 * s], 25, 155, fill=INK,
               width=max(3, int(6 * s)))
    if glasses:
        for dx in (-ex, ex):
            jcircle(dr, (x + dx, hcy - 8 * s), 12 * s, rng, max(3, int(4 * s)), amp=1)
        jline(dr, [(x - ex + 12 * s, hcy - 8 * s), (x + ex - 12 * s, hcy - 8 * s)], rng, 3)
    if cap == "cap":
        dr.arc([x - 34 * s, hcy - 52 * s, x + 34 * s, hcy + 10 * s], 180, 360, fill=INK,
               width=max(3, int(7 * s)))
        jline(dr, [(x + 30 * s, hcy - 22 * s), (x + 66 * s, hcy - 22 * s)], rng, max(3, int(6 * s)))
    elif cap == "flat":
        jline(dr, [(x - 36 * s, hcy - 24 * s), (x + 36 * s, hcy - 24 * s)], rng, lw)
        jline(dr, [(x - 36 * s, hcy - 24 * s), (x + 12 * s, hcy - 48 * s)], rng, lw)
        jline(dr, [(x + 12 * s, hcy - 48 * s), (x + 36 * s, hcy - 24 * s)], rng, lw)
        jline(dr, [(x + 36 * s, hcy - 24 * s), (x + 62 * s, hcy - 30 * s)], rng, max(3, int(5 * s)))
    if sweatband:
        jline(dr, [(x - hr * 0.92, hcy - 26 * s), (x + hr * 0.92, hcy - 26 * s)], rng, max(4, int(9 * s)))
    if ponytail:
        for k in (-1, 0, 1):
            jline(dr, [(x - hr * 0.9, hcy - 6 * s + k * 8 * s),
                       (x - hr * 1.5, hcy + 30 * s + k * 14 * s)], rng, max(3, int(5 * s)))

# --------------------------------------------------------------------- props
def boot(dr, rng, x, y, s=1.0, stripes=0, lw=8):
    pts = [(x - 80 * s, y), (x - 80 * s, y - 70 * s), (x - 44 * s, y - 70 * s),
           (x - 34 * s, y - 92 * s), (x + 16 * s, y - 92 * s), (x + 88 * s, y - 26 * s),
           (x + 88 * s, y)]
    jline(dr, pts, rng, lw)
    jline(dr, [(x - 80 * s, y), (x + 88 * s, y)], rng, lw)
    jline(dr, [(x - 80 * s, y + 16 * s), (x + 88 * s, y + 16 * s)], rng, lw)  # semelle
    for i in range(stripes):
        jline(dr, [(x - 30 * s + i * 30 * s, y - 16 * s), (x - 2 * s + i * 30 * s, y - 84 * s)],
              rng, max(4, int(6 * s)))

def briefcase(dr, rng, x, y, s=1.0):
    jrect(dr, x - 55 * s, y - 70 * s, x + 55 * s, y, rng, 7, radius=12 * s)
    dr.arc([x - 24 * s, y - 92 * s, x + 24 * s, y - 56 * s], 180, 360, fill=INK, width=6)
    jline(dr, [(x - 55 * s, y - 40 * s), (x + 55 * s, y - 40 * s)], rng, 5)

def box(dr, rng, x, y, s=1.0, w=90, h=70):
    jrect(dr, x - w * s, y - h * s, x + w * s, y, rng, 6)
    jline(dr, [(x - w * s, y - h * s), (x, y - (h + 26) * s), (x + w * s, y - h * s)], rng, 5)

def table(dr, rng, x, y, s=1.0, w=340, h=150):
    jline(dr, [(x - w * s, y - h * s), (x + w * s, y - h * s)], rng, 9)
    jline(dr, [(x - w * s + 30 * s, y - h * s), (x - w * s + 30 * s, y)], rng, 7)
    jline(dr, [(x + w * s - 30 * s, y - h * s), (x + w * s - 30 * s, y)], rng, 7)

def sewing_machine(dr, rng, x, y, s=1.0):
    jrect(dr, x - 90 * s, y - 50 * s, x + 90 * s, y, rng, 6)
    jrect(dr, x - 70 * s, y - 110 * s, x + 10 * s, y - 50 * s, rng, 6)
    jline(dr, [(x + 10 * s, y - 90 * s), (x + 66 * s, y - 90 * s)], rng, 7)
    jline(dr, [(x + 66 * s, y - 90 * s), (x + 66 * s, y - 30 * s)], rng, 7)
    jline(dr, [(x + 66 * s, y - 30 * s), (x + 66 * s, y - 14 * s)], rng, 4)

def wash_tub(dr, rng, x, y, s=1.0):
    dr.polygon([(x - 80 * s, y - 120 * s), (x + 80 * s, y - 120 * s),
                (x + 60 * s, y), (x - 60 * s, y)], outline=INK, width=7)
    for i in range(3):
        dr.arc([x - 50 * s + i * 6, y - 100 * s + i * 30 * s, x + 50 * s - i * 6,
                y - 70 * s + i * 30 * s], 200, 340, fill=INK, width=5)

def clothesline(dr, rng, x0, x1, y, s=1.0):
    jline(dr, [(x0, y), (x1, y - 24 * s)], rng, 5)
    for i in range(3):
        xx = x0 + (x1 - x0) * (0.2 + i * 0.3)
        yy = y - (x1 - x0) * 0
        jrect(dr, xx - 34 * s, yy - 4 * s - 20 * s, xx + 34 * s, yy - 4 * s + 66 * s, rng, 5)

def goal(dr, rng, x, y, s=1.0):
    jline(dr, [(x - 130 * s, y), (x - 130 * s, y - 150 * s)], rng, 8)
    jline(dr, [(x + 130 * s, y), (x + 130 * s, y - 150 * s)], rng, 8)
    jline(dr, [(x - 130 * s, y - 150 * s), (x + 130 * s, y - 150 * s)], rng, 8)
    for i in range(6):
        jline(dr, [(x - 100 * s + i * 40 * s, y - 150 * s), (x - 100 * s + i * 40 * s, y)],
              rng, 3)

def ball(dr, rng, x, y, s=1.0):
    jcircle(dr, (x, y), 34 * s, rng, 7, fill=(255, 255, 255))
    jcircle(dr, (x, y), 12 * s, rng, 5, amp=1)
    for a in (30, 150, 270):
        jline(dr, [(x + 12 * s * math.cos(math.radians(a)), y + 12 * s * math.sin(math.radians(a))),
                   (x + 33 * s * math.cos(math.radians(a)), y + 33 * s * math.sin(math.radians(a)))],
              rng, 4)

def flag(dr, rng, x, y, s=1.0, stripes=False):
    jline(dr, [(x, y), (x, y - 200 * s)], rng, 7)
    if stripes:
        for i in range(3):
            jline(dr, [(x + 4 + i * 16 * s, y - 190 * s), (x + 4 + i * 16 * s, y - 110 * s)], rng, 5)
    else:
        dr.polygon([(x, y - 195 * s), (x + 110 * s, y - 160 * s), (x, y - 125 * s)],
                   outline=INK, width=6)

def trophy(dr, rng, x, y, s=1.0):
    dr.polygon([(x - 60 * s, y - 130 * s), (x + 60 * s, y - 130 * s), (x + 36 * s, y - 40 * s),
                (x - 36 * s, y - 40 * s)], outline=INK, width=7)
    jline(dr, [(x, y - 40 * s), (x, y)], rng, 8)
    jline(dr, [(x - 46 * s, y), (x + 46 * s, y)], rng, 8)
    dr.arc([x - 92 * s, y - 140 * s, x - 44 * s, y - 70 * s], 270, 90, fill=INK, width=6)
    dr.arc([x + 44 * s, y - 140 * s, x + 92 * s, y - 70 * s], 90, 270, fill=INK, width=6)

def medal(dr, rng, x, y, s=1.0):
    jline(dr, [(x - 40 * s, y - 90 * s), (x, y - 30 * s)], rng, 5)
    jline(dr, [(x + 40 * s, y - 90 * s), (x, y - 30 * s)], rng, 5)
    jcircle(dr, (x, y), 34 * s, rng, 7, fill=YELLOW if s >= 1 else (255, 255, 255))
    jcircle(dr, (x, y), 18 * s, rng, 4, amp=1)

def podium(dr, rng, x, y, s=1.0):
    jrect(dr, x - 60 * s, y - 120 * s, x + 60 * s, y, rng, 7)
    jrect(dr, x + 60 * s, y - 80 * s, x + 170 * s, y, rng, 7)
    jrect(dr, x - 170 * s, y - 60 * s, x - 60 * s, y, rng, 7)

def tomb(dr, rng, x, y, s=1.0, round_top=True):
    if round_top:
        jrect(dr, x - 44 * s, y - 110 * s, x + 44 * s, y, rng, 7)
        dr.arc([x - 44 * s, y - 110 * s, x + 44 * s, y - 30 * s], 180, 360, fill=INK, width=7)
    else:
        jrect(dr, x - 44 * s, y - 110 * s, x + 44 * s, y, rng, 7)
    jline(dr, [(x - 70 * s, y), (x + 70 * s, y)], rng, 8)

def fence(dr, rng, x0, x1, y):
    for i in range(int((x1 - x0) / 90) + 1):
        x = x0 + i * 90
        jline(dr, [(x, y), (x, y - 70)], rng, 6)
    jline(dr, [(x0, y - 52), (x1, y - 52)], rng, 5)
    jline(dr, [(x0, y - 24), (x1, y - 24)], rng, 5)

def money(dr, rng, x, y, s=1.0, n=3):
    for i in range(n):
        jrect(dr, x - 70 * s, y - 34 * s - i * 40 * s, x + 70 * s, y - i * 40 * s, rng, 5,
              radius=8 * s)
        jcircle(dr, (x, y - 17 * s - i * 40 * s), 12 * s, rng, 4, amp=1)

def chart(dr, rng, x, y, s=1.0, up=False):
    jline(dr, [(x - 160 * s, y - 240 * s), (x - 160 * s, y)], rng, 7)
    jline(dr, [(x - 160 * s, y), (x + 160 * s, y)], rng, 7)
    pts = [(x - 140 * s, y - 40 * s), (x - 60 * s, y - 70 * s), (x + 20 * s, y - 110 * s),
           (x + 100 * s, y - 180 * s), (x + 150 * s, y - 210 * s)]
    if not up:
        pts = [(px, y - (y - py)) for px, py in pts]  # descend
        pts = [(px, 2 * (y - 120 * s) - py) for px, py in pts]
    jline(dr, pts, rng, 8)
    px, py = pts[-1]
    a = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    for da in (2.6, -2.6):
        jline(dr, [(px, py), (px - 30 * s * math.cos(a + da), py - 30 * s * math.sin(a + da))], rng, 7)

def globe(dr, rng, x, y, s=1.0):
    jcircle(dr, (x, y), 110 * s, rng, 8)
    for k in (0.4, 0.75):
        dr.arc([x - 110 * s * k, y - 110 * s, x + 110 * s * k, y + 110 * s], 0, 360,
               fill=INK, width=5)
    jline(dr, [(x - 108 * s, y), (x + 108 * s, y)], rng, 5)

def lightning(dr, rng, x, y, s=1.0):
    dr.polygon([(x, y), (x + 26 * s, y + 60 * s), (x - 2 * s, y + 58 * s), (x + 20 * s, y + 130 * s),
                (x - 30 * s, y + 56 * s), (x - 2 * s, y + 54 * s)], outline=INK, width=6)

def rain(dr, rng, x0, x1, y0, y1, n=26):
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        jline(dr, [(x, y), (x - 14, y + 30)], rng, 4, 1)

def phone(dr, rng, x, y, s=1.0):
    jrect(dr, x - 26 * s, y - 48 * s, x + 26 * s, y + 48 * s, rng, 6, radius=10 * s)
    for r in (22, 40):
        dr.arc([x + 26 * s, y - r, x + 26 * s + 2 * r, y + r], -60, 60, fill=INK, width=4)

def screws(dr, rng, x, y, s=1.0):
    for i in range(3):
        yy = y - i * 36 * s
        jline(dr, [(x, yy), (x + 60 * s, yy)], rng, 6)
        jline(dr, [(x + 60 * s, yy - 8 * s), (x + 76 * s, yy), (x + 60 * s, yy + 8 * s)], rng, 5)

def broken_heart(dr, rng, x, y, s=1.0):
    pts = [(x, y + 60 * s), (x - 70 * s, y), (x - 46 * s, y - 60 * s), (x, y - 30 * s),
           (x + 46 * s, y - 60 * s), (x + 70 * s, y)]
    jline(dr, pts + [(x, y + 60 * s)], rng, 7)
    jline(dr, [(x, y - 30 * s), (x - 14 * s, y - 6 * s), (x + 10 * s, y + 16 * s), (x, y + 60 * s)],
          rng, 5)

def pedestal(dr, rng, x, y, s=1.0):
    jrect(dr, x - 90 * s, y - 160 * s, x + 90 * s, y, rng, 7)
    boot(dr, rng, x - 10 * s, y - 160 * s, 0.9 * s, stripes=3, lw=7)

def stairs(dr, rng, x, y, s=1.0, n=4):
    for i in range(n):
        xx, yy = x + i * 120 * s, y - i * 80 * s
        jline(dr, [(xx, yy), (xx + 120 * s, yy)], rng, 7)
        jline(dr, [(xx + 120 * s, yy), (xx + 120 * s, yy - 80 * s)], rng, 7)

def moon(dr, rng, x, y):
    jcircle(dr, (x, y), 56, rng, 7, amp=2)
    jcircle(dr, (x - 30, y - 16), 14, rng, 4, amp=1)
    jcircle(dr, (x + 22, y + 20), 10, rng, 4, amp=1)

# ------------------------------------------------------------------- scènes
def canvas():
    im = Image.new("RGB", (W, H), PAPER)
    return im, ImageDraw.Draw(im)

def scene_s01():
    rng = random.Random(101)
    im, dr = canvas()
    ground(dr, rng)
    # rivière verticale au centre
    river(dr, rng, 900, 1060, 120, GROUND)
    house(dr, rng, 300, 560, 1.0)
    house(dr, rng, 520, 520, 0.8)
    tree(dr, rng, 700, 600, 0.8)
    house(dr, rng, 1500, 560, 1.0, spire=True)
    house(dr, rng, 1250, 520, 0.75)
    bridge(dr, rng, 980, 200, 1.0)
    # les deux frères dos à dos, de part et d'autre
    person(dr, rng, 760, 860, 1.25, pose="stand", cap="flat", beard=True, angry=True)
    person(dr, rng, 1220, 860, 1.35, pose="angry_fist", beard=True, angry=True)
    lightning(dr, rng, 960, 620, 1.2)
    # héros au premier plan
    person(dr, rng, 1700, 900, 1.15, pose="wave", hoodie=True)
    cloud(dr, rng, 420, 200, 1.0)
    cloud(dr, rng, 1520, 170, 0.8)
    return im

def scene_s02():
    rng = random.Random(102)
    im, dr = canvas()
    ground(dr, rng, 900)
    # buanderie : ligne à linge, cuve, machine à coudre, table avec botte
    clothesline(dr, rng, 120, 560, 300, 1.1)
    wash_tub(dr, rng, 260, 900, 1.0)
    table(dr, rng, 1080, 900, 1.0, w=420, h=170)
    sewing_machine(dr, rng, 980, 730, 0.9)
    boot(dr, rng, 1300, 730, 0.85, stripes=0)
    jrect(dr, 1560, 240, 1820, 520, rng, 8)  # fenêtre
    jline(dr, [(1690, 240), (1690, 520)], rng, 5)
    person(dr, rng, 1180, 900, 1.25, pose="point", cap="cap", smile=True)
    box(dr, rng, 620, 900, 1.0)
    box(dr, rng, 620, 830, 0.7, w=70, h=50)
    return im

def scene_s03():
    rng = random.Random(103)
    im, dr = canvas()
    ground(dr, rng)
    table(dr, rng, 960, 880, 1.0, w=300, h=160)
    boot(dr, rng, 900, 720, 0.8)
    boot(dr, rng, 1060, 720, 0.8)
    # poignée de main : deux bras qui se rejoignent
    person(dr, rng, 560, 880, 1.2, pose="stand", cap="flat", beard=True, smile=True)
    person(dr, rng, 1360, 880, 1.3, pose="stand", beard=True, smile=True)
    person(dr, rng, 1660, 900, 1.05, pose="wave", hoodie=True)
    briefcase(dr, rng, 1460, 880, 0.9)
    # bras de poignée dessinés à la main
    jline(dr, [(620, 660), (900, 700)], rng, 8)
    jcircle(dr, (940, 702), 20, rng, 7, fill=(255, 255, 255), n=14)
    jline(dr, [(1300, 660), (980, 700)], rng, 8)
    sun(dr, rng, 280, 190)
    cloud(dr, rng, 1620, 200, 0.8)
    return im

def scene_s04():
    rng = random.Random(104)
    im, dr = canvas()
    ground(dr, rng, 860)
    # stade : gradins
    for k in range(2):
        y0 = 620 + k * 0
    jline(dr, [(120, 640), (760, 500), (1160, 500), (1800, 640)], rng, 8)
    for i in range(14):
        x = 140 + i * 120
        y = 636 - max(0, 120 - abs(x - 960)) * 0.0
        jline(dr, [(x, y), (x, y - 40)], rng, 4)
    flag(dr, rng, 200, 860, 0.9, stripes=True)
    flag(dr, rng, 1720, 860, 0.9)
    # coureur
    person(dr, rng, 1160, 860, 1.25, pose="run", sweatband=True)
    person(dr, rng, 700, 860, 1.2, pose="run", sweatband=True)
    # Adi avec sa mallette
    person(dr, rng, 380, 860, 1.2, pose="carry", cap="cap", glasses=False)
    briefcase(dr, rng, 300, 870, 0.85)
    sun(dr, rng, 1700, 180)
    birds(dr, rng, 1300, 220)
    return im

def scene_s05():
    rng = random.Random(105)
    im, dr = canvas()
    ground(dr, rng, 900)
    moon(dr, rng, 1650, 200)
    # abri anti-bombes : monticule avec porte
    dr.polygon([(300, 900), (520, 700), (760, 900)], outline=INK, width=8)
    jrect(dr, 470, 780, 590, 900, rng, 7)
    # deux frères dos à dos, fâchés
    person(dr, rng, 1000, 900, 1.25, pose="angry_fist", cap="flat", beard=True, angry=True)
    person(dr, rng, 1380, 900, 1.35, pose="angry_fist", beard=True, angry=True)
    lightning(dr, rng, 1180, 300, 1.6)
    rain(dr, rng, 100, 1800, 140, 520, 22)
    cloud(dr, rng, 500, 190, 1.2)
    cloud(dr, rng, 1150, 150, 1.0)
    # sac + boîtes (l'affaire qui part)
    box(dr, rng, 1650, 900, 1.0)
    briefcase(dr, rng, 780, 900, 0.8)
    return im

def scene_s06():
    rng = random.Random(106)
    im, dr = canvas()
    ground(dr, rng)
    river(dr, rng, 920, 1080, 130, GROUND)
    factory(dr, rng, 480, 700, 1.0, stripes=True)
    factory(dr, rng, 1480, 700, 1.0)
    flag(dr, rng, 200, 700, 1.0, stripes=True)
    flag(dr, rng, 1760, 700, 1.0)
    bridge(dr, rng, 1000, 260, 1.1)
    person(dr, rng, 800, 880, 1.25, pose="angry_fist", cap="flat", beard=True, angry=True)
    person(dr, rng, 1210, 880, 1.35, pose="angry_fist", beard=True, angry=True)
    person(dr, rng, 200, 920, 1.0, pose="wave", hoodie=True)
    return im

def scene_s07():
    rng = random.Random(107)
    im, dr = canvas()
    ground(dr, rng)
    # grande botte à trois bandes au centre
    boot(dr, rng, 1050, 860, 2.6, stripes=3, lw=10)
    # Adi coud : personnage + aiguille + fil
    person(dr, rng, 420, 900, 1.25, pose="point", cap="cap")
    jline(dr, [(560, 700), (760, 780)], rng, 6)
    jline(dr, [(760, 780), (830, 700), (790, 820)], rng, 4)  # fil
    jcircle(dr, (300, 760), 40, rng, 6, fill=(255, 255, 255), n=16)  # bobine
    jline(dr, [(300, 720), (300, 800)], rng, 4)
    box(dr, rng, 700, 920, 0.9)
    box(dr, rng, 700, 850, 0.65, w=64, h=46)
    sun(dr, rng, 1700, 190)
    return im

def scene_s08():
    rng = random.Random(108)
    im, dr = canvas()
    ground(dr, rng, 840)
    river(dr, rng, 930, 1000, 100, GROUND + 60)
    # commerces des deux côtés
    for i, x in enumerate((260, 560)):
        house(dr, rng, x, 700, 0.85)
        flag(dr, rng, x - 100, 700, 0.6, stripes=True)
        person(dr, rng, x + 90, 700, 0.6, pose="stand", apron=True)
    for i, x in enumerate((1380, 1680)):
        house(dr, rng, x, 700, 0.85)
        flag(dr, rng, x + 100, 700, 0.6)
        person(dr, rng, x - 90, 700, 0.6, pose="stand", apron=True)
    # deux buts de foot
    goal(dr, rng, 300, GROUND, 0.55)
    goal(dr, rng, 1640, GROUND, 0.55)
    bridge(dr, rng, 965, 210, 1.0)
    person(dr, rng, 800, 900, 1.15, pose="angry_fist", angry=True)
    person(dr, rng, 1130, 900, 1.2, pose="angry_fist", angry=True)
    person(dr, rng, 965, 950, 0.85, pose="wave", hoodie=True)
    sun(dr, rng, 150, 170)
    return im

def scene_s09():
    rng = random.Random(109)
    im, dr = canvas()
    ground(dr, rng, 880)
    rain(dr, rng, 80, 1840, 100, 620, 34)
    cloud(dr, rng, 400, 160, 1.3)
    cloud(dr, rng, 1300, 130, 1.1)
    goal(dr, rng, 1650, 880, 0.9)
    ball(dr, rng, 1350, 845, 1.0)
    person(dr, rng, 1150, 880, 1.25, pose="run", sweatband=True)
    person(dr, rng, 850, 880, 1.2, pose="run", sweatband=True)
    # Adi + crampons : botte géante + vis + tournevis
    boot(dr, rng, 400, 900, 1.1, stripes=3, lw=8)
    screws(dr, rng, 540, 860, 0.9)
    trophy(dr, rng, 180, 500, 0.9)
    flag(dr, rng, 980, 880, 0.8, stripes=True)
    return im

def scene_s10():
    rng = random.Random(110)
    im, dr = canvas()
    ground(dr, rng, 860)
    jline(dr, [(150, 620), (1770, 620)], rng, 8)
    for i in range(16):
        x = 170 + i * 105
        jcircle(dr, (x, 570 + (i % 3) * 14), 16, rng, 4, fill=(255, 255, 255), n=10)
    flag(dr, rng, 170, 860, 1.0, stripes=True)
    flag(dr, rng, 1750, 860, 1.0)
    # Pelé : bras levés, maillot à bandes
    person(dr, rng, 960, 880, 1.5, pose="celebrate", sweatband=True, stripes_shirt=True, smile=True)
    ball(dr, rng, 1210, 845, 1.1)
    person(dr, rng, 300, 910, 1.0, pose="wave", hoodie=True)
    sun(dr, rng, 1750, 170)
    return im

def scene_s11():
    rng = random.Random(111)
    im, dr = canvas()
    ground(dr, rng, 880)
    podium(dr, rng, 960, 880, 1.4)
    person(dr, rng, 960, 700, 1.0, pose="celebrate", sweatband=True, stripes_shirt=True, smile=True)
    person(dr, rng, 1180, 820, 0.85, pose="stand", sweatband=True, stripes_shirt=True)
    person(dr, rng, 750, 840, 0.85, pose="stand", sweatband=True, stripes_shirt=True)
    medal(dr, rng, 960, 780, 0.7)
    # stade en fond
    jline(dr, [(150, 460), (1770, 460)], rng, 8)
    for i in range(15):
        jcircle(dr, (190 + i * 112, 420), 15, rng, 4, fill=(255, 255, 255), n=10)
    flag(dr, rng, 240, 880, 1.0, stripes=True)
    flag(dr, rng, 1690, 880, 1.0, stripes=True)
    person(dr, rng, 300, 960, 0.95, pose="wave", hoodie=True)
    return im

def scene_s12():
    rng = random.Random(112)
    im, dr = canvas()
    ground(dr, rng, 900)
    moon(dr, rng, 300, 210)
    cloud(dr, rng, 1500, 200, 1.0)
    fence(dr, rng, 100, 1800, 500)
    # deux tombes aux extrémités
    tomb(dr, rng, 260, 900, 1.2, round_top=False)
    tomb(dr, rng, 1680, 900, 1.2, round_top=False)
    tree(dr, rng, 700, 900, 1.0)
    tree(dr, rng, 1250, 900, 0.9)
    # allée centrale pointillée
    for i in range(8):
        jline(dr, [(940 + i * 5, 560 + i * 45), (980 + i * 5, 560 + i * 45)], rng, 5)
    # héros, fleur à la main (petite fleur dessinée)
    person(dr, rng, 980, 960, 1.0, pose="stand", hoodie=True)
    jcircle(dr, (1060, 830), 18, rng, 5, fill=(255, 255, 255), n=12)
    jcircle(dr, (1060, 830), 6, rng, 4, amp=1)
    jline(dr, [(1052, 842), (1040, 900)], rng, 4)
    rain(dr, rng, 100, 700, 120, 400, 12)
    return im

def scene_s13():
    rng = random.Random(113)
    im, dr = canvas()
    ground(dr, rng, 900)
    # salle de réunion : grande table + personnages assis + graphique qui chute
    table(dr, rng, 960, 900, 1.0, w=480, h=170)
    person(dr, rng, 700, 905, 0.9, pose="sit", glasses=True, angry=True)
    person(dr, rng, 960, 905, 0.95, pose="sit", beard=True, angry=True)
    person(dr, rng, 1220, 905, 0.9, pose="sit", ponytail=True, angry=True)
    person(dr, rng, 1450, 905, 0.9, pose="sit", glasses=True, beard=True, angry=True)
    chart(dr, rng, 400, 560, 1.1, up=False)
    lightning(dr, rng, 1650, 250, 1.3)
    cloud(dr, rng, 1500, 170, 1.0)
    box(dr, rng, 300, 900, 0.9)
    box(dr, rng, 300, 830, 0.65, w=64, h=46)
    return im

def scene_s14():
    rng = random.Random(114)
    im, dr = canvas()
    ground(dr, rng, 880)
    chart(dr, rng, 500, 620, 1.2, up=True)
    stairs(dr, rng, 1050, 880, 0.9, n=4)
    person(dr, rng, 1290, 560, 1.15, pose="walk", glasses=True, smile=True)
    briefcase(dr, rng, 1380, 560, 0.8)
    # botte Predator : botte avec lamelles
    boot(dr, rng, 1650, 900, 0.9, stripes=3, lw=7)
    money(dr, rng, 820, 900, 0.8, n=2)
    person(dr, rng, 260, 940, 0.95, pose="wave", hoodie=True)
    sun(dr, rng, 1700, 170)
    return im

def scene_s15():
    rng = random.Random(115)
    im, dr = canvas()
    ground(dr, rng)
    globe(dr, rng, 400, 420, 1.0)
    goal(dr, rng, 1500, 880, 0.8)
    person(dr, rng, 1050, 880, 1.25, pose="run", sweatband=True, stripes_shirt=True)
    person(dr, rng, 1350, 880, 1.2, pose="run", sweatband=True)
    flag(dr, rng, 700, 880, 0.9, stripes=True)
    factory(dr, rng, 1700, 700, 0.75)
    person(dr, rng, 620, 940, 1.0, pose="wave", hoodie=True)
    birds(dr, rng, 900, 200)
    sun(dr, rng, 1750, 170)
    return im

def scene_s16():
    rng = random.Random(116)
    im, dr = canvas()
    ground(dr, rng, 900)
    # socle + basket géante (Yeezy) + argent qui s'envole + téléphone choqué
    pedestal(dr, rng, 960, 880, 1.3)
    money(dr, rng, 500, 880, 0.9, n=3)
    for i in range(4):  # billets qui s'envolent
        x = 560 + i * 60
        y = 620 - i * 70
        jrect(dr, x - 40, y - 22, x + 40, y + 22, rng, 4)
        jline(dr, [(x + 50, y - 10), (x + 90, y - 40)], rng, 3)
    person(dr, rng, 1500, 920, 1.25, pose="stand", hoodie=True, glasses=False, angry=False)
    phone(dr, rng, 1590, 800, 1.1)
    lightning(dr, rng, 1300, 300, 1.2)
    cloud(dr, rng, 600, 180, 1.0)
    return im

def scene_s17():
    rng = random.Random(117)
    im, dr = canvas()
    ground(dr, rng, 900)
    # musée : façade à colonnes avec botte en vitrine
    jrect(dr, 200, 300, 800, 900, rng, 8)
    for i in range(4):
        jline(dr, [(280 + i * 140, 380), (280 + i * 140, 900)], rng, 7)
    jline(dr, [(200, 380), (800, 380)], rng, 8)
    jline(dr, [(160, 300), (500, 200), (840, 300)], rng, 8)
    boot(dr, rng, 500, 900, 0.75, stripes=3, lw=6)
    # rivière + seconde usine au loin
    river(dr, rng, 1060, 1140, 400, 900)
    factory(dr, rng, 1500, 760, 0.8)
    flag(dr, rng, 1700, 760, 0.7)
    person(dr, rng, 950, 940, 1.0, pose="wave", hoodie=True)
    sun(dr, rng, 1600, 180)
    return im

def scene_s18():
    rng = random.Random(118)
    im, dr = canvas()
    ground(dr, rng)
    # deux gros personnages dos à dos + sacs d'argent + éclair
    person(dr, rng, 780, 900, 1.7, pose="angry_fist", beard=True, angry=True)
    person(dr, rng, 1160, 900, 1.75, pose="angry_fist", cap="flat", beard=True, angry=True)
    lightning(dr, rng, 960, 560, 1.5)
    money(dr, rng, 420, 900, 1.0, n=3)
    money(dr, rng, 1520, 900, 1.0, n=3)
    broken_heart(dr, rng, 970, 250, 1.0)
    cloud(dr, rng, 300, 190, 1.0)
    cloud(dr, rng, 1620, 170, 0.9)
    return im

def scene_s19():
    rng = random.Random(119)
    im, dr = canvas()
    ground(dr, rng, 940)
    # collage récap : botte, trophée, tombe, argent, médaille, coeur brisé, graphique
    boot(dr, rng, 280, 940, 1.0, stripes=3, lw=7)
    trophy(dr, rng, 600, 940, 0.9)
    tomb(dr, rng, 940, 940, 0.9, round_top=False)
    money(dr, rng, 1240, 940, 0.8, n=3)
    medal(dr, rng, 1520, 900, 0.9)
    broken_heart(dr, rng, 1760, 880, 0.7)
    chart(dr, rng, 620, 500, 0.7, up=True)
    river(dr, rng, 1080, 1180, 380, 560)
    person(dr, rng, 1560, 560, 0.8, pose="wave", hoodie=True)
    # héros au centre
    person(dr, rng, 990, 990, 0.95, pose="wave", hoodie=True)
    return im

def scene_s20():
    rng = random.Random(120)
    im, dr = canvas()
    ground(dr, rng)
    # ville derrière : maisons + église + rivière
    house(dr, rng, 320, 640, 0.9)
    house(dr, rng, 560, 600, 0.7)
    house(dr, rng, 1450, 640, 0.9, spire=True)
    house(dr, rng, 1660, 600, 0.7)
    river(dr, rng, 900, 1000, 400, 700)
    bridge(dr, rng, 950, 380, 0.9)
    sun(dr, rng, 200, 200)
    birds(dr, rng, 1300, 230)
    # héros grande forme, salue le spectateur
    person(dr, rng, 960, 980, 1.9, pose="wave", hoodie=True, smile=True)
    boot(dr, rng, 300, 960, 0.9, stripes=3, lw=7)
    medal(dr, rng, 1650, 900, 0.8)
    return im

SCENE_FNS = {
    "s01": scene_s01, "s02": scene_s02, "s03": scene_s03, "s04": scene_s04,
    "s05": scene_s05, "s06": scene_s06, "s07": scene_s07, "s08": scene_s08,
    "s09": scene_s09, "s10": scene_s10, "s11": scene_s11, "s12": scene_s12,
    "s13": scene_s13, "s14": scene_s14, "s15": scene_s15, "s16": scene_s16,
    "s17": scene_s17, "s18": scene_s18, "s19": scene_s19, "s20": scene_s20,
}

if __name__ == "__main__":
    os.makedirs("images", exist_ok=True)
    for k, fn in SCENE_FNS.items():
        im = fn()
        im.save(f"images/{k}.jpg", quality=92)
        print(k, "ok", flush=True)
    print("done")
