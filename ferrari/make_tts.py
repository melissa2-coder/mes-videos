#!/usr/bin/env python3
"""Ferrari vs Ford video: French TTS per scene + durations."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "En 1963, Henry Ford II veut acheter Ferrari. Les négociations avancent, le contrat est prêt, les cash florissants. Et Enzo Ferrari dit non. À la dernière minute, avec la classe d'un camion. Vexé au plus haut point, Ford prend une décision de milliardaire blessé : il va battre Ferrari là où ça fait le plus mal. Aux 24 Heures du Mans. Ce qui suit est l'une des guerres les plus folles de l'histoire industrielle."),
    ("s02", "Le contexte. Ferrari, c'est un petit constructeur italien qui domine la course automobile mondiale. Les 24 Heures du Mans ? Il les gagne six fois de suite. Enzo est un tyran génial : il vend des voitures de route aux riches pour financer ses voitures de course. Tout l'argent part dans les moteurs. Les clients attendent des mois. Ils paient quand même."),
    ("s03", "En face, Ford, c'est le géant américain. Des millions de voitures vendues, mais une image qui vieillit mal : pour les jeunes, Ford, c'est la marque de papa. Un cadre, Lee Iacocca, a l'idée du siècle : racheter Ferrari, récupérer le sel, la gloire, la course. Henry Ford II rencontre Enzo. L'accord est proche : environ dix-huit millions de dollars. De quoi faire de Ferrari la filiale course de Ford."),
    ("s04", "Et puis, au dernier moment, Enzo refuse. Officiellement parce que Ford veut contrôler sa compétition. Officieusement, avec une pique bien sentie sur les voitures de fermiers américains. Il signera finalement avec Fiat quelques années plus tard. Mais en 1963, l'humiliation est publique. À Dearborn, Henry Ford II enrage. Et lance une mission à ses équipes : écrasez Ferrari au Mans."),
    ("s05", "Ford crée une division course et dépense sans compter. Objectif : une voiture de course construite en un an. Le GT40. Résultat 1964 : échec cuisant, toutes les voitures abandonnent. Résultat 1965 : échec encore. La presse se moque, Ferrari souffle. Deux saisons, des dizaines de millions brûlés, zéro victoire."),
    ("s06", "Alors Ford appelle Carroll Shelby, le Texan qui a déjà battu Ferrari avec des voitures signées de son nom. Character fort, gueule de bois légendaire, aversion particulière pour Enzo. Shelby reprend le programme, vire ce qui traîne, et transforme le GT40 en arme : moteur V8 de sept litres, freins refroidis, équipe militaire. L'Amérique attaque en 1966."),
    ("s07", "Le Mans, juin 1966. Sous la pluie, les GT40 dominent, les Ferrari cassent. En fin de course, Ford a trois voitures aux trois premières places. Le directeur de course organise une arrivée en photo : les trois Ford franchissent la ligne main dans la main. Mais derrière la mise en scène, la victoire est donnée à la voiture du deuxième rang. Ken Miles, celui qui a mené toute la course, se fait voler son triomphe par des managers. Il mourra en course quelques mois plus tard. La victoire a un goût amer."),
    ("s08", "Ford enchaîne : 1967, victoire. 1968, victoire. 1969, quatrième victoire consécutive. Quatre fois de suite, le constructeur de Dearborn bat le maître de Maranello sur son propre terrain. Ferrari, dégoûté, boude le Mans. L'humiliation est totale, et le slogan de Ford, « total performance », devient une légende du marketing."),
    ("s09", "Et l'ironie de l'histoire ? Ford arrête tout en 1969, mission accomplie. Le GT40, né de la rage d'un patron vexé, devient un mythe absolu : les exemplaires d'origine se vendent aujourd'hui à plus de dix millions de dollars pièce, et Hollywood racontera l'histoire au cinéma en 2019, avec Matt Damon dans le rôle de Shelby."),
    ("s10", "De son côté, Enzo Ferrari digère, signe avec Fiat en 1969 — Fiat prend la moitié, lui garde le contrôle de la course — et continue de gagner partout ailleurs. La Formule 1, les titres, les légendes. Le vieux lion n'a jamais reconnu sa défaite au Mans. Il n'en a jamais parlé, en fait."),
    ("s11", "La suite est connue : Ford redevient désirable, la Mustang cartonne, et Ferrari devient l'une des marques les plus valorisées de la planète quand elle entre en bourse en 2015, à une valorisation supérieure à celle de Ford. Relisez la phrase : Ferrari, qui produit une fraction des voitures de Ford, valait plus cher que Ford."),
    ("s12", "Alors qui a gagné ? Ford a eu ses quatre victoires, son film, son mythe. Enzo a gardé son indépendance, son nom sur les voitures, et la postérité. Réponse honnête : tout le monde. Et c'est ce qui rend cette guerre si bonne à raconter."),
    ("s13", "Mais retenez la leçon du début : tout est parti d'un refus et d'une pique de trop. Les plus grandes légendes de l'industrie sont souvent nées d'une humiliation. Ford ne voulait pas une voiture. Il voulait une revanche."),
    ("s14", "Dix-huit millions refusés. Quatre victoires au Mans. Une guerre de milliardaires. Abonne-toi. Enfin… fais ce que tu veux."),
]

async def main():
    os.makedirs("audio", exist_ok=True)
    for sid, text in SCENES:
        mp3 = f"audio/{sid}.mp3"
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(mp3)
        wav = mp3.replace(".mp3", ".wav")
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", mp3,
                        "-ar", "44100", "-ac", "2", wav], capture_output=True)
        with wave.open(wav) as w:
            print(f"{mp3}: {w.getnframes() / w.getframerate():.2f}s")

asyncio.run(main())
