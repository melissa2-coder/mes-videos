"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "PRIX D'ÉTRANGER",        "sub": "le sourire est gratuit",       "accessory": "coin",   "sidekick": False},
    "i02": {"line": "ENTREPRENEUR À PATTAYA", "sub": "un ordi et un rêve",           "accessory": "star",   "sidekick": True},
    "i03": {"line": "LE PAYS DU SOURIRE",     "sub": "13 versions du sourire",       "accessory": "money",  "sidekick": False},
    "i04": {"line": "LE PARADIS DÉBORDE",     "sub": "la tuyauterie du rêve",        "accessory": "house",  "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
