"""Rend les mini-vidéos animées (interludes) : personnage-hôte dessiné en PIL
qui parle / cligne / salue, avec bulle de dialogue et accessoire en scène."""
import math, os, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 25
FONT = "fonts/DejaVuSans-Bold.ttf"

INTERLUDES = {
    "i01": {"line": "SALUT, C'EST RE-MOI !", "sub": "exit le bateau, place aux voitures", "accessory": "wheel",  "sidekick": False},
    "i02": {"line": "JAMAIS UNE HÉLICE",   "sub": "juste un drapeau bavarois",         "accessory": "flag",    "sidekick": False},
    "i03": {"line": "UN ŒUF À ROULETTES",  "sub": "ça a sauvé BMW. Vraiment.",         "accessory": "egg",     "sidekick": True},
    "i04": {"line": "VENDS UNE SENSATION", "sub": "pas un objet",                      "accessory": "heart",   "sidekick": False},
}

def pastel_bg(dr, t):
    # dégradé pastel vertical + cercles décoratifs lents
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
    dr.line([(0, 590), (W, 590)], fill=(120, 120, 130), width=6)  # sol
    dr.rectangle([0, 590, W, H], fill=(238, 232, 214))

def character(dr, cx, base_y, s, t, talking=True, hoodie=(52, 108, 217), tee=(255, 208, 40),
              blink_cycle=2.6, wave=True, name=None):
    """Dessine un personnage cartoon (grosse tête ronde, grands yeux). s = échelle."""
    bob = math.sin(t * 3.0) * 6 * s
    hy = base_y - 210 * s + bob          # centre tête
    hr = 105 * s                          # rayon tête
    # corps (sweat à capuche)
    bw, bh = 190 * s, 170 * s
    by = hy + hr + 8 * s
    dr.rounded_rectangle([cx - bw/2, by, cx + bw/2, by + bh + 60*s], radius=40*s,
                         fill=hoodie, outline=(15, 15, 20), width=max(4, int(7*s)))
    # t-shirt jaune (V au col)
    dr.polygon([(cx - 42*s, by), (cx + 42*s, by), (cx, by + 70*s)], fill=tee)
    # bras qui salue (gauche) — rotation oscillante
    shoulder = (cx - bw/2 + 10*s, by + 24*s)
    ang = (-0.9 + 0.45 * math.sin(t * 5.0)) if wave else (-0.55 + 0.06 * math.sin(t * 2.0))
    L = 120 * s
    hx = shoulder[0] + L * math.sin(ang)
    hy2 = shoulder[1] - L * math.cos(ang)
    dr.line([shoulder, (hx, hy2)], fill=hoodie, width=max(8, int(22*s)))
    dr.ellipse([hx - 16*s, hy2 - 16*s, hx + 16*s, hy2 + 16*s], fill=(255, 219, 172),
               outline=(15, 15, 20), width=max(3, int(6*s)))
    # bras droit posé
    dr.line([(cx + bw/2 - 10*s, by + 30*s), (cx + bw/2 + 34*s, by + 95*s)],
            fill=hoodie, width=max(8, int(22*s)))
    dr.ellipse([cx + bw/2 + 22*s - 15*s, by + 95*s - 15*s, cx + bw/2 + 22*s + 15*s, by + 95*s + 15*s],
               fill=(255, 219, 172), outline=(15, 15, 20), width=max(3, int(6*s)))
    # tête
    dr.ellipse([cx - hr, hy - hr, cx + hr, hy + hr], fill=(255, 219, 172),
               outline=(15, 15, 20), width=max(5, int(8*s)))
    # cheveux
    dr.pieslice([cx - hr, hy - hr, cx + hr, hy + hr], 180, 360,
                fill=(46, 38, 34), outline=(15, 15, 20), width=max(4, int(6*s)))
    dr.rectangle([cx - hr, hy - hr*0.45, cx + hr, hy - hr*0.15],
                 fill=(255, 219, 172))  # redescend le front
    dr.line([(cx - hr, hy - hr*0.45), (cx - hr, hy - hr*0.15)], fill=(15, 15, 20), width=max(4, int(6*s)))
    dr.line([(cx + hr, hy - hr*0.45), (cx + hr, hy - hr*0.15)], fill=(15, 15, 20), width=max(4, int(6*s)))
    # yeux (clignement)
    blink = (t % blink_cycle) < 0.12
    er = 40 * s
    for dx in (-48 * s, 48 * s):
        ex, ey = cx + dx, hy - 8 * s
        dr.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 255, 255),
                   outline=(15, 15, 20), width=max(4, int(7*s)))
        if not blink:
            pr = 13 * s
            px, py = ex + 6*s, ey + 4*s
            dr.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(10, 10, 14))
        else:
            dr.line([(ex - er*0.7, ey), (ex + er*0.7, ey)], fill=(10, 10, 14), width=max(4, int(8*s)))
    # bouche qui parle
    mo = 6 + (20 + 14 * math.sin(t * 11.0)) * (1.0 if talking else 0.0)
    dr.ellipse([cx - 34*s, hy + 38*s - mo*s/2, cx + 34*s, hy + 38*s + mo*s/2],
               fill=(140, 40, 45), outline=(15, 15, 20), width=max(4, int(6*s)))
    # étiquette prénom
    if name:
        f = ImageFont.truetype(FONT, int(26 * s))
        tb = dr.textbbox((0, 0), name, font=f)
        tw = tb[2] - tb[0]
        nx, ny = cx, by + bh + 78*s
        dr.rounded_rectangle([nx - tw/2 - 16*s, ny - 26*s, nx + tw/2 + 16*s, ny + 26*s],
                             radius=14*s, fill=(255, 255, 255), outline=(15, 15, 20), width=max(3, int(5*s)))
        dr.text((nx - tw/2, ny - (tb[3] - tb[1])/2 - tb[1]), name, font=f, fill=(20, 20, 25))

def speech_bubble(dr, cx, cy, line, sub, t):
    # apparition avec petit rebond
    k = min(1.0, t / 0.5)
    sc = 0.7 + 0.3 * (1 + 0.35 * math.sin(min(1.0, t/0.5) * math.pi * 2.2)) if k < 1 else 1.0
    f1 = ImageFont.truetype(FONT, 44)
    f2 = ImageFont.truetype("fonts/DejaVuSans.ttf", 28)
    b1 = dr.textbbox((0, 0), line, font=f1); w1 = b1[2]-b1[0]
    b2 = dr.textbbox((0, 0), sub, font=f2);  w2 = b2[2]-b2[0]
    bw = max(w1, w2) + 60; bh = 96
    x0, y0 = cx - bw/2*sc, cy - bh/2*sc
    x1, y1 = cx + bw/2*sc, cy + bh/2*sc
    if k < 1:  # pop-in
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
    if kind == "wheel":
        r = 60 + 6*math.sin(t*4)
        dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(30,30,36), outline=(15,15,20), width=6)
        dr.ellipse([cx-r*0.55, cy-r*0.55, cx+r*0.55, cy+r*0.55], fill=(230,230,235))
        for a in range(0, 360, 90):
            x = cx + r*0.5*math.cos(math.radians(a)); y = cy + r*0.5*math.sin(math.radians(a))
            dr.line([(cx,cy),(x,y)], fill=(30,30,36), width=8)
    elif kind == "flag":
        a = 8*math.sin(t*3)
        dr.line([(cx, cy-70), (cx, cy+70)], fill=(90,70,50), width=10)
        pts = [(cx, cy-60), (cx+95, cy-45+a), (cx, cy-20)]
        dr.polygon(pts, fill=(70, 120, 200))
    elif kind == "egg":
        bob = 10*math.sin(t*3)
        r = 62
        dr.ellipse([cx-r*0.8, cy-r+bob, cx+r*0.8, cy+r+bob], fill=(250, 246, 236),
                   outline=(15,15,20), width=6)
        dr.ellipse([cx-30, cy-20+bob, cx+10, cy+20+bob], fill=(255,208,40))
        dr.ellipse([cx-52, cy-40+bob, cx-20, cy-8+bob], fill=(255,214,214))
    elif kind == "heart":
        s = 1.0 + 0.08*math.sin(t*5)
        r = 46*s
        dr.polygon([(cx, cy+r*1.2), (cx-r*1.5, cy-r*0.2), (cx-r*0.9, cy-r*0.9),
                    (cx, cy-r*0.25), (cx+r*0.9, cy-r*0.9), (cx+r*1.5, cy-r*0.2)],
                   fill=(235, 70, 90))

def render(key, cfg):
    dur = wave.open(f"audio/{key}.wav")
    dur = dur.getnframes() / dur.getframerate() + 1.0  # + marge, l'audio sera paddy au build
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
    print(key, "frames:", n, "dur:", round(dur, 2))

for k, cfg in INTERLUDES.items():
    render(k, cfg)
