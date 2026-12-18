"""Rend les mini-vidéos animées (interludes) : héros stickman dessiné en PIL
qui parle / cligne / salue, bulle de dialogue et accessoire en scène.
Version Adidas : 6 interludes, nouveaux accessoires."""
import math, os, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 25
FONT = "fonts/DejaVuSans-Bold.ttf"

INTERLUDES = {
    "i01": {"line": "HUMILIER AUX JO DE 36",  "sub": "pas mal comme origine story",      "accessory": "medal",   "sidekick": False},
    "i02": {"line": "UNE INSULTE, DES MILLIARDS", "sub": "deux mots. deux. mots.",       "accessory": "heart",   "sidekick": True},
    "i03": {"line": "TROIS MÈTRES D'EAU",     "sub": "et plus jamais un mot",            "accessory": "scissors","sidekick": False},
    "i04": {"line": "DES CRAMPONS VISSÉS",    "sub": "le secret du miracle",             "accessory": "studs",   "sidekick": False},
    "i05": {"line": "LES DEUX BOUTS DU CIMETIÈRE", "sub": "même morts, pas d'accord",    "accessory": "flower",  "sidekick": False},
    "i06": {"line": "UN FRANC SYMBOLIQUE",    "sub": "la baguette la moins chère de Paris", "accessory": "coin",  "sidekick": True},
}

def pastel_bg(dr, t):
    top = (215, 234, 250); bot = (250, 244, 228)
    for y in range(H):
        k = y / H
        c = tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3))
        dr.line([(0, y), (W, y)], fill=c)
    for i in range(4):
        cx = (150 + i * 330 + 40 * math.sin(t * 0.5 + i)) % (W + 200) - 100
        cy = 90 + (i % 2) * 60 + 25 * math.cos(t * 0.4 + i * 1.7)
        r = 28 + 8 * (i % 3)
        col = [(255, 214, 214), (255, 233, 178), (203, 233, 255), (208, 240, 214)][i]
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    dr.line([(0, 590), (W, 590)], fill=(120, 120, 130), width=6)
    dr.rectangle([0, 590, W, H], fill=(238, 232, 214))

def character(dr, cx, base_y, s, t, talking=True, hoodie=(52, 108, 217), tee=(255, 208, 40),
              blink_cycle=2.6, wave=True, name=None):
    bob = math.sin(t * 3.0) * 6 * s
    hy = base_y - 210 * s + bob
    hr = 78 * s
    ny = hy + hr + 150 * s
    dr.line([(cx, ny), (cx - 34 * s, base_y)], fill=(20, 20, 25), width=max(4, int(7 * s)))
    dr.line([(cx, ny), (cx + 34 * s, base_y)], fill=(20, 20, 25), width=max(4, int(7 * s)))
    top_y = hy + hr + 10 * s
    dr.line([(cx, top_y), (cx, ny)], fill=(20, 20, 25), width=max(4, int(8 * s)))
    dr.rounded_rectangle([cx - 40 * s, top_y + 6 * s, cx + 40 * s, ny - 4 * s], radius=14 * s,
                         fill=hoodie, outline=(20, 20, 25), width=max(3, int(6 * s)))
    dr.polygon([(cx - 20 * s, top_y + 4 * s), (cx + 20 * s, top_y + 4 * s), (cx, top_y + 38 * s)], fill=tee)
    shoulder = (cx - 36 * s, top_y + 16 * s)
    ang = (-0.95 + 0.45 * math.sin(t * 5.0)) if wave else (-0.35 + 0.06 * math.sin(t * 2.0))
    L = 95 * s
    hx = shoulder[0] - L * math.sin(-ang)
    hy2 = shoulder[1] - L * math.cos(ang)
    dr.line([shoulder, (hx, hy2)], fill=(20, 20, 25), width=max(4, int(7 * s)))
    dr.line([(cx + 36 * s, top_y + 16 * s), (cx + 78 * s, top_y + 80 * s)],
            fill=(20, 20, 25), width=max(4, int(7 * s)))
    dr.ellipse([cx - hr, hy - hr, cx + hr, hy + hr], fill=(255, 255, 255),
               outline=(20, 20, 25), width=max(5, int(8 * s)))
    blink = (t % blink_cycle) < 0.12
    for dx in (-26 * s, 26 * s):
        ex, ey = cx + dx, hy - 10 * s
        if not blink:
            r = 5 * s
            dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(20, 20, 25))
        else:
            dr.line([(ex - 6 * s, ey), (ex + 6 * s, ey)], fill=(20, 20, 25), width=max(3, int(5 * s)))
    mo = 2 + (9 + 6 * math.sin(t * 11.0)) * (1.0 if talking else 0.0)
    dr.ellipse([cx - 10 * s, hy + 20 * s - mo * s / 2, cx + 10 * s, hy + 20 * s + mo * s / 2],
               fill=(20, 20, 25))
    if name:
        f = ImageFont.truetype(FONT, int(26 * s))
        tb = dr.textbbox((0, 0), name, font=f)
        tw = tb[2] - tb[0]
        nx, ny2 = cx, base_y + 22 * s
        dr.rounded_rectangle([nx - tw/2 - 16*s, ny2 - 26*s, nx + tw/2 + 16*s, ny2 + 26*s],
                             radius=14*s, fill=(255, 255, 255), outline=(15, 15, 20), width=max(3, int(5*s)))
        dr.text((nx - tw/2, ny2 - (tb[3] - tb[1])/2 - tb[1]), name, font=f, fill=(20, 20, 25))

def speech_bubble(dr, cx, cy, line, sub, t):
    k = min(1.0, t / 0.5)
    sc = 0.7 + 0.3 * (1 + 0.35 * math.sin(min(1.0, t/0.5) * math.pi * 2.2)) if k < 1 else 1.0
    f1 = ImageFont.truetype(FONT, 44)
    f2 = ImageFont.truetype("fonts/DejaVuSans.ttf", 28)
    b1 = dr.textbbox((0, 0), line, font=f1); w1 = b1[2]-b1[0]
    b2 = dr.textbbox((0, 0), sub, font=f2);  w2 = b2[2]-b2[0]
    bw = max(w1, w2) + 60; bh = 96
    x0, y0 = cx - bw/2*sc, cy - bh/2*sc
    x1, y1 = cx + bw/2*sc, cy + bh/2*sc
    if k < 1:
        cxm, cym = (x0+x1)/2, (y0+y1)/2
        x0 = cxm - (cxm-x0)*sc; x1 = cxm + (x1-cxm)*sc
        y0 = cym - (cym-y0)*sc; y1 = cym + (y1-cym)*sc
    dr.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=(255, 255, 255),
                         outline=(15, 15, 20), width=7)
    dr.polygon([(cx-26, y1-2), (cx+30, y1-2), (cx-6, y1+34)], fill=(255, 255, 255),
               outline=(15, 15, 20))
    dr.rectangle([cx-24, y1-6, cx+28, y1+4], fill=(255, 255, 255))
    if k >= 0.55:
        dr.text((cx - w1/2, (y0+y1)/2 - 38), line, font=f1, fill=(20, 20, 25))
        dr.text((cx - w2/2, (y0+y1)/2 + 10), sub, font=f2, fill=(90, 90, 100))

def accessory(dr, t, kind):
    cx, cy = W - 190, 180
    bob = 8 * math.sin(t * 3)
    if kind == "medal":
        dr.line([(cx - 40, cy - 90 + bob), (cx, cy - 30 + bob)], fill=(20, 20, 25), width=5)
        dr.line([(cx + 40, cy - 90 + bob), (cx, cy - 30 + bob)], fill=(20, 20, 25), width=5)
        dr.ellipse([cx - 44, cy - 30 + bob, cx + 44, cy + 58 + bob], fill=(255, 208, 40),
                   outline=(20, 20, 25), width=6)
        dr.ellipse([cx - 22, cy - 8 + bob, cx + 22, cy + 36 + bob], outline=(20, 20, 25), width=4)
    elif kind == "heart":
        dr.polygon([(cx, cy + 60 + bob), (cx - 70, cy), (cx - 46, cy - 60 + bob), (cx, cy - 30 + bob),
                    (cx + 46, cy - 60 + bob), (cx + 70, cy)], fill=(255, 255, 255), outline=(20, 20, 25))
        dr.line([(cx, cy - 30 + bob), (cx - 14, cy - 6), (cx + 10, cy + 16), (cx, cy + 60 + bob)],
                fill=(20, 20, 25), width=5)
    elif kind == "scissors":
        a = 6 * math.sin(t * 4)
        for sgn in (-1, 1):
            x2 = cx + sgn * 60
            y2 = cy - 50 + bob - sgn * a
            dr.line([(cx - sgn * 40, cy + 55 + bob), (x2, y2)], fill=(20, 20, 25), width=8)
            dr.ellipse([x2 - 16 - (sgn > 0) * 8, y2 - 20, x2 + 16, y2 + 14], outline=(20, 20, 25), width=6)
        dr.ellipse([cx - 8, cy - 10, cx + 8, cy + 8], fill=(20, 20, 25))
    elif kind == "studs":
        dr.line([(cx - 70, cy + 20 + bob), (cx - 40, cy - 40 + bob), (cx + 30, cy - 45 + bob),
                 (cx + 70, cy + 20 + bob)], fill=(20, 20, 25), width=8)
        dr.line([(cx - 70, cy + 20 + bob), (cx + 70, cy + 20 + bob)], fill=(20, 20, 25), width=8)
        for i in range(4):
            xx = cx - 50 + i * 32
            dr.line([(xx, cy + 20 + bob), (xx, cy + 40 + bob)], fill=(20, 20, 25), width=7)
            dr.line([(xx - 8, cy + 40 + bob), (xx + 8, cy + 40 + bob)], fill=(20, 20, 25), width=6)
    elif kind == "flower":
        sway = 6 * math.sin(t * 2.2)
        dr.line([(cx, cy + 70), (cx + sway, cy - 30)], fill=(20, 20, 25), width=6)
        for i in range(6):
            a = math.pi * 2 * i / 6 + 0.3 * math.sin(t * 2)
            px = cx + sway + 26 * math.cos(a)
            py = cy - 46 + 26 * math.sin(a)
            dr.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(255, 255, 255),
                       outline=(20, 20, 25), width=4)
        dr.ellipse([cx + sway - 13, cy - 59, cx + sway + 13, cy - 33], fill=(255, 208, 40),
                   outline=(20, 20, 25), width=4)
    elif kind == "coin":
        ang = t * 3
        rx = 46 * abs(math.cos(ang)) + 6
        dr.ellipse([cx - rx, cy - 46 + bob, cx + rx, cy + 46 + bob], fill=(255, 214, 90),
                   outline=(20, 20, 25), width=7)
        dr.line([(cx - rx * 0.5, cy + bob), (cx + rx * 0.5, cy + bob)], fill=(20, 20, 25), width=5)
    elif kind == "megaphone":
        dr.polygon([(cx - 50, cy - 6 + bob), (cx + 40, cy - 40 + bob), (cx + 40, cy + 34 + bob)],
                   fill=(255, 255, 255), outline=(20, 20, 25), width=7)
        dr.rounded_rectangle([cx - 78, cy - 16 + bob, cx - 52, cy + 12 + bob], radius=6,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        for r in (24, 40, 56):
            a2 = 4 * math.sin(t * 6)
            dr.arc([cx + 34, cy - r + bob, cx + 34 + 2 * r, cy + r + bob], -45 + a2, 45 + a2,
                   fill=(20, 20, 25), width=4)
    elif kind == "gift":
        dr.rounded_rectangle([cx - 52, cy - 56 + bob, cx + 52, cy + 46 + bob], radius=8,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=7)
        dr.line([(cx, cy - 56 + bob), (cx, cy + 46 + bob)], fill=(20, 20, 25), width=6)
        dr.line([(cx - 52, cy - 5 + bob), (cx + 52, cy - 5 + bob)], fill=(20, 20, 25), width=6)
        for sgn in (-1, 1):
            dr.arc([cx - 22 + sgn * 22, cy - 90 + bob, cx + 22 + sgn * 22, cy - 52 + bob],
                   0, 360, fill=(20, 20, 25), width=6)
    elif kind == "can":
        dr.rounded_rectangle([cx - 32, cy - 56 + bob, cx + 32, cy + 46 + bob], radius=10,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        dr.ellipse([cx - 32, cy - 64 + bob, cx + 32, cy - 48 + bob], outline=(20, 20, 25), width=5)
        dr.line([(cx - 10, cy - 56 + bob), (cx + 13, cy - 56 + bob)], fill=(20, 20, 25), width=3)
    elif kind == "milkshake":
        dr.polygon([(cx - 28, cy + 40 + bob), (cx + 28, cy + 40 + bob), (cx + 20, cy - 24 + bob),
                    (cx - 20, cy - 24 + bob)], fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        dr.arc([cx - 26, cy - 56 + bob, cx + 26, cy - 10 + bob], 0, 360, fill=(255, 255, 255),
               outline=(20, 20, 25), width=6)
        dr.line([(cx + 8, cy - 52 + bob), (cx + 26, cy - 96 + bob)], fill=(20, 20, 25), width=5)
    elif kind == "fries":
        dr.polygon([(cx - 40, cy - 30 + bob), (cx + 40, cy - 30 + bob), (cx + 30, cy + 46 + bob),
                    (cx - 30, cy + 46 + bob)], fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        for i in range(5):
            xx = cx - 32 + i * 16
            dr.line([(xx, cy - 30 + bob), (xx + 4, cy - 78 + bob - (i % 2) * 10)], fill=(20, 20, 25), width=7)
    elif kind == "house":
        sway = 4 * math.sin(t * 2)
        dr.polygon([(cx - 60, cy - 20 + sway), (cx, cy - 80 + sway), (cx + 60, cy - 20 + sway)],
                   fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        dr.rectangle([cx - 44, cy - 20 + sway, cx + 44, cy + 52 + sway], fill=(255, 255, 255),
                     outline=(20, 20, 25), width=6)
        dr.rectangle([cx - 12, cy + 6 + sway, cx + 12, cy + 52 + sway], outline=(20, 20, 25), width=5)
    elif kind == "money":
        for i in range(3):
            dr.rounded_rectangle([cx - 56, cy - 30 - i * 30 + bob, cx + 56, cy - i * 30 + bob],
                                 radius=8, fill=(255, 255, 255), outline=(20, 20, 25), width=5)
            dr.ellipse([cx - 10, cy - 22 - i * 30 + bob, cx + 10, cy - 8 - i * 30 + bob],
                       outline=(20, 20, 25), width=4)
    elif kind == "calculator":
        dr.rounded_rectangle([cx - 44, cy - 64 + bob, cx + 44, cy + 52 + bob], radius=8,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        dr.rectangle([cx - 32, cy - 52 + bob, cx + 32, cy - 34 + bob], outline=(20, 20, 25), width=4)
        for r in range(3):
            for c in range(4):
                dr.rectangle([cx - 32 + c * 17, cy - 28 + r * 26 + bob, cx - 20 + c * 17, cy - 18 + r * 26 + bob],
                             outline=(20, 20, 25), width=3)
    elif kind == "hourglass":
        dr.line([(cx - 48, cy - 70 + bob), (cx + 48, cy - 70 + bob)], fill=(20, 20, 25), width=6)
        dr.line([(cx - 48, cy + 56 + bob), (cx + 48, cy + 56 + bob)], fill=(20, 20, 25), width=6)
        dr.line([(cx - 40, cy - 70 + bob), (cx, cy + bob), (cx + 40, cy - 70 + bob)], fill=(20, 20, 25), width=6)
        dr.line([(cx - 40, cy + 56 + bob), (cx, cy + bob), (cx + 40, cy + 56 + bob)], fill=(20, 20, 25), width=6)
        for i in range(4):
            yy = cy + 42 - i * 12
            dr.ellipse([cx - 4, yy, cx + 4, yy + 6], fill=(20, 20, 25))
    elif kind == "ipod":
        dr.rounded_rectangle([cx - 40, cy - 64 + bob, cx + 40, cy + 52 + bob], radius=10,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        dr.rectangle([cx - 26, cy - 52 + bob, cx + 26, cy - 24 + bob], outline=(20, 20, 25), width=4)
        dr.ellipse([cx - 18, cy - 12 + bob, cx + 18, cy + 24 + bob], outline=(20, 20, 25), width=5)
    elif kind == "phone":
        a = 10 * math.sin(t * 4)
        dr.rounded_rectangle([cx - 28, cy - 52, cx + 28, cy + 52], radius=12,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=6)
        for r in (20, 38):
            dr.arc([cx + 28, cy - r, cx + 28 + 2 * r, cy + r], -60 + a, 20 + a, fill=(20, 20, 25), width=4)
    elif kind == "brick":
        tilt = 3 * math.sin(t * 2.5)
        dr.rounded_rectangle([cx - 66, cy - 30 + bob, cx + 66, cy + 26 + bob], radius=6,
                             fill=(255, 255, 255), outline=(20, 20, 25), width=7)
        for i in range(3):
            dr.rectangle([cx - 48 + i * 44, cy - 46 + bob, cx - 22 + i * 44, cy - 30 + bob],
                         fill=(255, 255, 255), outline=(20, 20, 25), width=5)
        dr.line([(cx - 66, cy + 26 + bob), (cx - 60, cy + 34 + tilt)], fill=(20, 20, 25), width=5)
    elif kind == "chartdown":
        pts = [(cx - 60, cy - 40), (cx - 25, cy - 18), (cx + 5, cy - 2), (cx + 40, cy + 30)]
        for i in range(len(pts) - 1):
            k = t % 1.2 / 1.2
            dr.line([pts[i], pts[i + 1]], fill=(20, 20, 25), width=8)
        dr.line([(cx - 60, cy + 46), (cx + 60, cy + 46)], fill=(20, 20, 25), width=5)
        px, py = pts[-1]
        dr.polygon([(px, py), (px - 18, py - 4), (px - 8, py - 18)], fill=(20, 20, 25))
    elif kind == "star":
        rot = 0.25 * math.sin(t * 2)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5 + rot
            r = 60 if i % 2 == 0 else 24
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) + bob * 0.4))
        dr.polygon(pts, fill=(255, 214, 90), outline=(20, 20, 25), width=6)

def render(key, cfg):
    dur = wave.open(f"audio/{key}.wav")
    dur = dur.getnframes() / dur.getframerate() + 1.0
    n = int(dur * FPS)
    outdir = f"/tmp/iframes_{key}"
    os.makedirs(outdir, exist_ok=True)
    for i in range(n):
        t = i / FPS
        im = Image.new("RGB", (W, H), (240, 240, 240))
        dr = ImageDraw.Draw(im)
        pastel_bg(dr, t)
        accessory(dr, t, cfg["accessory"])
        if cfg["sidekick"]:
            character(dr, W//2 + 330, 640, 0.72, t + 0.7, hoodie=(60, 170, 90), tee=(240, 240, 240),
                      wave=False, blink_cycle=3.1, name="LE MÉCANO")
        character(dr, W//2 - (330 if cfg["sidekick"] else 0), 660, 1.0, t, name="LE GARS DE LA DÉRIVE")
        speech_bubble(dr, W//2, 150, cfg["line"], cfg["sub"], t)
        im.save(f"{outdir}/{i:04d}.jpg", quality=90)
    print(key, "frames:", n, "dur:", round(dur, 2), flush=True)
