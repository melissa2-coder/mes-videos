"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "LA CALCULATRICE ET LE CAMION", "sub": "les débuts les moins glamours",  "accessory": "calculator", "sidekick": False},
    "i02": {"line": "90 JOURS",                "sub": "avant la faillite",                   "accessory": "hourglass",  "sidekick": True},
    "i03": {"line": "1000 CHANSONS",           "sub": "dans ta poche",                       "accessory": "ipod",       "sidekick": False},
    "i04": {"line": "LE TÉLÉPHONE A TOUT MANGÉ", "sub": "même mon contact",                  "accessory": "phone",      "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
