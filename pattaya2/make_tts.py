#!/usr/bin/env python3
"""Pattaya / Thaïlande (~8 min) : TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Un village de pêcheurs devenu la ville la plus folle de Thaïlande. Des soldats américains, des retraités en chaussettes dans les sandales, des influenceurs au drone, des arnaques au jet-ski, et un rêve entier vendu mille cinq cents euros par mois. Voici l'histoire de Pattaya. Installe-toi. Mais garde ton portefeuille."),
    ("s02", "Avant, Pattaya, c'était rien. Un village de pêcheurs sur une baie de quatre kilomètres, à cent cinquante kilomètres au sud-est de Bangkok. Des barques, des filets, du poisson. Puis 1959 arrive : les premiers soldats américains du Vietnam débarquent pour leur permission. Juste à côté, la base de U-Tapao et ses bombardiers. La Thaïlande est dans l'alliance occidentale, et les GI ont besoin de se reposer. Quarante mille par an, à l'époque. Ils viennent pour la plage. Officiellement."),
    ("s03", "Les Américains construisent des bungalows, des bars, des restaurants, en dix ans. En 1975, la guerre finit, les GI rentrent chez eux, et tout le monde croit que Pattaya va mourir. Erreur. Le secteur privé prend la suite. Années quatre-vingt : les Européens, les Australiens, puis les Russes, les Chinois, les Indiens. La station passe de cinq cent mille touristes en 1980 à vingt-cinq millions aujourd'hui. Le client est parti. Le produit est resté."),
    ("s04", "Et le produit, c'est Walking Street. Un kilomètre de néons, de musique à fond, de bars, de boîtes, de vendeurs de brochettes. La ville gagne une réputation mondiale qu'elle ne mentionne pas dans ses brochures. Depuis les années quatre-vingt-dix, la mairie essaie de se refaire une image : tourisme familial, parcs aquatiques, temples, îles. Ça marche à moitié. La moitié de la ville vend des souvenirs. L'autre moitié vend du rêve à des hommes d'un certain âge."),
    ("i01", "Prix étranger. En Thaïlande, il y a le prix, et il y a le prix pour toi. Entrée de temple, tuk-tuk, mangue, billet de bateau. Le sourire thaïlandais est gratuit. Le reste, pour un farang, c'est le double. Enfin... ça, c'est le prix d'amitié."),
    ("s05", "Parce que Pattaya a inventé une monnaie locale : le prix d'étranger. Le tarif affiché, c'est pour les Thaïlandais. Ton tarif, tu l'apprends sur place, et il est toujours plus élevé. Locaux et touristes coexistent sur les mêmes plages sans jamais se croiser, vraiment. En dessous du folklore, il y a une ville qui travaille, et une industrie qui facture. Le tourisme, c'est comme la mousson : quand ça tombe, tout le monde prend un parapluie. Sauf toi."),
    ("s06", "Le personnage central de Pattaya moderne, c'est le retraité européen. Mille-cinq-cents euros de pension, et là-bas, c'est un salaire de directeur. Villa avec piscine, femme de ménage, masseuse, restaurant tous les soirs. Il se croit roi. Il est client. Il signe un bail qu'il ne comprend pas, achète un appartement en nom d'un Thaï, parce que la loi interdit aux étrangers de posséder un terrain. Le rêve est magnifique. Le notaire, lui, est thaïlandais."),
    ("s07", "Les arnaques, ensuite, c'est le sport national officieux. Le jet-ski loué avec une rayure invisible qui coûte trente mille bahts. Le loyer payé en avance à un propriétaire qui disparaît. Le bar dont tu deviens le copropriétaire, soi-disant. Le placement immobilier qui rapporte douze pour cent par an, garanti, sauf que garanti n'existe pas dans cette langue. La police est courtoise. Le lit de l'hôpital est payant. Et la facture arrive avant le diagnostic."),
    ("i02", "L'entrepreneur à Pattaya. Un ordinateur, un café, une playlist lo-fi, et le mot 'freedom' dans sa bio. Il vend des formations sur comment vivre de ses formations. La boucle est bouclée. Enfin... il vit très bien. C'est son banquier qui ne vit pas."),
    ("s08", "Puis il y a la nouvelle génération : l'influenceur. Il débarque avec un drone et un credo : 'j'ai quitté la France pour vivre ma meilleure vie'. Réveil à midi, coworking, smoothie, screencast d'un compte en banque. Il vend le rêve thaïlandais à des gens coincés dans le métro. Vingt mille abonnés plus tard, il lance sa formation. L'objet du rêve n'est pas la Thaïlande. L'objet du rêve, c'est toi."),
    ("s09", "2020 : le COVID. Frontières fermées. Pattaya devient une ville fantôme du jour au lendemain. Walking Street éteinte, bars rideaux tirés, zéro touriste, des ruelles vides. Les expats remontent en France pour 'voir la famille'. Beaucoup ne reviennent jamais. Les commerçants thaïlandais, eux, restent. Ils économisent, ils attendent, ils sourient quand même. Le pays du sourire a tenu sans public. C'est le détail qu'on oublie toujours."),
    ("s10", "2022 : les frontières rouvrent, et la machine repart. Vingt-cinq millions de visiteurs par an aujourd'hui, dix millions d'étrangers. Les Chinois, les Russes, les Indiens, les Coréens. De nouvelles tours sortent de terre, l'immobilier explose, l'aéroport U-Tapao s'agrandit. Et en dessous, la plage ferme de temps en temps. Pourquoi ? Les eaux usées. Deux millions d'habitants, un réseau de traitement prévu pour un village. Le paradis a une fosse septique. Elle déborde."),
    ("i03", "Le pays du sourire. Officiellement, tout le monde sourit. Officieusement, le sourire thaïlandais a treize versions différentes, et une seule signifie que tout va bien. Laquelle ? Celle de quelqu'un qui ne te connaît pas encore. Enfin... ou qui connaît déjà ton prix."),
    ("s11", "Mais la vraie Pattaya, celle qu'on ne filme pas, c'est autre chose. Le temple Wat Chai Mongkron au bord de l'eau, tranquille le jour. Le marché de nuit, les prix locaux, les écoliers en uniforme, les filets qui partent le matin. La majorité des habitants n'a rien à voir avec le tourisme. C'est une vraie ville, avec de vraies gens, coincée sous une légende qu'elle n'a pas écrite. La légende, elle, rapporte. Alors elle reste."),
    ("s12", "La leçon ? Pattaya ne vend pas une destination. Elle vend une version de toi que tu n'es pas encore. L'homme libre, riche, bronzé, respecté, en short Hawaïen. Le produit, c'est ton complexe. Le prix, c'est ta pension. Et le vendeur, lui, est thaïlandais, et il ne se lève pas avant midi, parce que lui, il n'a pas besoin de rêve."),
    ("s13", "Récapitulons : un village de pêcheurs, quarante mille GI par an, des bombes à côté, des retraités en villa, des jet-skis rayés, des influenceurs au drone, une ville fantôme pendant deux ans, et vingt-cinq millions de touristes. Voilà comment on construit une légende. Avec des néons."),
    ("s14", "Un village de pêcheurs devenu la ville la plus folle de Thaïlande, où tout le monde vient chercher une seconde vie. Si un jour tu y poses les pieds, profite. Mais compte ton argent, et méfie-toi du sourire. Enfin... fais ce que tu veux. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Prix étranger. En Thaïlande, il y a le prix, et il y a le prix pour toi. Le sourire est gratuit. Le reste, c'est le double. Enfin... ça, c'est le prix d'amitié."),
    ("i02", "L'entrepreneur à Pattaya. Un ordinateur, un café, une playlist lo-fi, et le mot 'freedom' dans sa bio. Il vend des formations sur comment vivre de ses formations. La boucle est bouclée. Enfin... lui, il vit très bien. C'est son banquier qui ne vit pas."),
    ("i03", "Le pays du sourire. Officiellement, tout le monde sourit. Officieusement, le sourire thaïlandais a treize versions différentes, et une seule signifie que tout va bien. Enfin... ou qui connaît déjà ton prix."),
    ("i04", "Le paradis a une fosse septique, et elle déborde. Les touristes voient la plage. Les habitants voient la tuyauterie. Moi, sur mon radeau, je connaissais déjà ce problème. Enfin... moi, j'appelais ça la mer."),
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
