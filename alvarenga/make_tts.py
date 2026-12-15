#!/usr/bin/env python3
"""Generate French TTS voice-over for each scene and measure durations."""
import asyncio, json, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = "fr-FR-HenriNeural"
RATE = "+6%"

SCENES = [
    ("s01", "En novembre 2012, un homme part pêcher des requins pour un week-end. Il rentre chez lui… 438 jours plus tard. À la rame. Enfin, sans rame. Sans moteur. Sans nourriture. Sans rien. Et pourtant, il est vivant. Voilà l'histoire de Salvador Alvarenga. Accroche-toi."),
    ("s02", "Salvador, c'est un pêcheur salvadorien installé au Mexique. Trente-six ans, costaud, avec une chance de survie en mer largement supérieure à la moyenne. Parce que ce gars-là… ne sait même pas nager. Oui. Le gars qui va survivre plus d'un an en pleine mer ne sait pas nager. Retiens ça, ça va être drôle."),
    ("s03", "Le 17 novembre 2012, il embarque avec un apprenti, Ezequiel, sur un bateau de sept mètres. Le plan : sortir deux jours, pêcher des requins, rentrer, toucher le cash. Simple."),
    ("s04", "Sauf que la météo avait d'autres projets. Une tempête s'annonce. Le patron dit : allez-y, ça va tenir. Spoiler : ça n'a pas tenu. En pleine nuit, le moteur meurt. La radio aussi. Et la tempête les pousse carrément au large."),
    ("s05", "Ils appellent au secours. Sauf que le gars du ranch qui les avait vus partir… a oublié de prévenir les secours. Bravo. Encore un qui méritait une promotion."),
    ("s06", "Pendant trois jours, ils dérivent. Ils mangent des poissons volants qui atterrissent dans le bateau. Oui, le buffet vient à eux, c'est le seul point positif de l'histoire. Puis un oiseau s'écrase sur le pont. Ils le mangent aussi."),
    ("s07", "Mais Ezequiel, le jeune apprenti, refuse de boire l'eau de pluie, refuse de manger le poisson cru. Son corps lâche. Quatre jours plus tard, il meurt. Salvador est seul, en pleine mer, avec un mort pour seul passager. Et là, il fait un truc qu'on ne peut même pas juger : il parle au corps d'Ezequiel pendant des heures, pour ne pas perdre la tête. Puis un matin… le corps a disparu. On ne sait pas ce qui s'est passé cette nuit-là. Et honnêtement ? On ne veut pas savoir."),
    ("s08", "À partir de là, Salvador décide de survivre. Pas de négocier. Survivre. Son quotidien pendant plus d'un an : attraper des poissons volants à la main. Oui, à la main. Fabriquer des hameçons avec des déchets métalliques trouvés dans l'océan. Parce que la mer est tellement polluée que même les détritus deviennent des outils de survie."),
    ("s09", "Pour boire ? De l'eau de pluie, collectée dans un conteneur. Et quand il n'y a pas de pluie pendant des semaines ? Il boit son urine. On avait dit qu'on voulait pas savoir. On savait quand même."),
    ("s10", "Les mois passent. Sa peau se décolle, ses ongles poussent dans ses chairs, il maigrit de presque trente kilos. Il voit des cargos passer au loin. Il crie. Il agite les bras. Ils ne le voient pas. Tu survis quatre cents jours en mangeant des oiseaux crus, et le seul humain que tu croises te prend pour un rocher."),
    ("s11", "À un moment, il pense même au suicide. Mais il se dit qu'il ne peut pas le faire sans l'accord de sa mère. Alors il décide de demander à sa fille de quatorze ans. Qui vit à plusieurs milliers de kilomètres. Et qui, donc, ne peut pas lui répondre. C'est absurde. Et pourtant, c'est ce qui l'a maintenu en vie."),
    ("s12", "Finalement, après 438 jours, un point noir apparaît à l'horizon. Une île. Une vraie. Le 30 janvier 2014, son bateau s'échoue sur un récif. Deux habitants le trouvent, squelettique, la barbe jusqu'aux genoux. Ils pensent d'abord à un fou. Puis ils comprennent. Le gars qui ne savait pas nager vient de survivre quatorze mois en pleine mer. Près de neuf mille kilomètres à la dérive. C'est le record mondial. Un record que personne ne veut battre, on est d'accord."),
    ("s13", "La suite ? Presque plus ironique. On l'accuse d'abord d'être un espion cubain. Puis d'avoir tué son coéquipier. Les analyses confirment finalement son histoire. Il retrouve sa fille, écrit un livre… et retourne pêcher. En mer. Respect. Ou folie pure. Les deux."),
    ("s14", "Quatre cent trente-huit jours. Sans équipement. Sans plan. Sans savoir nager. Et tout ça, pour un gars qui voulait juste pêcher un requin et rentrer avant dimanche. Abonne-toi. Enfin… fais ce que tu veux."),
]

async def synth(sid, text):
    out_mp3 = f"audio/{sid}.mp3"
    c = edge_tts.Communicate(text, VOICE, rate=RATE)
    await c.save(out_mp3)
    return out_mp3

async def main():
    os.makedirs("audio", exist_ok=True)
    results = await asyncio.gather(*(synth(s, t) for s, t in SCENES))
    for mp3 in results:
        wav = mp3.replace(".mp3", ".wav")
        subprocess.run([FFMPEG, "-y", "-i", mp3, "-ar", "44100", "-ac", "2", wav],
                       capture_output=True)
        with wave.open(wav) as w:
            dur = w.getnframes() / w.getframerate()
        print(f"{mp3}: {dur:.2f}s")

asyncio.run(main())
