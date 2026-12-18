#!/usr/bin/env python3
"""Adidas video (version longue ~9 min): TTS français par scène + durées."""
import asyncio, os, subprocess, wave
import edge_tts
import imageio_ffmpeg

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"

SCENES = [
    ("s01", "Deux frères. Une petite ville allemande. Et une haine tellement solide qu'elle a duré soixante ans, divisé une ville entière, et créé deux des plus grosses marques de sport de la planète. Adidas et Puma. Tout ça, à cause d'une insulte dans un abri anti-bombes. Voici l'histoire d'Adidas. Attache ta ceinture."),
    ("s02", "1923. Herzogenaurach, en Bavière. Adi Dassler revient de la guerre de quatorze avec une seule idée en tête : fabriquer les meilleures chaussures de sport du monde. Problème : zéro argent, zéro usine. Solution : la buanderie de sa mère. Il y installe une machine à coudre et coud des chaussures entre deux lessives. Glamour."),
    ("s03", "Son grand frère Rudi le rejoint. Adi, c'est le timide : il parle aux machines, pas aux gens. Rudi, c'est le commercial : il vendrait des chaussures à un poisson. L'un fabrique, l'autre vend. Ensemble, ils fondent les frères Dassler. Et en 1936, un certain Jesse Owens gagne quatre médailles d'or... dans leurs chaussures. L'affaire décolle."),
    ("s04", "Jeux Olympiques de Berlin, 1936. Le régime veut montrer sa supériorité au monde entier. Adi débarque tranquillement au village olympique avec une mallette de chaussures à pointes, et cherche l'athlète le plus rapide de la planète. Un Américain. Noir. Jesse Owens. Quatre titres olympiques plus tard, les chaussures de la buanderie sont célèbres dans le monde entier. Sauf sur les affiches officielles. Gênant."),
    ("s05", "Puis vient la Seconde Guerre mondiale. Les frères sont mobilisés. Rudi part au front, revient amer. Adi reste, fabrique des chaussures pour l'armée. Rudi, lui, finira en prison après la guerre, à cause d'un rapport rempli par la famille d'Adi. Et puis un soir, dans l'abri anti-bombes, Rudi lâche deux mots sur la famille d'Adi : « Les voilà, ces cochons. » Deux mots. Des milliards de dégâts."),
    ("s06", "1948 : le divorce. Les frères se séparent en pleine nuit. Rudi prend ses affaires, traverse la rivière Aurach, et fonde sa propre usine de l'autre côté. Adi garde la buanderie et l'appelle Adidas : Adi plus Das. Rudi, vexé, choisit Puma. À partir de là, les deux frères ne se parleront plus jamais. Une rivière de trois mètres de large suffit."),
    ("s07", "1949 : Adi enregistre officiellement le nom Adidas, et invente les trois bandes. Trois bandes. C'est tout. Il les coud sur chaque chaussure pour que tout le monde les voie de loin... et accessoirement pour renforcer le cuir. Le design le plus célèbre de l'histoire du sport est donc né d'un renfort de couture. Le marketing, c'est comme ça."),
    ("s08", "Herzogenaurach devient la ville divisée du sport. Chacun choisit son camp : Adidas d'un côté de la rivière, Puma de l'autre. Les commerces prennent parti, les bouchers aussi, les mariages entre les deux rives sont mal vus. Il y a même deux clubs de foot rivaux. Des couples se sont disputés à cause de la marque de leurs chaussures. Sincèrement."),
    ("s09", "1954 : la finale de la Coupe du monde. La Hongrie de Puskás n'a pas perdu un match depuis quatre ans. Et il pleut des cordes sur Berne. Adi a une idée : des crampons vissés, plus courts, adaptés à la boue. Il les installe à la mi-temps. L'Allemagne gagne trois à deux. On appelle ça le Miracle de Berne. Les chaussures n'ont rien eu de miraculeux. Juste des vis."),
    ("s10", "Pendant ce temps, Rudi contre-attaque. Puma signe Pelé, la plus grande star du foot, et lui fait même porter ses chaussures au Mondial 1970 contre un chèque coquet. Deux frères, deux marques, une seule obsession : habiller tous les champions de la planète. Aux Jeux Olympiques, le terrain neutre n'existe pas. On achète les athlètes des deux côtés."),
    ("s11", "Les années soixante-dix : Adidas règne en maître absolu. Aux Jeux de Munich, environ quatre-vingts pour cent des athlètes portent les trois bandes. Pelé lui-même lève les bras devant les photographes... pour bien montrer sa tenue Adidas. Le timide de la buanderie est devenu l'équipementier officiel de la planète. De l'autre côté de la rivière, Rudi ronge son frein."),
    ("s12", "Puis les deux frères meurent, à quelques années d'intervalle, dans les années soixante-dix. Ils sont enterrés dans le même cimetière de Herzogenaurach. Au plus loin possible l'un de l'autre. Même morts, personne n'a osé les rapprocher. Soixante ans de guerre familiale, et un cimetière avec deux extrémités. Personne n'a jamais gagné."),
    ("s13", "Ensuite, la chute. Années quatre-vingt : la course à pied explose, et Adidas regarde passer le train. Nike signe un certain Michael Jordan. Reebok inonde le marché des chaussures de fitness. Adidas, lui, préfère se battre en interne : la famille se déchire, les créatifs s'en vont, les ventes s'effondrent. En 1989, la famille Dassler vend l'entreprise. Soixante-six ans après la buanderie. Fin d'une époque."),
    ("s14", "1990 : Bernard Tapie rachète Adidas pour un franc symbolique. Oui. Un franc. Il redresse la marque, puis s'effondre dans ses propres procès. En 1993, l'entreprise passe entre les mains de Robert Louis-Dreyfus, qui comprend enfin le problème : Adidas vend des produits, Nike vend des rêves. Il relance tout : la rue, la mode, les crampons Predator. Le géant se relève."),
    ("s15", "Années deux mille : la guerre continue, mais le terrain a changé. Adidas rachète Reebok, remonte dans le basket, et équipe les Coupes du monde. Les trois bandes sont partout : les stades, la rue, les clips. Et le petit rival de toujours, Puma, finit racheté par un groupe français. L'histoire reste fidèle à elle-même : ici, personne n'est jamais en paix."),
    ("s16", "2015 : Adidas signe Kanye West et lance les Yeezy. Une basket moche, chère, et vendue par millions. Des milliards de dollars de chiffre d'affaires. La collaboration la plus rentable de l'histoire de la marque. Jusqu'au jour où Kanye tient des propos inexcusables. Adidas coupe tout du jour au lendemain. Des milliards qui s'évaporent. Une seule phrase de trop."),
    ("s17", "Aujourd'hui, Adidas pèse des dizaines de milliards de dollars, et les premières chaussures de la buanderie sont exposées dans le musée de la marque. À Herzogenaurach, la rivière coule toujours, Puma existe toujours de l'autre côté, et les deux clubs de foot se détestent toujours. Trois mètres d'eau. Ça marque un homme."),
    ("s18", "La leçon ? Adidas et Puma n'ont jamais été de simples marques de sport. C'est une dispute de famille qui a très mal tourné. Deux frères qui ne se sont plus jamais parlé, une ville coupée en deux, et des milliards de chaussures vendues. La rancune, visiblement, ça embauche. Je ne le recommande pas. J'ai essayé avec un océan. Ça fait mal."),
    ("s19", "Récapitulons : une buanderie, quatre médailles d'or, une insulte dans un abri, une rivière, des crampons vissés, un miracle, deux frères morts fâchés, un franc symbolique, et un rappeur qui a fait fondre des milliards en une journée. Voilà comment on construit une marque de sport. Et le secret de la construction, c'était juste de ne pas s'aimer."),
    ("s20", "Adidas, c'est donc trois bandes cousues par un timide dans la buanderie de sa mère, devenues le logo le plus porté du sport mondial. Soixante ans de guerre familiale. Un empire. Et si un jour tu passes à Herzogenaurach, choisis ton camp. Ici, on ne pardonne rien. Abonne-toi. Enfin... fais ce que tu veux."),
]

INTERLUDES = [
    ("i01", "Oui, l'histoire d'Adidas commence par humilier un dictateur aux Jeux Olympiques. Pas mal comme origine story. Moi, ma meilleure performance sportive, c'est d'avoir survécu quatre cent trente-huit jours en mer. On n'a clairement pas les mêmes sponsors."),
    ("i02", "Deux frères qui se détestent pour de bon. Mon frère et moi, on s'est disputés pour une manette de jeu. Il a gagné. Je suis parti en mer. Coïncidence ? Aucune idée. Mais j'y repense, maintenant."),
    ("i03", "Une rivière de trois mètres. Trois mètres. Et plus jamais un mot entre deux frères. Moi et mon frère, on s'est réconciliés pour les fêtes. Enfin... il m'a réconcilié. J'avais pas le choix, c'était lui la manette."),
    ("i04", "Le secret du Miracle de Berne, c'est donc des crampons vissés à la mi-temps. Pas de magie. Pas de destin. Des vis et de la boue. Comme quoi la différence entre la légende et la catastrophe, c'est souvent un bricolage de dernière minute."),
    ("i05", "Enterrés aux deux bouts du même cimetière. Même leurs tombes ne se parlent pas. Moi, quand viendra mon heure, mettez-moi près de la mer. Pas des cailloux. De l'eau. Merci d'avance, les gars."),
    ("i06", "Un franc symbolique pour racheter une des plus grandes marques du monde. Et moi qui croyais que mon radeau de fortune était le plus grand bricolage de l'histoire. Non. Le record reste à la France."),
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
