#!/usr/bin/env python3
"""Images stickman — Pattaya / Thaïlande (specs génériques sur sticklib + props locaux)."""
from sticklib import render_all, jline, jcircle, jrect, W, H
import sticklib
import random


# ------------------------- props locaux (enregistrés dans sticklib.PROPS) ----
def palm(dr, rng, x, y, s=1.0, lw=7):
    """Palmier : tronc courbé + palmes."""
    top = (x + 38 * s, y - 190 * s)
    jline(dr, [(x, y), (x + 10 * s, y - 70 * s), (x + 24 * s, y - 140 * s), top], rng, max(6, int(lw * s)))
    for ang in ((-1.0, -0.4), (-0.5, -1.0), (0.4, -0.9), (1.0, -0.3), (1.3, 0.3)):
        jline(dr, [top, (top[0] + ang[0] * 70 * s, top[1] + ang[1] * 46 * s)], rng, max(5, int(6 * s)))
    jcircle(dr, (top[0], top[1] + 18 * s), 9 * s, rng, max(4, int(5 * s)))


def jetski(dr, rng, x, y, s=1.0, lw=7):
    """Jet-ski simple, posé sur la ligne (x, y)."""
    jline(dr, [(x - 90 * s, y), (x - 60 * s, y - 30 * s), (x + 80 * s, y - 30 * s), (x + 100 * s, y)], rng, max(6, int(lw * s)))
    jline(dr, [(x - 40 * s, y - 30 * s), (x - 20 * s, y - 66 * s), (x + 30 * s, y - 66 * s)], rng, max(5, int(6 * s)))
    jline(dr, [(x - 20 * s, y - 66 * s), (x + 6 * s, y - 30 * s)], rng, max(5, int(6 * s)))


def neon(dr, rng, x, y, s=1.0, lw=6):
    """Enseigne néon sur poteau (Walking Street)."""
    h = 150 * s
    jline(dr, [(x, y), (x, y - h)], rng, max(6, int(7 * s)))
    jrect_ = jrect(dr, x - 46 * s, y - h - 44 * s, x + 46 * s, y - h, rng, max(5, int(lw * s)))
    # rayons lumineux stylisés
    for dx in (-30, 0, 30):
        jline(dr, [(x + dx * s, y - h - 8 * s), (x + dx * s, y - h - 36 * s)], rng, max(3, int(4 * s)))


def temple(dr, rng, x, y, s=1.0, lw=7):
    """Temple thaïlandais : base + toits pointus superposés."""
    jline(dr, [(x - 110 * s, y), (x + 110 * s, y)], rng, max(6, int(lw * s)))
    for i, (w, h) in enumerate(((100, 90), (66, 76), (34, 62))):
        y0 = y - i * 0  # dessiné en cascade
    yb = y
    for w, h in ((100, 90), (66, 76), (34, 62)):
        jline(dr, [(x - w * s, yb), (x - w * s * 0.62, yb - h * s), (x + w * s * 0.62, yb - h * s),
                   (x + w * s, yb)], rng, max(5, int(lw * s)))
        yb -= h * s
    jline(dr, [(x, yb - 30 * s), (x, yb)], rng, max(5, int(6 * s)))
    jcircle(dr, (x, yb - 36 * s), 7 * s, rng, max(4, int(5 * s)))


def sand(dr, rng, x0, x1, y):
    """Traits de sable : ligne de plage (mer au-dessus)."""
    jline(dr, [(x0, y), (x1, y)], rng, 9, 4.0)
    for xx in range(x0 + 40, x1 - 40, 120):
        jline(dr, [(xx, y + 16), (xx + 46, y + 16)], rng, 5, 3.0)


def sea(dr, rng, x0, x1, y):
    """Mer : vaguelettes horizontales."""
    for i in range(4):
        yy = y + 26 * i
        for xx in range(x0 + 30, x1 - 60, 170):
            jline(dr, [(xx + (i % 2) * 50, yy), (xx + 70 + (i % 2) * 50, yy)], rng, 6, 3.0)


G = 880
for p in (palm, jetski, neon, temple, sand, sea):
    sticklib.PROPS[p.__name__] = p

SPECS = {
    # s01 hook : plage, palmiers, barques, héros
    "s01": {"sky": [("sun", 1650, 180), ("birds", 1150, 240)],
            "mid": [("sea", 60, 1240, 780), ("palm", 320, 880, 1.1), ("palm", 500, 880, 0.85),
                    ("boat", 900, 830, 0.9)],
            "chars": [{"x": 1350, "y": 900, "s": 1.15, "pose": "celebrate", "cap": "flat", "smile": True}],
            "hero": (1700, 930, 1.05, "wave")},

    # s02 village de pêcheurs 1959 + avion militaire (nuage + oiseaux)
    "s02": {"sky": [("cloud", 1500, 170, 1.2), ("birds", 700, 220)],
            "mid": [("sea", 60, 700, 800), ("boat", 400, 800, 0.8), ("house", 1050, 700, 0.85),
                    ("house", 1500, 700, 0.75)],
            "chars": [{"x": 850, "y": 880, "s": 1.2, "pose": "carry"}],
            "hero": (1700, 930, 1.0, "wave")},

    # s03 boom hôtels : immeubles + grues (arch) + parasol
    "s03": {"sky": [("sun", 250, 190)],
            "mid": [("arch", 960, 880, 1.1), ("house", 400, 680, 0.9), ("house", 1600, 680, 0.9),
                    ("flag", 700, 720, 0.8)],
            "chars": [{"x": 1250, "y": 900, "s": 1.2, "pose": "point", "cap": "cap"}],
            "hero": (550, 940, 1.0, "wave")},

    # s04 Walking Street : néons, foule, héros au milieu
    "s04": {"sky": [("moon", 300, 180)],
            "mid": [("neon", 350, 880, 1.1), ("neon", 700, 880, 0.9), ("neon", 1500, 880, 1.0)],
            "chars": [{"x": 950, "y": 920, "s": 1.2, "pose": "walk"}, {"x": 1150, "y": 920, "s": 1.15, "pose": "walk"},
                      {"x": 1300, "y": 920, "s": 1.1, "pose": "celebrate", "smile": True}],
            "hero": (600, 940, 1.0, "wave")},

    # s05 prix d'étranger : stand, billets, étiquette (paper)
    "s05": {"mid": [("table", 950, 900, 1.0, 420, 170), ("paper", 950, 690, 1.5), ("money", 1350, 880, 0.9, 2)],
            "chars": [{"x": 600, "y": 920, "s": 1.2, "pose": "stand", "apron": True, "smile": True}],
            "sky": [("sun", 1600, 190)], "hero": (1750, 940, 0.95, "wave")},

    # s06 retraité villa piscine : maison + palmier + héros
    "s06": {"mid": [("house", 1250, 700, 1.15), ("palm", 500, 880, 1.0)],
            "chars": [{"x": 800, "y": 920, "s": 1.2, "pose": "celebrate", "glasses": True, "cap": "flat", "smile": True}],
            "sky": [("sun", 1650, 180), ("birds", 950, 230)], "hero": (1650, 940, 1.0, "wave")},

    # s07 arnaque jet-ski : jet-ski + fâchés + éclair
    "s07": {"mid": [("jetski", 950, 900, 1.2), ("money", 1400, 880, 0.9, 2), ("lightning", 450, 320, 0.9)],
            "chars": [{"x": 1300, "y": 920, "s": 1.2, "pose": "angry_fist", "angry": True},
                      {"x": 620, "y": 920, "s": 1.15, "pose": "angry_fist", "angry": True, "glasses": True}],
            "sky": [("cloud", 400, 170, 1.2)], "hero": (200, 940, 0.9, "wave")},

    # s08 influenceur : drone (star) + ordinateur + selfie
    "s08": {"mid": [("table", 950, 900, 0.9, 340, 150), ("phone", 950, 730, 1.3), ("star", 1250, 320, 1.1)],
            "chars": [{"x": 550, "y": 920, "s": 1.2, "pose": "celebrate", "glasses": True, "cap": "flat", "smile": True}],
            "sky": [("sun", 300, 190)], "hero": (1600, 940, 1.0, "wave")},

    # s09 COVID ville fantôme : néons éteints, ruelle vide, une seule silhouette
    "s09": {"sky": [("moon", 1500, 170), ("cloud", 400, 200, 1.1)],
            "mid": [("neon", 500, 880, 1.0), ("neon", 1400, 880, 0.9)],
            "chars": [{"x": 950, "y": 920, "s": 1.15, "pose": "walk", "cap": "cap"}],
            "hero": (300, 940, 0.95, "wave")},

    # s10 retour en force : foule, parasols, immeubles, usine (eaux usées)
    "s10": {"mid": [("arch", 1500, 880, 1.0), ("palm", 300, 880, 0.9), ("ball", 1150, 860, 0.8)],
            "chars": [{"x": 600, "y": 920, "s": 1.15, "pose": "walk"}, {"x": 800, "y": 920, "s": 1.15, "pose": "celebrate", "smile": True},
                      {"x": 1000, "y": 920, "s": 1.15, "pose": "walk", "cap": "cap"}, {"x": 1250, "y": 920, "s": 1.1, "pose": "point"}],
            "bg": [("factory", 1700, 620, 0.8)], "hero": (200, 940, 0.9, "wave")},

    # s11 vraie ville : temple + marché + écoliers
    "s11": {"sky": [("sun", 250, 180), ("birds", 1300, 220)],
            "mid": [("temple", 900, 780, 1.05), ("palm", 1500, 880, 0.95), ("ball", 600, 860, 0.7)],
            "chars": [{"x": 1300, "y": 920, "s": 1.1, "pose": "walk"}, {"x": 1420, "y": 920, "s": 1.05, "pose": "walk"}],
            "hero": (1700, 940, 1.0, "wave")},

    # s12 leçon : miroir (paper) + étoiles + héros pensif
    "s12": {"sky": [("star", 350, 200), ("star", 1500, 170), ("star", 950, 140)],
            "mid": [("paper", 950, 470, 1.5)],
            "chars": [{"x": 600, "y": 920, "s": 1.2, "pose": "stand", "glasses": True, "cap": "flat"}],
            "hero": (1400, 940, 1.05, "wave")},

    # s13 récap : podium + trophée + palmier + jet-ski
    "s13": {"sky": [("sun", 1650, 180), ("birds", 700, 230)],
            "mid": [("podium", 960, 900, 1.05), ("trophy", 960, 650, 0.85), ("palm", 400, 880, 0.95),
                    ("jetski", 1450, 900, 0.85)],
            "chars": [{"x": 960, "y": 710, "s": 1.1, "pose": "celebrate", "cap": "flat", "smile": True}],
            "hero": (250, 940, 1.0, "wave")},

    # s14 tagline : héros + néons + palmiers + soleil couchant
    "s14": {"sky": [("sun", 1550, 250), ("birds", 1000, 240)],
            "mid": [("palm", 400, 880, 1.05), ("palm", 600, 880, 0.8), ("neon", 1200, 880, 0.9)],
            "chars": [{"x": 900, "y": 920, "s": 1.1, "pose": "wave", "smile": True}],
            "hero": (1550, 940, 1.05, "wave")},
}

if __name__ == "__main__":
    render_all(SPECS)
