#!/usr/bin/env python3
"""Red Bull (~7 min) : TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Une boisson inventée pour les chauffeurs de camion thaïlandais, achetée par un Autrichien fatigué du décalage horaire, devenue un empire de dix milliards de dollars, avec une écurie de Formule 1 et un type qui a sauté de l'espace. Voici l'histoire de Red Bull. Attache ta ceinture."),
    ("s02", "1976, Thaïlande. Chaleo Yoovidhya, fils d'immigrés chinois pauvres, patron d'une petite pharmacie, lance le Krating Daeng. La traduction ? Taureau rouge. Une boisson sucrée, caféinée, pleine de taurine, vendue en petites bouteilles. Sa cible : les chauffeurs de camions, les ouvriers, les motos-taxis. Tous ceux qui doivent rester éveillés seize heures par jour. Ça marche très bien. En Thaïlande seulement. Pour l'instant."),
    ("s03", "1982, Allemagne. Dietrich Mateschitz, cadre dans le marketing d'une entreprise de dentifrice, fait un déplacement en Asie. Le décalage horaire le tue. Un taxi lui propose un verre de Krating Daeng. Son jet lag disparaît. Mateschitz n'est pas un génie de la chimie. C'est un génie du marketing. Et là, il sent tout de suite la phrase marketing du siècle : ce produit ne soigne pas la fatigue. Il donne des ailes."),
    ("s04", "1984 : Mateschitz s'associe avec Chaleo. Deal à cinquante et quarante-neuf : quarante-neuf pour lui, quarante-neuf pour Chaleo, et les deux pour cent restants pour le fils de Chaleo. Un accord parfait, qui tient encore aujourd'hui. Trois ans de mise au point, une version pétillante adaptée aux goûts occidentaux, une canette fine et haute, et un nom internationalisé : Red Bull. En 1987, la boisson débarque en Autriche. Les premiers tests consommateurs sont un désastre total. Le goût dérange, la couleur dérange, l'idée dérange. Mateschitz s'en fiche. Il ne vend pas un goût. Il vend un concept."),
    ("s05", "Et le concept, c'est le marketing. Zéro publicité classique au début. Pas de spots TV, pas d'affiches. À la place : des étudiants ambassadeurs qui distribuent des canettes gratuites devant les universités, les boîtes de nuit, les salles de sport, les événements. Le produit est trois fois plus cher que les sodas, et c'est exprès. Le prix élevé, c'est le message. Red Bull, c'est pas une boisson. C'est un style de vie."),
    ("s06", "Puis Red Bull invente sa propre télévision : le sport extrême. Cliff diving depuis des falaises de vingt-sept mètres. Courses d'avions entre les gratte-ciel. Vélo, ski, surf, wingsuit. Chaque événement porte le nom de la marque, chaque vidéo est filmée par Red Bull elle-même. La marque produit son propre contenu, ses propres champions, ses propres exploits. Les chaînes TV diffusent gratuitement. Les gens croient regarder du sport. Ils regardent une pub de vingt ans."),
    ("s07", "Et alors, le coup d'État du quatorze octobre deux mille douze : Red Bull Stratos. Felix Baumgartner, parachutiste autrichien, monte dans une capsule accrochée à un ballon d'hélium. Destination : la stratosphère. Trente-neuf mille mètres d'altitude. Le bord de l'espace. Il saute. En chute libre, il dépasse le mur du son, à son propre corps. Premier humain de l'histoire à y arriver sans machine. Huit millions de personnes suivent le saut en direct sur YouTube. Le plus gros événement diffusé en ligne de l'époque. Prix de la campagne pour Red Bull ? Un secret bien gardé. Effet ? Inestimable."),
    ("s08", "2004 : Red Bull achète l'écurie de Formule 1 Jaguar. Le prix de vente ? Un dollar symbolique. Un dollar. Ford cherchait juste quelqu'un pour reprendre les salaires. Red Bull rebaptise l'écurie Red Bull Racing, et construit une équipe qui va tout écraser : quatre titres de champion du monde consécutifs avec Sebastian Vettel, puis une domination totale avec Max Verstappen. À côté, la marque rachète aussi des clubs de football, à Leipzig et à Salzbourg, et crée ses académies de jeunes joueurs. L'entreprise ne sponsorise plus le sport. L'entreprise est devenue le sport."),
    ("s09", "Récapitulons le business model : une canette de deux cents cinquante millilitres, plus chère que toutes ses concurrentes, positionnée dans les boîtes de nuit et les salles de sport, pas dans les rayons classiques. Un marketing qui ne parle jamais du goût. Des millions de jeunes testeurs payés en produits. Plus de douze milliards de canettes vendues par an aujourd'hui. La boisson au goût le plus critiqué du monde, devenue l'une des marques les plus puissantes de la planète. Personne n'achète Red Bull pour le goût. Tout le monde le sait. Tout le monde s'en moque."),
    ("s10", "Tout n'a pas été facile. La France interdit la vente de Red Bull pendant douze ans, jusqu'en 2008, à cause de sa taurine. Le Danemark, la Norvège et l'Uruguay font pareil. Les critiques pleuvent sur la caféine, sur les mélanges avec l'alcool, sur les clubs de nuit. Chaque interdiction devient une publicité gratuite. Chaque polémique renforce le mythe. Interdit, donc désirable. Le meilleur marketing du monde, c'est encore le vôtre quand c'est un autre qui le paie."),
    ("s11", "2022 : Dietrich Mateschitz meurt, à soixante-dix-huit ans, sans jamais avoir vendu sa part. L'entreprise reste aux mains des deux familles fondatrices, toujours détentrices de cinquante pour cent chacune, avec le fils de Chaleo aux commandes du marketing. Dix milliards de dollars de chiffre d'affaires, plus de treize mille employés, des équipes de F1, de foot, des médias, des événements sportifs dans le monde entier. Le tout parti d'un tonique pour chauffeurs de camion."),
    ("s12", "La leçon ? Red Bull ne vend pas une boisson énergisante. Elle vend l'audace, la vitesse, l'extrême, la jeunesse éternelle. La canette n'est qu'un ticket d'entrée. Le produit, c'est le rêve. Et ça marche tellement bien que des gens paient trois fois le prix d'un soda pour se sentir un peu plus libres. Chaque semaine, en plus."),
    ("s13", "Récapitulons : un tonique pour camionneurs thaïlandais, un Autrichien au jet lag, un deal à quarante-neuf quarante-neuf, des étudiants ambassadeurs, un saut depuis la stratosphère, une écurie de Formule 1 achetée un dollar, et douze milliards de canettes par an. Voilà comment on fabrique une légende mondiale. Avec des ailes."),
    ("s14", "Une boisson de camionneurs devenue un empire de dix milliards, avec une écurie de F1 et un homme qui a sauté du bord de l'espace. Si un jour on te propose de donner des ailes à un produit, réfléchis bien. Mais d'abord, saute. Enfin... fais ce que tu veux. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Des étudiants payés pour offrir des canettes gratuites devant les facs, un produit trois fois plus cher exprès. Red Bull a fabriqué la rareté à la main. Moi, sur mon radeau, la seule chose en édition limitée, c'était l'eau douce."),
    ("i02", "Trente-neuf kilomètres d'altitude, un homme qui casse le mur du son avec son corps, huit millions de spectateurs en direct. Red Bull n'a pas acheté un espace publicitaire. Red Bull est devenue le programme. Enfin... c'est moi qui suis tombé, mais bon."),
    ("i03", "Interdite en France pendant douze ans. Résultat : quand elle arrive enfin, tout le monde en veut. La rareté, encore et toujours. Moi, ce qu'on m'interdisait sur mon radeau, c'était de fermer les yeux. Enfin... sauf pour dormir. Ce qui était tout le temps."),
    ("i04", "Le produit, c'est pas la canette. Le produit, c'est le rêve. Et ça marche tellement bien que les gens paient trois fois le prix pour se sentir libres. Comme le gars qui a sauté de l'espace. Sauf que lui, il avait un parachute. Enfin... j'espère."),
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
