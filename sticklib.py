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


# ------------------------------------------------------------------ scènes génériques
def scene(spec, seed):
    """spec = dict(ground=?, sky=[("sun",x,y),...], bg=[...], mid=[...], chars=[dicts], hero=(x,y,s,pose))"""
    rng = random.Random(seed)
    im = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(im)
    ground(dr, rng, spec.get("ground", GROUND))
    for el in spec.get("sky", []):
        PROPS[el[0]](dr, rng, *el[1:])
    for el in spec.get("bg", []):
        PROPS[el[0]](dr, rng, *el[1:])
    for el in spec.get("mid", []):
        PROPS[el[0]](dr, rng, *el[1:])
    for c in spec.get("chars", []):
        person(dr, rng, **c)
    h = spec.get("hero")
    if h:
        person(dr, rng, x=h[0], y=h[1], s=h[2], pose=h[3], hoodie=True,
               smile=spec.get("hero_smile", True))
    return im

def render_all(specs, outdir="images"):
    """specs = {sid: spec}"""
    import os
    os.makedirs(outdir, exist_ok=True)
    for sid, spec in specs.items():
        im = scene(spec, int(''.join(ch for ch in sid if ch.isdigit()) or 1) * 7)
        im.save(f"{outdir}/{sid}.jpg", quality=92)
        print(sid, "ok", flush=True)
    print("done")


# ------------------------------------------------------------- props extras
def bottle(dr, rng, x, y, s=1.0, lw=7):
    jrect(dr, x - 8 * s, y - 170 * s, x + 8 * s, y - 130 * s, rng, lw)          # goulot
    jrect(dr, x - 12 * s, y - 178 * s, x + 12 * s, y - 164 * s, rng, lw)        # bouchon
    dr.arc([x - 34 * s, y - 150 * s, x + 34 * s, y - 70 * s], 180, 360, fill=INK, width=lw)
    jrect(dr, x - 34 * s, y - 110 * s, x + 34 * s, y, rng, lw, radius=16 * s)
    jline(dr, [(x - 34 * s, y - 110 * s), (x - 34 * s, y)], rng, lw)
    jline(dr, [(x + 34 * s, y - 110 * s), (x + 34 * s, y)], rng, lw)

def can(dr, rng, x, y, s=1.0, lw=7):
    jrect(dr, x - 40 * s, y - 110 * s, x + 40 * s, y, rng, lw, radius=14 * s)
    dr.ellipse([x - 40 * s, y - 122 * s, x + 40 * s, y - 98 * s], outline=INK, width=lw)
    jline(dr, [(x - 12 * s, y - 110 * s), (x + 16 * s, y - 110 * s)], rng, max(3, int(4 * s)))

def megaphone(dr, rng, x, y, s=1.0, lw=7):
    dr.polygon([(x - 70 * s, y - 10 * s), (x + 50 * s, y - 55 * s), (x + 50 * s, y + 45 * s)],
               outline=INK, width=lw)
    jrect(dr, x - 92 * s, y - 24 * s, x - 64 * s, y + 14 * s, rng, lw, radius=8 * s)
    for r in (28, 46, 64):
        dr.arc([x + 40 * s, y - r, x + 40 * s + 2 * r, y + r], -45, 45, fill=INK, width=5)

def gift(dr, rng, x, y, s=1.0, lw=7):
    jrect(dr, x - 60 * s, y - 80 * s, x + 60 * s, y, rng, lw)
    jline(dr, [(x, y - 80 * s), (x, y)], rng, max(4, int(6 * s)))
    jline(dr, [(x - 60 * s, y - 40 * s), (x + 60 * s, y - 40 * s)], rng, max(4, int(6 * s)))
    for sgn in (-1, 1):
        dr.arc([x - 26 * s + sgn * 26 * s, y - 116 * s, x + 26 * s + sgn * 26 * s, y - 72 * s],
               0, 360, fill=INK, width=6)

def calculator(dr, rng, x, y, s=1.0, lw=6):
    jrect(dr, x - 55 * s, y - 90 * s, x + 55 * s, y, rng, lw, radius=10 * s)
    jrect(dr, x - 40 * s, y - 76 * s, x + 40 * s, y - 50 * s, rng, max(3, int(4 * s)))
    for r in range(3):
        for c in range(4):
            jrect(dr, x - 40 * s + c * 22 * s, y - 42 * s + r * 16 * s,
                  x - 24 * s + c * 22 * s, y - 30 * s + r * 16 * s, rng, max(2, int(3 * s)))

def hourglass(dr, rng, x, y, s=1.0, lw=7):
    jline(dr, [(x - 60 * s, y - 130 * s), (x + 60 * s, y - 130 * s)], rng, lw)
    jline(dr, [(x - 60 * s, y), (x + 60 * s, y)], rng, lw)
    jline(dr, [(x - 50 * s, y - 130 * s), (x, y - 60 * s), (x + 50 * s, y - 130 * s)], rng, lw)
    jline(dr, [(x - 50 * s, y), (x, y - 60 * s), (x + 50 * s, y)], rng, lw)
    for i in range(4):
        dr.ellipse([x - 6 + i * 3, y - 20 * s - i * 12 * s, x + 6 + i * 3, y - 12 * s - i * 12 * s],
                   fill=INK)

def ipod(dr, rng, x, y, s=1.0, lw=7):
    jrect(dr, x - 55 * s, y - 110 * s, x + 55 * s, y, rng, lw, radius=14 * s)
    jrect(dr, x - 36 * s, y - 94 * s, x + 36 * s, y - 56 * s, rng, max(3, int(4 * s)))
    jcircle(dr, (x, y - 30 * s), 24 * s, rng, max(4, int(6 * s)), amp=1)

def milkshake(dr, rng, x, y, s=1.0, lw=7):
    dr.polygon([(x - 36 * s, y), (x + 36 * s, y), (x + 26 * s, y - 80 * s), (x - 26 * s, y - 80 * s)],
               outline=INK, width=lw)
    dr.arc([x - 34 * s, y - 116 * s, x + 34 * s, y - 60 * s], 0, 360, fill=INK, width=lw)
    jline(dr, [(x + 10 * s, y - 110 * s), (x + 34 * s, y - 160 * s)], rng, max(4, int(6 * s)))

def fries(dr, rng, x, y, s=1.0, lw=7):
    dr.polygon([(x - 50 * s, y - 60 * s), (x + 50 * s, y - 60 * s), (x + 38 * s, y), (x - 38 * s, y)],
               outline=INK, width=lw)
    for i in range(5):
        jline(dr, [(x - 40 * s + i * 20 * s, y - 60 * s), (x - 34 * s + i * 20 * s, y - 120 * s)],
              rng, max(4, int(7 * s)))

def burger(dr, rng, x, y, s=1.0, lw=7):
    dr.arc([x - 55 * s, y - 90 * s, x + 55 * s, y - 10 * s], 180, 360, fill=INK, width=lw)
    jline(dr, [(x - 55 * s, y - 50 * s), (x + 55 * s, y - 50 * s)], rng, lw)
    jrect(dr, x - 50 * s, y - 50 * s, x + 50 * s, y - 24 * s, rng, max(4, int(6 * s)))
    dr.arc([x - 55 * s, y - 30 * s, x + 55 * s, y + 30 * s], 0, 180, fill=INK, width=lw)

def brick(dr, rng, x, y, s=1.0, lw=7):
    jrect(dr, x - 90 * s, y - 50 * s, x + 90 * s, y, rng, lw, radius=6 * s)
    for i in range(3):
        jrect(dr, x - 66 * s + i * 60 * s, y - 74 * s, x - 30 * s + i * 60 * s, y - 50 * s,
              rng, max(3, int(5 * s)))

def arch(dr, rng, x, y, s=1.0, lw=10):
    dr.arc([x - 120 * s, y - 170 * s, x + 10 * s, y + 30 * s], 180, 360, fill=INK, width=lw)
    dr.arc([x - 10 * s, y - 170 * s, x + 120 * s, y + 30 * s], 180, 360, fill=INK, width=lw)

def car(dr, rng, x, y, s=1.0, lw=7):
    jline(dr, [(x - 110 * s, y - 30 * s), (x - 80 * s, y - 70 * s), (x + 60 * s, y - 70 * s),
               (x + 100 * s, y - 30 * s)], rng, lw)
    jline(dr, [(x - 110 * s, y - 30 * s), (x + 100 * s, y - 30 * s)], rng, lw)
    jline(dr, [(x - 110 * s, y - 30 * s), (x - 110 * s, y)], rng, lw)
    jline(dr, [(x + 100 * s, y - 30 * s), (x + 100 * s, y)], rng, lw)
    for dx in (-62 * s, 58 * s):
        jcircle(dr, (x + dx, y), 24 * s, rng, lw, fill=(255, 255, 255), n=14)

def paper(dr, rng, x, y, s=1.0, lw=5):
    jrect(dr, x - 50 * s, y - 70 * s, x + 50 * s, y, rng, lw)
    for i in range(3):
        jline(dr, [(x - 34 * s, y - 52 * s + i * 18 * s), (x + 20 * s, y - 52 * s + i * 18 * s)],
              rng, max(2, int(3 * s)))

def apple(dr, rng, x, y, s=1.0, lw=7):
    jcircle(dr, (x, y - 55 * s), 55 * s, rng, lw, amp=3)
    jline(dr, [(x, y - 110 * s), (x + 6 * s, y - 140 * s)], rng, lw)
    dr.ellipse([x + 6 * s, y - 150 * s, x + 44 * s, y - 128 * s], outline=INK, width=5)
    dr.arc([x - 6 * s, y - 110 * s, x + 46 * s, y - 60 * s], 250, 90, fill=INK, width=6)

def bulb(dr, rng, x, y, s=1.0, lw=7):
    jcircle(dr, (x, y - 80 * s), 50 * s, rng, lw)
    jrect(dr, x - 22 * s, y - 36 * s, x + 22 * s, y, rng, max(4, int(6 * s)))
    for a in range(30, 150, 30):
        rad = math.radians(a)
        jline(dr, [(x + 66 * s * math.cos(rad), y - 80 * s - 66 * s * math.sin(rad)),
                   (x + 88 * s * math.cos(rad), y - 80 * s - 88 * s * math.sin(rad))], rng, 5)

def note(dr, rng, x, y, s=1.0, lw=6):
    jline(dr, [(x, y), (x, y - 70 * s)], rng, lw)
    dr.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], fill=INK)
    jline(dr, [(x, y - 70 * s), (x + 30 * s, y - 56 * s)], rng, lw)

def star(dr, rng, x, y, s=1.0, lw=6):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 70 * s if i % 2 == 0 else 28 * s
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    jline(dr, pts + [pts[0]], rng, lw)

def vault(dr, rng, x, y, s=1.0, lw=8):
    jrect(dr, x - 110 * s, y - 150 * s, x + 110 * s, y, rng, lw)
    jcircle(dr, (x, y - 75 * s), 55 * s, rng, lw)
    jcircle(dr, (x, y - 75 * s), 20 * s, rng, max(4, int(6 * s)), amp=1)
    jline(dr, [(x, y - 55 * s), (x, y - 20 * s)], rng, 6)

def boat(dr, rng, x, y, s=1.0, lw=7):
    dr.polygon([(x - 120 * s, y - 50 * s), (x + 120 * s, y - 50 * s), (x + 70 * s, y), (x - 70 * s, y)],
               outline=INK, width=lw)
    jline(dr, [(x, y - 50 * s), (x, y - 150 * s)], rng, lw)
    dr.polygon([(x, y - 150 * s), (x + 80 * s, y - 90 * s), (x, y - 90 * s)], outline=INK, width=6)

PROPS = {k: v for k, v in list(globals().items())
         if callable(v) and not k.startswith("_")
         and k not in ("random", "math", "Image", "ImageDraw", "scene", "render_all", "person")}
