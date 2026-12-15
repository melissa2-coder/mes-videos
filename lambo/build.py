#!/usr/bin/env python3
"""Assemble the Alavarenga video: title card, ken-burns scenes, subtitles, ambience mix."""
import os, subprocess, wave, math
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1280, 720, 25
LEAD, TAIL = 0.50, 0.80

TEXTS = {
    's01': "Un riche fermier italien achète la plus belle voiture de sport du monde. Elle tombe en panne sans arrêt. Il va voir le patron en personne pour se plaindre. Et le patron lui répond : va t'occuper de tes tracteurs. Le fermier s'appelle Ferruccio Lamborghini. Et sa vengeance, c'est de construire la marque la plus agressive de la planète. Voici comment une phrase méprisante a créé un mythe.",
    's02': "Ferruccio Lamborghini naît en 1916, dans la campagne italienne, dans une famille de paysans. Pendant la guerre, il devient mécanicien pour l'armée, se fait capturer, et passe des années dans un camp de prisonniers… où il répare des machines. À son retour, l'Italie est en ruines, et les fermes manquent de tracteurs. Lui voit ça. Personne d'autre ne le voit.",
    's03': "Il achète des véhicules militaires en surplus, les démonte, et en fabrique des tracteurs robustes et pas chers. Lamborghini Trattori explose. Le paysan devenu patron devient riche très vite. Trop riche pour un homme comme lui : il s'offre des Jaguar, des Mercedes, des Maserati… et une Ferrari. La 250 GT. Le début des ennuis.",
    's04': "Parce que la Ferrari de Ferruccio, elle, casse. Embrayage fatigué, pannes à répétition, allers-retours à l'atelier. Et le clou du spectacle : en ouvrant le capot, il découvre que le fameux embrayage Ferrari… est le même composant que celui monté sur ses tracteurs. La voiture de rêve partage des pièces avec du matériel agricole. Ferruccio décide d'aller en parler au patron en personne.",
    's05': "Enzo Ferrari est un dieu vivant en Italie. Arrogant, redouté, respecté. Ferruccio se présente chez lui, liste les défauts de la voiture, propose des solutions. Et Enzo, vexé qu'un fabricant de tracteurs donne des leçons, lâche la phrase historique : retourne t'occuper de tes tracteurs. Ferruccio sort sans un mot. Et décide, ce jour-là, de construire lui-même la voiture parfaite.",
    's06': "1963 : Automobili Lamborghini est fondée, à quelques kilomètres de Maranello. Cerise sur le gâteau : Ferruccio recrute des ingénieurs… chassés chez Ferrari, dont celui qui a dessiné la meilleure Ferrari de l'histoire. Il finance tout avec ses tracteurs. Le taureau s'attaque au cheval cabré.",
    's07': "1966 : la Miura. Moteur placé au centre, comme une monoplace de course, silhouette de félidé. Les journalistes cherchent un mot pour décrire ce genre de voiture. Ils n'en trouvent pas : le terme « supercar » est inventé pour elle. La Miura devient la voiture la plus rapide de la production mondiale. Ferrari vient de perdre son monopole sur le rêve.",
    's08': "Le logo ? Un taureau. Le signe zodiacal de Ferruccio, né sous le signe du Taureau. Chaque modèle portera le nom d'un taureau de combat légendaire : Miura, Islero, Murciélago. Sauf une : la Countach. Un mot dialectal qu'un designer a lâché en découvrant la voiture, ébahi. Le nom est resté.",
    's09': "Les années soixante-dix s'annoncent en apothéose : la Countach et ses portes ciseaux qui s'ouvrent vers le ciel, dessinée par Bertone. La voiture la plus folle jamais vue, affichée dans toutes les chambres d'adolescents du monde. Et puis le choc pétrolier de 1973 frappe. Qui achète un V12 de 400 chevaux quand l'essence est rationnée ? Personne.",
    's10': "Les ventes s'effondrent. Ferruccio vend ses parts et part élever du vin dans sa campagne. L'usine change de mains plusieurs fois, dérape, dépose le bilan en 1978. La marque au taureau survit dans le rouge, au rythme des repreneurs successifs, chaque nouveau propriétaire la frôlant du précipice.",
    's11': "1998 : le salut vient d'un endroit improbable. Audi, la filiale allemande de Volkswagen, rachète Lamborghini. La rigueur germanique rencontre la folie italienne. Usine modernisée, moteurs fiabilisés, caractère intact. Le Gallardo devient la Lamborghini la plus vendue de l'histoire. Puis l'Aventador, le Huracán… et même un SUV, l'Urus.",
    's12': "Aujourd'hui : plus de 10 000 voitures vendues par an, des listes d'attente mondiales, et le mot Lamborghini devenu un adjectif pour tout ce qui est excessif et magnifique. L'enfant de paysans moqué par le roi de Maranello a construit un empire mondial.",
    's13': "Et l'ironie finale ? Tout est parti d'un embrayage et d'une phrase de trop. Si Enzo Ferrari avait été poli avec son client ce jour-là, il n'y aurait jamais eu de taureau. Souvenez-vous de ça la prochaine fois que vous répondez sèchement à un client mécontent.",
    's14': 'Un tracteur, une insulte, une revanche. Abonne-toi. Enfin… fais ce que tu veux.',
}
ORDER = ["s%02d" % i for i in range(1, 15)]

os.makedirs("segments", exist_ok=True)
os.makedirs("audio_padded", exist_ok=True)


def wav_dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pad_wav(src, dst, lead, tail):
    with wave.open(src) as w:
        params, frames = w.getparams(), w.readframes(w.getnframes())
    silence = b"\x00" * int((lead * params.framerate) * params.sampwidth * params.nchannels)
    silence2 = b"\x00" * int((tail * params.framerate) * params.sampwidth * params.nchannels)
    with wave.open(dst, "wb") as w:
        w.setparams(params)
        w.writeframes(silence + frames + silence2)


def cover(img, tw, th):
    w, h = img.size
    s = max(tw / w, th / h)
    img = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    w, h = img.size
    x, y = (w - tw) // 2, (h - th) // 2
    return img.crop((x, y, x + tw, y + th))


def card_png(path, lines, sizes=None, bold_first=True):
    img = Image.new("RGB", (W, H), (247, 244, 237))
    d = ImageDraw.Draw(img)
    fpath_b = "fonts/DejaVuSans-Bold.ttf"
    fpath = "fonts/DejaVuSans.ttf"
    y = H // 2 - sum((s[0] if bold_first else s[0]) for s in (sizes or [])) // 2
    for i, (txt, size) in enumerate(lines):
        f = ImageFont.truetype(fpath_b if (bold_first and i == 0) else fpath, size)
        bbox = d.textbbox((0, 0), txt, font=f)
        x = (W - (bbox[2] - bbox[0])) // 2
        d.text((x, y), txt, fill=(20, 20, 20), font=f)
        y += size + 18
    img.save(path)


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-3000:])
    return r


# 1. durations + padded audio
durs = {}
for sid in ORDER:
    src = f"audio/{sid}.wav"
    dst = f"audio_padded/{sid}.wav"
    pad_wav(src, dst, LEAD, TAIL)
    durs[sid] = wav_dur(dst)
print("scene durations:", {k: round(v, 2) for k, v in durs.items()})

# 2. title + outro cards
card_png("title.png", [("LA VENGEANCE DU TRACTEUR", 68), ("Comment Lamborghini est née d'une insulte", 36)])
card_png("outro.png", [("Abonne-toi.", 64), ("Enfin… fais ce que tu veux.", 36)], bold_first=False)

TITLE_D, OUTRO_D, SOURCES_D = 7.0, 4.0, 9.0

def still_video(png, out, dur, zoom_in=True, audio=None):
    frames = int(dur * FPS)
    if zoom_in:
        z = "min(1+0.00030*on,1.14)"
    else:
        z = "max(1.14-0.00030*on,1.0)"
    vf = (f"scale=2560:1440:flags=lanczos,"
          f"zoompan=z='{z}':d={frames}:s={W}x{H}:fps={FPS},"
          f"format=yuv420p,fade=t=in:st=0:d=0.5")
    cmd = [FF, "-y", "-loop", "1", "-i", png, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
           "-t", str(dur), "-vf", vf, "-r", str(FPS),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    run(cmd)

still_video("title.png", "segments/00_title.mp4", TITLE_D, zoom_in=True)
still_video("outro.png", "segments/99_outro.mp4", OUTRO_D, zoom_in=False)
card_png("sources.png", [("Lamborghini : fondée en 1963 par Ferruccio Lamborghini", 32), ("Détail de l'embrayage commun : anecdote rapportée, légende possible", 24)], bold_first=False)
still_video("sources.png", "segments/98_sources.mp4", SOURCES_D, zoom_in=True)

# 3. scene segments with ken-burns
for idx, sid in enumerate(ORDER):
    dur = durs[sid]
    frames = int(round(dur * FPS))
    zoom_in = idx % 2 == 0
    if zoom_in:
        z = f"min(1+{0.10 / max(frames, 1):.6f}*on,1.10)"
    else:
        z = f"max(1.10-{0.10 / max(frames, 1):.6f}*on,1.0)"
    vf = (f"scale=2560:1440:flags=lanczos,"
          f"zoompan=z='{z}':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p")
    cmd = [FF, "-y", "-i", f"images/{sid}.jpg", "-i", f"audio_padded/{sid}.wav",
           "-vf", vf, "-r", str(FPS), "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", "-map", "0:v:0", "-map", "1:a:0", "-shortest",
           f"segments/{sid}.mp4"]
    run(cmd)
    print("segment", sid, f"{dur:.2f}s done")

# 4. concat
with open("concat.txt", "w") as f:
    f.write("file 'segments/00_title.mp4'\n")
    for sid in ORDER:
        f.write(f"file 'segments/{sid}.mp4'\n")
    f.write("file 'segments/99_outro.mp4'\n")
    f.write("file 'segments/98_sources.mp4'\n")
run([FF, "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "concat.mp4"])

# 5. subtitles (.ass), global timeline
offset = TITLE_D
events = []
for sid in ORDER:
    text = TEXTS[sid]
    words = text.split()
    chunks, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 88:
            chunks.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        chunks.append(cur)
    total_chars = sum(len(c) for c in chunks)
    t0 = offset + LEAD
    speech = durs[sid] - LEAD - TAIL
    for c in chunks:
        share = len(c) / total_chars
        t1 = t0 + share * speech
        events.append((t0, min(t1, t0 + share * speech), c))
        t0 = t1
    offset += durs[sid]

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

with open("subs.ass", "w", encoding="utf-8") as f:
    f.write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,38,&H00151515,&H00151515,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,4,1,2,60,60,38,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for a, b, c in events:
        c = c.replace("\n", " ")
        f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{c}\n")

# 6. ambience (slow ocean-ish noise)
total = offset + OUTRO_D + SOURCES_D
sr = 44100
rng = np.random.default_rng(7)
n = int(total * sr)
noise = rng.standard_normal(n).astype(np.float32)
kernel = np.ones(220, dtype=np.float32) / 220
noise = np.convolve(noise, kernel, mode="same")
t = np.arange(n, dtype=np.float32) / sr
swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t) * np.sin(2 * np.pi * 0.013 * t + 1.3)
amb = (noise * swell * 0.05).astype(np.float32)
stereo = np.stack([amb, amb], axis=1)
pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
with wave.open("ambience.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(pcm.tobytes())

# 7. final: burn subs + mix ambience + fades
vf = (f"subtitles=subs.ass:fontsdir=fonts,"
      f"fade=t=in:st=0:d=0.6,fade=t=out:st={total - 1.2:.2f}:d=1.2")
af = ("[0:a]atrim=0:%.3f[va];[1:a]atrim=0:%.3f,afade=t=in:st=0:d=2,afade=t=out:st=%.2f:d=1.5[am];"
      "[va][am]amix=inputs=2:duration=first:normalize=0[aout]" % (total, total, total - 1.8))
run([FF, "-y", "-i", "concat.mp4", "-i", "ambience.wav",
     "-filter_complex", f"[0:v]{vf}[vout];{af}",
     "-map", "[vout]", "-map", "[aout]",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
     "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", "lambo-la-vengeance-du-tracteur.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. thumbnail
th = cover(Image.open("images/s05.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("LA VENGEANCE", f1, 70), ("DU TRACTEUR", f1, 170), ("\"Va t'occuper de tes tracteurs.\"", f2, 300)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-lambo.jpg", quality=90)
print("thumbnail ok")
