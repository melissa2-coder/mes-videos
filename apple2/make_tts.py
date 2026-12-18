#!/usr/bin/env python3
"""Apple (version longue ~7 min): TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Deux garçons dans un garage. Une calculatrice vendue, une camionnette vendue, un fondateur viré de sa propre boîte, et le plus grand comeback de l'histoire du business. Voici l'histoire d'Apple. Accroche-toi."),
    ("s02", "1976 : Steve Jobs et Steve Wozniak. Woz est un génie de l'électronique, timide et gentil. Jobs ne sait pas souder, mais il vend du rêve mieux que personne. Pour financer les premières machines, Woz vend sa calculatrice HP, Jobs vend sa camionnette. L'Apple I naît dans le garage des parents. Le plus grand empire technologique du monde commence par une petite annonce."),
    ("s03", "L'Apple II est un carton : la première machine grand public avec écran couleur et disquettes. En 1980, l'entrée en Bourse d'Apple crée plus de millionnaires en un jour qu'aucune entreprise depuis Ford. Woz donne ses propres actions aux employés qu'il apprécie. Jobs, lui, garde tout. Les deux Steve ne seront jamais les mêmes."),
    ("s04", "1983 : Jobs veut un patron adulte pour gérer l'entreprise. Il recrute John Sculley, le directeur de Pepsi, avec la phrase la plus célèbre du business : Tu veux vendre de l'eau sucrée toute ta vie, ou tu veux changer le monde ? Sculley vient. Le Macintosh sort en 1984. Révolutionnaire... et commercial, c'est une catastrophe. Trop cher, trop lent, pas assez de mémoire."),
    ("s05", "1985 : les ventes plombent, la guerre ouverte avec Sculley tourne court. Le conseil d'administration vire Jobs. De sa propre entreprise. À trente ans, le fondateur est dehors. Il fonde NeXT, rachète une petite boîte d'animation nommée Pixar, et bouillonne. Vexé. Très riche plus tard. Mais vexé."),
    ("s06", "Pendant ce temps, Apple dérive. Les PDG se succèdent, les produits se ressemblent, les prix dérapent. Microsoft vend Windows partout, à tout le monde. Le Newton, l'assistant personnel d'Apple, arrive trop tôt, trop cher, et rate complètement. En 1996, Apple est à quatre-vingt-dix jours de la faillite. Quatre-vingt-dix jours."),
    ("s07", "1997 : Apple rachète NeXT pour ramener son système... et Jobs avec. Le retour. Il simplifie la gamme de quinze produits à quatre, signe un accord avec Microsoft, l'ennemi juré, et lance la campagne Think different. Puis l'iMac : un ordinateur translucide, coloré, avec une poignée. Une poignée sur un ordinateur. Personne n'en avait besoin. Tout le monde en voulait un."),
    ("s08", "2001 : l'iPod. Mille chansons dans votre poche. Les lecteurs de musique numérique existaient déjà, moches et compliqués. Jobs les rend simplement désirables. iTunes suit, et l'industrie musicale, qui combattait le numérique à coups de procès, se fait révolutionner par un fabricant d'ordinateurs. Élégant."),
    ("s09", "2007 : la keynote. Jobs sort un téléphone de sa poche. Écran tactile, pas de clavier, pas de stylet. Les patrons de Nokia et BlackBerry ricanent : les claviers, c'est l'avenir. Aujourd'hui, l'iPhone a rapporté plus d'argent que tout ce qu'Apple avait fait avant. Le téléphone a mangé l'ordinateur, l'appareil photo, le GPS, et le baladeur. Tout."),
    ("s10", "2011 : Jobs meurt à cinquante-six ans, quelques semaines après avoir quitté la direction. Son dernier conseil à son successeur : ne me demande pas ce que j'aurais fait. Décide toi-même. L'entreprise devient la première au monde à dépasser les trois mille milliards de dollars de valeur. Trois mille. Milliards."),
    ("s11", "Aujourd'hui, la pomme croquée est l'un des logos les plus connus de la planète. La légende raconte un hommage à Alan Turing, le génie qui a percé le code d'Enigma, retrouvé mort après avoir croqué une pomme empoisonnée. Le designer dit : faux, c'était juste une pomme, avec une bouchée pour l'échelle. La vraie histoire est toujours moins poétique. Dommage."),
    ("s12", "La leçon ? Apple n'a pas inventé l'ordinateur, ni le lecteur de musique, ni le smartphone. Elle a pris des idées qui existaient et les a rendues désirables, simples, évidentes. Le génie, c'est rarement inventer. C'est faire croire que c'était évident depuis le début."),
    ("s13", "Récapitulons : une calculatrice vendue, une camionnette vendue, un fondateur viré à trente ans, un retour en 1997, une poignée sur un ordinateur, mille chansons dans une poche, et un téléphone qui a mangé le reste. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Une calculatrice et une camionnette. Voilà les débuts de la marque aux trois mille milliards de dollars. Moi, j'ai embarqué avec un radeau, un sac percé et de l'espoir. L'espoir, en mer, ça flotte moins longtemps qu'un camion."),
    ("i02", "Quatre-vingt-dix jours avant la faillite. Moi, à la dérive, j'ai compté autrement : quatre cent trente-huit jours. La différence, c'est que moi j'avais pas d'actionnaires. Juste des poissons. Enfin... les poissons non plus, ils avaient pas dit oui."),
    ("i03", "Mille chansons dans la poche. Moi, j'avais une chanson dans la tête, pendant quatre cent trente-huit jours. Toujours la même. Mes excuses à mes neurones, qui ont adoré ça. Non. Elles ont détesté ça."),
    ("i04", "Le téléphone qui a mangé l'ordinateur, l'appareil photo et le GPS. Moi, mon téléphone est tombé à la mer le premier jour. La mer a mangé mon contact. Depuis, je parle aux nuages. Ils répondent pas."),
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
