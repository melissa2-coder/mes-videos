"""Mini-vidéos animées : héros stickman + bulle + accessoire (via interludekit)."""
from interludekit import render

INTERLUDES = {
    "i01": {"line": "2300 DOLLARS",            "sub": "l'affaire du siècle",                 "accessory": "coin",      "sidekick": False},
    "i02": {"line": "LA PUB AVANT LE GOÛT",    "sub": "des millions de coupons gratuits",    "accessory": "megaphone", "sidekick": True},
    "i03": {"line": "LE PÈRE NOËL EN ROUGE",   "sub": "un soda qui repeint la légende",      "accessory": "gift",      "sidekick": False},
    "i04": {"line": "NEW COKE",                "sub": "bourde ou coup de génie ?",           "accessory": "can",       "sidekick": True},
}
for k, cfg in INTERLUDES.items():
    render(k, cfg)
