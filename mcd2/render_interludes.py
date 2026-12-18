"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "8 MACHINES D'UN COUP",    "sub": "le vendeur a tout compris",           "accessory": "milkshake", "sidekick": False},
    "i02": {"line": "LE VRAI BUSINESS",        "sub": "un empire immobilier",                "accessory": "house",     "sidekick": True},
    "i03": {"line": "40 000 RESTAURANTS",      "sub": "70 millions de clients par jour",     "accessory": "fries",     "sidekick": False},
    "i04": {"line": "PAR ÉCRIT. TOUJOURS.",    "sub": "les royalties à vie, jamais payées",  "accessory": "money",     "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
