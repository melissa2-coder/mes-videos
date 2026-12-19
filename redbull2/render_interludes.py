"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "DONNER DES AILES",          "sub": "dans une canette",                 "accessory": "can",      "sidekick": False},
    "i02": {"line": "39 KM D'ALTITUDE",          "sub": "un saut = une pub mondiale",       "accessory": "star",     "sidekick": True},
    "i03": {"line": "TROIS FOIS PLUS CHER",      "sub": "exprès",                           "accessory": "money",    "sidekick": False},
    "i04": {"line": "INTERDIT EN FRANCE",        "sub": "et pourtant il y en a partout",    "accessory": "can",      "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
