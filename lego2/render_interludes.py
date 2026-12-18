"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "TROIS INCENDIES",         "sub": "et trois reconstructions",            "accessory": "brick",     "sidekick": False},
    "i02": {"line": "L'IDÉE ET LES AVOCATS",   "sub": "l'histoire est faite de ça",          "accessory": "money",     "sidekick": True},
    "i03": {"line": "UN MILLION PAR JOUR",     "sub": "de pertes. puis retour à la brique",  "accessory": "chartdown", "sidekick": False},
    "i04": {"line": "400 MILLIARDS DE BRIQUES", "sub": "40 par habitant, par an",            "accessory": "star",      "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
