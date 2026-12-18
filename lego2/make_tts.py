#!/usr/bin/env python3
"""LEGO (version longue ~7 min): TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Un menuisier danois qui perd son atelier dans un incendie... plusieurs fois. Qui reconstruit à chaque fois. En plastique. Aujourd'hui, il y a plus de briques Lego que d'êtres humains sur Terre. Voici l'histoire de LEGO. Accroche-toi, ça brûle."),
    ("s02", "1932, Billund, Danemark. Ole Kirk Christiansen, menuisier, perd son travail à cause de la crise. Sa femme est décédée. Il élève seul quatre garçons, et se met à fabriquer des jouets en bois pour survivre. Le nom LEGO vient du danois leg godt : joue bien. En latin, lego veut aussi dire j'assemble. Le meilleur choix de nom de l'histoire du jouet, probablement."),
    ("s03", "1942 : un incendie réduit l'atelier en cendres, avec tous les modèles. Ole reconstruit. En 1960, un autre feu détruit l'entrepôt des jouets en bois. Ole abandonne le bois et se concentre sur le plastique. Trois incendies, plusieurs reconstructions. Le destin lui a dit non trois fois. Il a dit oui quatre."),
    ("s04", "1949 : la brique à assemblage automatique. Problème : ça ne tient pas, les briques tombent. En 1958, son fils Godtfred dépose le brevet du système moderne : des tubes à l'intérieur des briques, qui accrochent la brique du dessous. Depuis cette date, chaque brique LEGO s'assemble avec toutes les autres. Une brique de 1958 est compatible avec une brique d'aujourd'hui. Aucune autre entreprise au monde ne peut dire ça."),
    ("s05", "La précision des moules est militaire : quatre microns d'écart toléré. Deux briques prises au hasard parmi des centaines de milliards s'assemblent parfaitement. En 1968, Legoland ouvre à Billund, une ville de six mille habitants devenue destination mondiale. L'obsession de la qualité devient un royaume."),
    ("s06", "1978 : la minifigurine. Le petit bonhomme jaune, à la tête cylindrique, au sourire figé. Plus de quatre milliards produites depuis. Si on les aligne, elles font plusieurs fois le tour de la planète. C'est officiellement le personnage le plus produit de l'histoire de l'humanité. Batman inclus."),
    ("s07", "Petit détail qui pique : LEGO n'a pas inventé la brique. Un Britannique, Hilary Page, l'avait déjà brevetée dans les années trente, avec des briques à assembler. Il meurt ruiné et oublié. LEGO achète les droits de ses moules après sa mort. L'histoire des innovations est souvent une histoire d'avocats. Et de héros sans tombe."),
    ("s08", "Années quatre-vingt-dix : LEGO veut tout faire. Vêtements, jeux vidéo, parcs d'attractions, télévision, centaines de nouvelles pièces spécialisées chaque année. La brique devient accessoire dans la boîte LEGO. Et la facture suit."),
    ("s09", "2003 : la catastrophe. LEGO perd un million de dollars... par jour. Un million. Par jour. Trop de produits, trop de parcs, trop de dispersion. La famille refuse de vendre. Elle installe un patron danois, Jørgen Vig Knudstorp, qui coupe tout : les parcs, les usines, la moitié des références. Retour à une seule idée : la brique. Sauvé."),
    ("s10", "La suite est un triomphe : les licences Star Wars et Harry Potter, les jeux vidéo, les films LEGO au cinéma, les parcs relancés. LEGO redevient le premier fabricant de jouets de la planète, devant Mattel. Avec des briques en plastique. Le produit le plus simple du monde, devenu une galaxie."),
    ("s11", "Aujourd'hui : environ quatre cents milliards de briques produites chaque année, soit plus de quarante par habitant de la Terre. La Maison LEGO à Billund ressemble à un empilement de briques géantes. Et un tiers des acheteurs ont plus de dix-huit ans. Les adultes construisent, ils l'assument, et ils paient. Le génie du marketing, c'est ça."),
    ("s12", "La leçon ? LEGO a failli mourir en voulant tout faire, et a survécu en revenant à une seule brique. Parfois, la solution n'est pas d'en faire plus. C'est d'en faire un seul, parfaitement. Puis de le multiplier par quatre cents milliards."),
    ("s13", "Récapitulons : un menuisier, trois incendies, une brique à tubes, quatre microns de précision, un inventeur oublié, un million de dollars de pertes par jour, et une minifigurine jaune plus nombreuse que nous. Joue bien. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Trois incendies, trois reconstructions. Moi, mon radeau a coulé deux fois. Trois fois, en comptant la version avec le sac de couchage. Aucun respect pour les gens qui abandonnent après un échec. Aucun."),
    ("i02", "Le vrai inventeur meurt ruiné, l'adaptateur devient milliardaire. L'histoire est remplie de gens qui ont eu l'idée, et de gens qui ont eu les avocats. Moi, mon idée, c'était de survivre. Personne ne peut me la voler. Enfin... on peut. C'est pas breveté."),
    ("i03", "Perdre un million de dollars par jour, et se sauver en revenant à un seul produit. Moi, à la dérive, je m'accrochais à une seule chose : la gourde. Un seul litre. Ça suffit, un litre. Essayez. Non. N'essayez pas."),
    ("i04", "Quarante milliards de briques par an. Enfin, quatre cents milliards. Même les chiffres Lego dépassent la boîte. Moi, j'ai fabriqué un seul radeau, à la main, sans notice. Et il a tenu. Enfin... souvent."),
]

async def gen(sid, text):
    mp3 = f"audio/{sid}.mp3"
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(mp3)
    wav = mp3.replace(".mp3", ".wav")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", mp3,
                    "-ar", "44100", "-ac", "2", wav], capture_output=True)
    with wave.open(wav) as w:
        print(f"{sid}: {w.getnframes() / w.getframerate():.2f}s", flush=True)

async def main():
    os.makedirs("audio", exist_ok=True)
    for sid, text in SCENES + INTERLUDES:
        await gen(sid, text)

asyncio.run(main()) if __name__ == "__main__" else None
