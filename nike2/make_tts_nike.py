#!/usr/bin/env python3
"""Nike video: French TTS per scene + durations."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "En 1971, une étudiante en design reçoit trente-cinq dollars pour dessiner un logo. Ce logo vaut aujourd'hui plus de vingt-six milliards de dollars. Elle ne le savait pas. Et son patron non plus. Voici l'histoire de Nike. Accroche-toi."),
    ("s02", "Tout commence en 1964. Un coach d'athlétisme, Bill Bowerman, et un coureur moyennement doué, Phil Knight, décident de vendre des chaussures japonaises… depuis le coffre d'une voiture. Leur boîte s'appelle Blue Ribbon Sports. Traduction : zéro glamour, zéro budget, tout dans le coffre."),
    ("s03", "Pour obtenir le contrat avec le fabricant japonais Onitsuka, Knight raconte au téléphone que sa société existe déjà. Elle n'existe pas. Il improvise un nom, signe, et fonde la boîte dans la foulée. L'entreprise est née d'un mensonge. Excellent début."),
    ("s04", "Pendant ce temps, le coach Bowerman bricole des semelles dans son garage. Son arme secrète ? Le gaufrier de sa femme. Il verse du caoutchouc dedans, et paf : la semelle gaufrée qui accroche la piste. Sa femme n'a jamais vraiment pardonné. La course à pied, elle, a tout changé."),
    ("s05", "1971 : les Japonais, fatigués des litiges, décident de les virer et de vendre en direct. Fin du monde ? Non. Knight avait déjà une usine en préparation, une marque à inventer, et un nom sorti d'un rêve : Nike, la déesse grecque de la victoire. Le deuxième choix ? Dimension Six. On est passés très, très près du ridicule."),
    ("s06", "Le logo, le fameux Swoosh, est dessiné par Carolyn Davidson, une étudiante. Rémunération : trente-cinq dollars, environ deux heures de travail. Des années plus tard, la marque la rappelle pour la remercier : une bague en diamant gravée du Swoosh… et des actions. Aujourd'hui, ces actions valent une fortune. Le plus gros pourboire de l'histoire du design."),
    ("s07", "1984 : Nike joue sa survie et parie tout sur un rookie de basket, Michael Jordan. Lui, il veut signer chez Adidas. C'est sa mère qui le pousse à aller écouter Nike. Résultat : les Air Jordan, prévues pour trois millions de ventes, en écoulent cent vingt-six millions. Le plus gros pari de l'histoire de la mode sportive. Gagné."),
    ("s08", "1988 : le slogan. Just Do It s'inspire des derniers mots d'un condamné à mort, Gary Gilmore : Let's do it. Un publicitaire trouve la phrase, la retourne, et en fait le mantra de plusieurs générations. Personne ne connaît l'origine. Maintenant, si."),
    ("s09", "Puis, les scandales. Des ateliers clandestins en Asie, des conditions de travail indignes, des manifestations sur tous les continents. Nike devient le symbole de la mondialisation qui dérape. La marque promet de changer… et finit par transformer ses excuses en campagne publicitaire. Le culot a du bon."),
    ("s10", "Aujourd'hui : le Swoosh est l'un des logos les plus reconnaissables de la planète, plus de cinquante milliards de dollars de chiffre d'affaires, des milliards de paires vendues. Et devinez ce qui est exposé au musée de la marque ? Le gaufrier. Le vrai. Celui de madame Bowerman. Il n'a pas eu le choix."),
    ("s11", "La suite, presque ironique : la chaussure la plus chère jamais vendue aux enchères, c'est une paire de Jordan. Deux millions deux cent mille dollars. Pour des baskets. L'argent ne court plus, les gars. Il dribble."),
    ("s12", "Et le logo ? Le Swoosh n'a jamais changé. Pas une ligne modifiée en cinquante ans. Le design le plus rentable de l'histoire, payé trente-cinq dollars. Il a fallu des années au patron pour comprendre ce qu'il avait acheté ce jour-là."),
    ("s13", "La leçon ? Nike ne vend pas des chaussures. Elle vend l'idée que tu pourrais devenir quelqu'un de mieux. Ça marche tellement bien que j'y ai cru. Et pourtant, je ne cours jamais. Jamais."),
    ("s14", "De trente-cinq dollars à vingt-six milliards : un mensonge au téléphone, un gaufrier volé à sa femme, et une déesse grecque. Abonne-toi. Enfin… fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Salut, c'est encore moi. Le gars de la dérive. Cette fois, pas d'océan : juste un coffre de voiture plein de baskets."),
    ("i02", "Née d'un mensonge au téléphone. Franchement, même mon cargo était plus honnête. Bon. Il m'a abandonné aussi."),
    ("i03", "Sa mère a dit oui à Nike à la place d'Adidas. Résultat : un milliard. Maman a toujours raison. La mienne aussi. Normalement."),
    ("i04", "La leçon ? Un gaufrier peut causer plus de dégâts qu'une tempête. Moi, la tempête, je m'en souviens encore."),
]

async def gen(sid, text):
    mp3 = f"audio/{sid}.mp3"
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(mp3)
    wav = mp3.replace(".mp3", ".wav")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", mp3,
                    "-ar", "44100", "-ac", "2", wav], capture_output=True)
    with wave.open(wav) as w:
        print(f"{sid}: {w.getnframes() / w.getframerate():.2f}s")

async def main():
    os.makedirs("audio", exist_ok=True)
    for sid, text in SCENES + INTERLUDES:
        await gen(sid, text)

asyncio.run(main())
