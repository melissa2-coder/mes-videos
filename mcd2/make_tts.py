#!/usr/bin/env python3
"""McDonald's (version longue ~7 min): TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Deux frères perfectionnistes ont inventé le fast-food. Un vendeur de machines à milkshake a compris que l'or, ce n'était pas les hamburgers. C'était le terrain en dessous. Voici l'histoire de McDonald's. Attache ta ceinture, il y a de la trahison au menu."),
    ("s02", "1940, San Bernardino, Californie. Dick et Mac McDonald tiennent un drive-in classique : serveuses sur patins, vingt-cinq plats, du chaos, des vols. Alors ils font ce que personne n'ose faire : ils ferment tout, coupent le menu à neuf items. Hamburgers, frites, boissons. Et ils inventent le Speedee Service System : la cuisine devient une chaîne de montage. Trente secondes par burger."),
    ("s03", "Pour y arriver, les frères refont le plan du restaurant sur un court de tennis, tracé à la craie, et font répéter les cuisiniers jusqu'à ce que chaque mouvement soit parfait. Chaque pas est compté. Chaque geste chronométré. Le fast-food moderne est né sur un terrain de tennis. Ils sont heureux. Ils gagnent bien leur vie. Ils veulent juste leur petit restaurant tranquille."),
    ("s04", "1954 : Ray Kroc, vendeur de machines à milkshake de cinquante-deux ans, reçoit une commande bizarre. Huit machines pour un seul restaurant. Huit. Un restaurant normal en utilise une. Il traverse les États-Unis pour voir ça de ses yeux, et en arrivant, il comprend instantanément : ce n'est pas un restaurant. C'est une idée à multiplier."),
    ("s05", "Kroc propose un partenariat : il développe la franchise, les frères gardent le contrôle. Ils refusent depuis des années, traumatisés par des copistes qui avaient sali leur nom. Mais Kroc insiste, promet, jure. Le contrat est signé. Il ouvre sa première franchise à Des Plaines, dans l'Illinois. Puis il ne s'arrêtera plus jamais."),
    ("s06", "Le vrai génie de Kroc, ce n'est pas le burger. C'est le terrain. Il crée une société immobilière : elle achète les terrains, puis les loue aux franchisés. Les frères touchent un pourcentage des ventes. Kroc, lui, possède le sol. Et celui qui possède le sol contrôle tout le monde. Aujourd'hui, McDonald's est avant tout... un empire immobilier qui fait des hamburgers au passage."),
    ("s07", "1961 : les frères acceptent de vendre leurs parts. Deux millions sept cent mille dollars, environ un million net chacun. Mais Kroc leur avait promis, en serrant la main, les royalties à vie. Promesse orale. Jamais écrite. Jamais payée. Une poignée de main vaut ce qu'elle vaut. Des milliards par an, en l'occurrence."),
    ("s08", "Et Kroc n'en reste pas là. Il ouvre un McDonald's juste en face du restaurant original des frères, pour les pousser à fermer. Les frères renomment leur enseigne The Big M. Kroc agrandit sa grande arche dorée de son côté. La guerre des arches. Vexatoire, gratuit, redoutablement efficace. Le restaurant des frères ferme."),
    ("s09", "Les frères meurent sans avoir vraiment vu ce que leur nom était devenu. Leur restaurant d'origine est démoli en 1972. Aujourd'hui : environ quarante mille restaurants, soixante-dix millions de clients par jour. Chaque jour, plus de gens mangent chez McDonald's qu'il n'y a de Français. Le petit restaurant tranquille, ils ont eu l'air con."),
    ("s10", "Les frites, pendant ce temps. La recette d'origine cuisait les frites dans un mélange... de bœuf. C'est ça qui donnait ce goût inoubliable. Des procès plus tard, sous la pression, la recette change. Le goût, lui, a déjà marqué des générations. La formule exacte est aussi secrète que celle du Coca-Cola. Sincèrement."),
    ("s11", "1963 : Ronald McDonald, le clown, fait son apparition. D'abord légèrement flippant, il devient pendant des décennies le personnage le plus reconnaissable de la planète, devant le Père Noël, dit la légende. Aujourd'hui, les clowns font moins recette. Ronald se fait discret. Sagement."),
    ("s12", "Aujourd'hui, la marque est devenue un instrument économique. L'indice Big Mac compare les monnaies du monde entier en regardant le prix du burger. Un hamburger comme outil financier international. Et la grande arche dorée est plus reconnaissable que la plupart des drapeaux."),
    ("s13", "La leçon ? Les frères ont inventé le fast-food. Kroc a inventé l'empire. Créer, c'est un talent. Voir ce que ça vaut multiplié par mille, c'en est un autre. Et surtout : les royalties à vie, mettez-les par écrit. Toujours. Par écrit."),
    ("s14", "Récapitulons : deux frères perfectionnistes, un court de tennis tracé à la craie, un vendeur de milkshakes de cinquante-deux ans, un terrain acheté cash, des royalties promises et jamais payées, et une arche dorée devenue drapeau. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Huit machines à milkshake pour un seul restaurant. Le vendeur a traversé l'Amérique pour vérifier. Moi, si j'avais vu huit radeaux sur un seul palmier, j'aurais compris aussi. Que le type comptait partir loin."),
    ("i02", "L'empire McDonald's, c'est un empire immobilier avec des frites autour. Moi, à la dérive, j'ai appris pareil : contrôle ta rade, contrôle ta survie. Enfin... ma rade, je ne l'avais pas payée. Elle flottait. C'était déjà ça."),
    ("i03", "Quarante mille restaurants, soixante-dix millions de clients par jour. Tout est parti d'un court de tennis tracé à la craie. Moi, mon plan de radeau était tracé à la boue. Ça tient aussi, si tu serres bien. Enfin... ça a tenu. Une fois."),
    ("i04", "La leçon, c'est : mets tout par écrit. La poignée de main de Kroc valait des milliards par an. La mienne, avec le marchand de sardines, valait trois sardines. Il a tenu sa parole, en plus. Respects."),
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
