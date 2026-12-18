#!/usr/bin/env python3
"""Coca-Cola (version longue ~7 min): TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Une boisson inventée par un pharmacien drogué aux antalgiques, devenue la marque la plus célèbre de la planète, qui a changé la couleur du Père Noël et dont la recette dort dans un coffre-fort. Voici l'histoire du Coca-Cola. Accroche-toi."),
    ("s02", "1886, Atlanta. John Pemberton, pharmacien blessé pendant la guerre de Sécession, accroché à la morphine, cherche un remède miracle. Il mélange des feuilles de coca et des noix de kola avec de l'eau gazeuse. Résultat vendu cinq cents le verre, à la fontaine du drugstore. Neuf verres par jour. Neuf. Le compte est lent au début."),
    ("s03", "Le comptable de l'histoire, Frank Robinson, a un talent caché : la calligraphie. Il écrit Coca-Cola avec une jolie écriture bouclée, et propose le nom. Ce logo ne changera presque jamais. Le produit, lui, changeait de recette presque tous les mois. Le logo, première vraie fortune de la marque."),
    ("s04", "1888 : Pemberton meurt ruiné et malade. Avant de partir, il vend des parts de sa formule à peu près n'importe qui. Un homme d'affaires, Asa Candler, récupère finalement les droits pour deux mille trois cents dollars. Deux mille trois cents. Aujourd'hui, la marque pèse plus de deux cents milliards. Probablement la meilleure affaire de l'histoire du commerce."),
    ("s05", "1899 : deux avocats achètent les droits d'embouteillage pour un dollar. Un dollar. Un seul. Ils pensent faire une petite affaire tranquille en bouteilles. Résultat : un empire. Candler, lui, est persuadé que les bouteilles sont une mode passagère. La mode dure toujours."),
    ("s06", "La vraie invention de Coca-Cola, ce n'est pas le goût. C'est le marketing. Coupons d'essai gratuits par millions, calendriers, horloges murales, verres gravés, cadeaux partout. D'abord on donne, ensuite on fait aimer, ensuite on fait payer. La recette moderne de la pub, inventée trente ans avant la télévision."),
    ("i02", "Des millions de coupons gratuits, des horloges murales, des verres gravés. Coca-Cola a inventé le cadeau qu'on remplace par un abonnement. Moi, le seul verre gravé que j'ai eu, c'était à bord. Et il fuyait."),
    ("s07", "1915 : la bouteille contour. Le cahier des charges est absurde : il faut une bouteille reconnaissable dans l'obscurité, cassée en morceaux, ou même au toucher. Des designers sortent une forme de courge. Des milliards de gens la reconnaissent aujourd'hui les yeux fermés. Littéralement l'objectif du cahier des charges."),
    ("s08", "Années trente : le Père Noël. Avant Coca-Cola, il est vert, bleu, beige ou gris, selon les pays et les pubs. Coca-Cola le met en rouge et blanc, souriant, round, avec une barbe blanche impeccable. Trente ans de campagnes plus tard, le monde entier est persuadé que le Père Noël a toujours été rouge. Un soda vient de redessiner une légende de mille ans."),
    ("i03", "Un soda qui a repeint le Père Noël. La prochaine fois, je vous raconte comment une marque de lessive a inventé les vacances. Enfin non. Ça, c'était les congés payés. Pardon."),
    ("s09", "Seconde Guerre mondiale : le patron promet que chaque soldat américain aura son Coca pour cinq cents, où qu'il soit dans le monde. Soixante-quatre usines suivent l'armée de front en front. Les soldats reviennent accros, et le monde entier a découvert la boisson. Plan marketing génial, déguisé en acte patriotique. Les deux, en fait."),
    ("s10", "1985 : New Coke. La marque décide de changer sa recette secrète après quatre-vingt-dix-neuf ans. Quatre cent mille appels de colère, des lignes téléphoniques dédiées, des manifestations, des clubs de défense de l'ancienne formule. Soixante-dix-neuf jours plus tard, ils ramènent l'ancienne. Les ventes explosent. Accident ou plan machiavélique ? Personne ne le saura jamais. Génial, dans les deux cas."),
    ("i04", "Changer la recette, attendre la crise, ramener l'ancienne, regarder les ventes monter. Soit c'est la plus grosse bourde de l'histoire de la pub, soit le coup le plus fin. Comme le raïs, personne ne saura jamais."),
    ("s11", "La fameuse recette secrète : écrite sur un papier, enfermée dans un coffre d'une banque d'Atlanta en 1925, puis déplacée en 2011 dans le musée de la marque, dans un coffre géant que les visiteurs peuvent contempler. Un secret si secret qu'on l'expose. La discrétion, eux, ils la mettent en vitrine."),
    ("s12", "Aujourd'hui : près de deux milliards de verres servis par jour, dans plus de deux cents pays. Et un détail croustillant : la formule d'origine contenait des feuilles de coca. Encore aujourd'hui, une seule entreprise au monde a le droit d'importer des feuilles de coca décocaïnées pour aromatiser le Coca. Oui, ça existe. Non, c'est pas toi."),
    ("s13", "La leçon ? Coca-Cola ne vend pas une boisson. Il vend le bonheur en bouteille, la nostalgie, les retrouvailles, la famille. Ça marche tellement bien que les gens ont oublié le goût. Et franchement, entre nous, le goût... bof."),
    ("s14", "Récapitulons : un pharmacien morphinomane, un comptable qui écrivait joli, deux avocats avec un dollar, un Père Noël repeint, une armée nourrie au soda, une bouteille reconnaissable au toucher, et une bourde devenue coup de génie. Voilà comment on fabrique une légende mondiale."),
    ("s15", "Une potion d'apothicaire devenue la marque la plus connue de la planète, servie deux milliards de fois par jour. Si un jour tu mets la main sur la recette, fais-en ce que tu veux. Mais ferme la porte derrière toi. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Deux mille trois cents dollars pour la formule du Coca-Cola. Et moi qui me plains d'avoir troqué mon radeau contre des sardines. Enfin... en vrai, j'aurais dû garder les sardines."),
    ("i02", "Des millions de coupons gratuits, des horloges murales, des verres gravés. Coca-Cola a inventé le cadeau qui rend accro. Moi, le seul verre gravé que j'ai eu, c'était à bord du cargo. Et il fuyait."),
    ("i03", "Un soda qui a repeint le Père Noël. Moi, à la dérive, j'ai juste repeint mon radeau. Deux fois. Enfin... j'ai versé l'eau de mer dessus. C'était pas du beau travail."),
    ("i04", "Changer la recette, créer la panique, ramener l'ancienne, regarder les ventes décoller. Soit c'est la plus grosse bourde de la pub, soit le coup le plus fin de l'histoire. Personne ne saura jamais. C'est ça, le génie."),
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
