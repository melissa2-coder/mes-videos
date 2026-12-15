#!/usr/bin/env python3
"""Lamborghini video: French TTS per scene + durations."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Un riche fermier italien achète la plus belle voiture de sport du monde. Elle tombe en panne sans arrêt. Il va voir le patron en personne pour se plaindre. Et le patron lui répond : va t'occuper de tes tracteurs. Le fermier s'appelle Ferruccio Lamborghini. Et sa vengeance, c'est de construire la marque la plus agressive de la planète. Voici comment une phrase méprisante a créé un mythe."),
    ("s02", "Ferruccio Lamborghini naît en 1916, dans la campagne italienne, dans une famille de paysans. Pendant la guerre, il devient mécanicien pour l'armée, se fait capturer, et passe des années dans un camp de prisonniers… où il répare des machines. À son retour, l'Italie est en ruines, et les fermes manquent de tracteurs. Lui voit ça. Personne d'autre ne le voit."),
    ("s03", "Il achète des véhicules militaires en surplus, les démonte, et en fabrique des tracteurs robustes et pas chers. Lamborghini Trattori explose. Le paysan devenu patron devient riche très vite. Trop riche pour un homme comme lui : il s'offre des Jaguar, des Mercedes, des Maserati… et une Ferrari. La 250 GT. Le début des ennuis."),
    ("s04", "Parce que la Ferrari de Ferruccio, elle, casse. Embrayage fatigué, pannes à répétition, allers-retours à l'atelier. Et le clou du spectacle : en ouvrant le capot, il découvre que le fameux embrayage Ferrari… est le même composant que celui monté sur ses tracteurs. La voiture de rêve partage des pièces avec du matériel agricole. Ferruccio décide d'aller en parler au patron en personne."),
    ("s05", "Enzo Ferrari est un dieu vivant en Italie. Arrogant, redouté, respecté. Ferruccio se présente chez lui, liste les défauts de la voiture, propose des solutions. Et Enzo, vexé qu'un fabricant de tracteurs donne des leçons, lâche la phrase historique : retourne t'occuper de tes tracteurs. Ferruccio sort sans un mot. Et décide, ce jour-là, de construire lui-même la voiture parfaite."),
    ("s06", "1963 : Automobili Lamborghini est fondée, à quelques kilomètres de Maranello. Cerise sur le gâteau : Ferruccio recrute des ingénieurs… chassés chez Ferrari, dont celui qui a dessiné la meilleure Ferrari de l'histoire. Il finance tout avec ses tracteurs. Le taureau s'attaque au cheval cabré."),
    ("s07", "1966 : la Miura. Moteur placé au centre, comme une monoplace de course, silhouette de félidé. Les journalistes cherchent un mot pour décrire ce genre de voiture. Ils n'en trouvent pas : le terme « supercar » est inventé pour elle. La Miura devient la voiture la plus rapide de la production mondiale. Ferrari vient de perdre son monopole sur le rêve."),
    ("s08", "Le logo ? Un taureau. Le signe zodiacal de Ferruccio, né sous le signe du Taureau. Chaque modèle portera le nom d'un taureau de combat légendaire : Miura, Islero, Murciélago. Sauf une : la Countach. Un mot dialectal qu'un designer a lâché en découvrant la voiture, ébahi. Le nom est resté."),
    ("s09", "Les années soixante-dix s'annoncent en apothéose : la Countach et ses portes ciseaux qui s'ouvrent vers le ciel, dessinée par Bertone. La voiture la plus folle jamais vue, affichée dans toutes les chambres d'adolescents du monde. Et puis le choc pétrolier de 1973 frappe. Qui achète un V12 de 400 chevaux quand l'essence est rationnée ? Personne."),
    ("s10", "Les ventes s'effondrent. Ferruccio vend ses parts et part élever du vin dans sa campagne. L'usine change de mains plusieurs fois, dérape, dépose le bilan en 1978. La marque au taureau survit dans le rouge, au rythme des repreneurs successifs, chaque nouveau propriétaire la frôlant du précipice."),
    ("s11", "1998 : le salut vient d'un endroit improbable. Audi, la filiale allemande de Volkswagen, rachète Lamborghini. La rigueur germanique rencontre la folie italienne. Usine modernisée, moteurs fiabilisés, caractère intact. Le Gallardo devient la Lamborghini la plus vendue de l'histoire. Puis l'Aventador, le Huracán… et même un SUV, l'Urus."),
    ("s12", "Aujourd'hui : plus de 10 000 voitures vendues par an, des listes d'attente mondiales, et le mot Lamborghini devenu un adjectif pour tout ce qui est excessif et magnifique. L'enfant de paysans moqué par le roi de Maranello a construit un empire mondial."),
    ("s13", "Et l'ironie finale ? Tout est parti d'un embrayage et d'une phrase de trop. Si Enzo Ferrari avait été poli avec son client ce jour-là, il n'y aurait jamais eu de taureau. Souvenez-vous de ça la prochaine fois que vous répondez sèchement à un client mécontent."),
    ("s14", "Un tracteur, une insulte, une revanche. Abonne-toi. Enfin… fais ce que tu veux."),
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
