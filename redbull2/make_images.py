#!/usr/bin/env python3
"""Images stickman — Red Bull (specs génériques sur sticklib)."""
from sticklib import render_all, jline, jcircle, W, H
import sticklib
import random


# --- prop local : ballon d'hélium (Stratos) --------------------------------
def balloon(dr, rng, x, y, s=1.0, lw=7):
    """Grand ballon + nacelle + filin, ancré en (x, y) = sol de la nacelle."""
    r = 150 * s
    cy = y - 330 * s
    # filins
    for dx in (-r * 0.55, 0, r * 0.55):
        jline(dr, [(x + dx, cy), (x, y - 60 * s)], rng, max(4, int(4 * s)))
    # enveloppe
    jcircle(dr, (x, cy), r, rng, max(6, int(lw * s)))
    # bandes verticales
    for f in (-0.45, 0.45):
        jline(dr, [(x + f * r, cy - r * 0.88), (x + f * r * 1.6, cy)], rng, max(4, int(5 * s)))
        jline(dr, [(x + f * r * 1.6, cy), (x + f * r, cy + r * 0.88)], rng, max(4, int(5 * s)))
    # nacelle
    jline(dr, [(x - 34 * s, y - 60 * s), (x - 34 * s, y - 4 * s), (x + 34 * s, y - 4 * s),
               (x + 34 * s, y - 60 * s)], rng, max(5, int(6 * s)))


G = 880
sticklib.PROPS["balloon"] = balloon
SPECS = {
    # s01 hook : canette géante + héro
    "s01": {"mid": [("can", 950, 900, 2.4)], "sky": [("sun", 1700, 180), ("birds", 1250, 230)],
            "bg": [("house", 300, 640, 0.9), ("tree", 1500, 640, 0.9)],
            "hero": (1650, 930, 1.05, "wave")},

    # s02 1976 Thaïlande : Chaleo, pharmacie, camion
    "s02": {"bg": [("house", 320, 620, 1.0), ("tree", 1720, 640, 0.9)],
            "mid": [("table", 980, 900, 1.0, 460, 180), ("bottle", 900, 716, 1.0), ("bottle", 1060, 716, 0.8)],
            "chars": [{"x": 620, "y": 900, "s": 1.2, "pose": "stand", "apron": True, "glasses": True, "beard": True},
                      {"x": 1400, "y": 900, "s": 1.15, "pose": "carry", "cap": "cap"}],
            "hero": (1750, 940, 0.9, "wave")},

    # s03 Mateschitz jet lag : taxi + bouteille
    "s03": {"mid": [("car", 1150, 900, 1.1), ("bottle", 760, 880, 1.2)],
            "chars": [{"x": 480, "y": 900, "s": 1.2, "pose": "stand", "glasses": True, "cap": "flat"}],
            "sky": [("moon", 350, 200)], "hero": (1700, 930, 1.0, "wave")},

    # s04 deal 49/49 + lancement : poignée de main, canette
    "s04": {"mid": [("table", 980, 880, 0.9, 380, 160), ("can", 980, 716, 1.1), ("paper", 780, 730, 1.0)],
            "chars": [{"x": 500, "y": 900, "s": 1.2, "pose": "stand", "apron": True, "glasses": True, "beard": True},
                      {"x": 1420, "y": 900, "s": 1.25, "pose": "stand", "glasses": True}],
            "sky": [("sun", 300, 190)], "hero": (1750, 940, 0.95, "wave")},

    # s05 marketing : étudiants ambassadeurs, mégaphone, canettes gratuites
    "s05": {"mid": [("megaphone", 1150, 500, 1.3), ("can", 700, 900, 1.0), ("can", 860, 900, 0.9)],
            "chars": [{"x": 1050, "y": 920, "s": 1.2, "pose": "celebrate", "smile": True},
                      {"x": 1320, "y": 920, "s": 1.15, "pose": "carry", "smile": True}],
            "bg": [("house", 300, 640, 0.9)], "hero": (450, 940, 1.0, "wave")},

    # s06 sports extrêmes : falaise + plongeur + oiseaux
    "s06": {"sky": [("sun", 1600, 180), ("birds", 1000, 260), ("birds", 1180, 210)],
            "mid": [("flag", 500, 720, 0.9)],
            "chars": [{"x": 700, "y": 920, "s": 1.2, "pose": "celebrate", "smile": True},
                      {"x": 1250, "y": 920, "s": 1.2, "pose": "run"}],
            "hero": (1650, 940, 1.0, "wave")},

    # s07 Stratos : ballon + nacelle + sauteur
    "s07": {"sky": [("star", 300, 160), ("star", 700, 130), ("star", 1500, 170), ("star", 1900, 220)],
            "mid": [("balloon", 960, 700, 1.15)],
            "chars": [{"x": 400, "y": 920, "s": 1.15, "pose": "point", "cap": "flat", "glasses": True}],
            "ground": 900, "hero": (1650, 940, 1.0, "wave")},

    # s08 F1 : voiture de course + trophée
    "s08": {"mid": [("car", 900, 900, 1.6), ("trophy", 1500, 880, 1.0), ("flag", 350, 700, 0.9)],
            "chars": [{"x": 1350, "y": 920, "s": 1.2, "pose": "celebrate", "cap": "cap", "smile": True}],
            "sky": [("sun", 250, 190)], "hero": (550, 940, 1.0, "wave")},

    # s09 prix : canette + billets + graphique qui monte
    "s09": {"mid": [("can", 950, 880, 2.0), ("money", 1350, 880, 1.0, 3), ("chart", 500, 700, 0.8, True)],
            "chars": [{"x": 1550, "y": 900, "s": 1.2, "pose": "stand", "smile": True}],
            "sky": [("cloud", 400, 170, 1.1)], "hero": (250, 940, 0.95, "wave")},

    # s10 interdictions : barrière + éclair + bouche barrée (pancarte)
    "s10": {"bg": [("fence", 100, 600, 880), ("fence", 1350, 1800, 880)],
            "mid": [("paper", 960, 420, 1.6), ("lightning", 400, 300, 1.0)],
            "chars": [{"x": 1300, "y": 900, "s": 1.2, "pose": "angry_fist", "angry": True},
                      {"x": 1580, "y": 900, "s": 1.15, "pose": "angry_fist", "angry": True, "glasses": True}],
            "sky": [("cloud", 500, 170, 1.2)], "hero": (450, 940, 1.0, "wave")},

    # s11 aujourd'hui : globe + canettes + usine
    "s11": {"mid": [("globe", 480, 420, 1.0), ("can", 1150, 880, 1.2), ("can", 1320, 880, 1.0)],
            "bg": [("factory", 1650, 640, 0.9), ("flag", 250, 700, 0.9)],
            "chars": [{"x": 800, "y": 900, "s": 1.2, "pose": "walk", "cap": "cap"}],
            "hero": (1450, 940, 1.0, "wave")},

    # s12 leçon : héro + étoiles + note
    "s12": {"sky": [("star", 350, 200), ("star", 1550, 170), ("star", 950, 140), ("cloud", 1300, 260, 0.8)],
            "mid": [("note", 960, 480, 1.4)],
            "chars": [{"x": 600, "y": 920, "s": 1.2, "pose": "celebrate", "smile": True}],
            "hero": (1350, 940, 1.05, "wave")},

    # s13 récap : podium + trophée + canette + billets
    "s13": {"mid": [("podium", 960, 900, 1.1), ("trophy", 960, 640, 0.9), ("money", 500, 880, 0.9, 2),
                    ("can", 1450, 880, 1.1)],
            "chars": [{"x": 960, "y": 700, "s": 1.15, "pose": "celebrate", "cap": "flat", "smile": True}],
            "sky": [("sun", 1700, 180), ("birds", 700, 230)], "hero": (300, 940, 1.0, "wave")},

    # s14 tagline : héro + taureau (flag) + étoiles
    "s14": {"sky": [("sun", 1650, 190), ("birds", 1100, 240)],
            "mid": [("flag", 1250, 700, 1.0)],
            "chars": [{"x": 700, "y": 920, "s": 1.15, "pose": "celebrate", "smile": True},
                      {"x": 1000, "y": 920, "s": 1.1, "pose": "wave", "smile": True}],
            "hero": (1600, 940, 1.05, "wave")},
}

if __name__ == "__main__":
    render_all(SPECS)
