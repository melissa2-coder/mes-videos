#!/usr/bin/env python3
"""BMW cartoon v2 : title card, scènes ken-burns, MINI-VIDÉOS interludes animées,
sous-titres globaux, ambience mix."""
import os, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1280, 720, 25
LEAD, TAIL = 0.50, 0.80          # scènes
ILEAD, ITAIL = 0.50, 0.50        # interludes (frames = dur + 1.0)

TEXTS = {
    "s01": "En 1971, une étudiante en design reçoit trente-cinq dollars pour dessiner un logo. Ce logo vaut aujourd'hui plus de vingt-six milliards de dollars. Elle ne le savait pas. Et son patron non plus. Voici l'histoire de Nike. Accroche-toi.",
    "s02": "Tout commence en 1964. Un coach d'athlétisme, Bill Bowerman, et un coureur moyennement doué, Phil Knight, décident de vendre des chaussures japonaises… depuis le coffre d'une voiture. Leur boîte s'appelle Blue Ribbon Sports. Traduction : zéro glamour, zéro budget, tout dans le coffre.",
    "s03": "Pour obtenir le contrat avec le fabricant japonais Onitsuka, Knight raconte au téléphone que sa société existe déjà. Elle n'existe pas. Il improvise un nom, signe, et fonde la boîte dans la foulée. L'entreprise est née d'un mensonge. Excellent début.",
    "s04": "Pendant ce temps, le coach Bowerman bricole des semelles dans son garage. Son arme secrète ? Le gaufrier de sa femme. Il verse du caoutchouc dedans, et paf : la semelle gaufrée qui accroche la piste. Sa femme n'a jamais vraiment pardonné. La course à pied, elle, a tout changé.",
    "s05": "1971 : les Japonais, fatigués des litiges, décident de les virer et de vendre en direct. Fin du monde ? Non. Knight avait déjà une usine en préparation, une marque à inventer, et un nom sorti d'un rêve : Nike, la déesse grecque de la victoire. Le deuxième choix ? Dimension Six. On est passés très, très près du ridicule.",
    "s06": "Le logo, le fameux Swoosh, est dessiné par Carolyn Davidson, une étudiante. Rémunération : trente-cinq dollars, environ deux heures de travail. Des années plus tard, la marque la rappelle pour la remercier : une bague en diamant gravée du Swoosh… et des actions. Aujourd'hui, ces actions valent une fortune. Le plus gros pourboire de l'histoire du design.",
    "s07": "1984 : Nike joue sa survie et parie tout sur un rookie de basket, Michael Jordan. Lui, il veut signer chez Adidas. C'est sa mère qui le pousse à aller écouter Nike. Résultat : les Air Jordan, prévues pour trois millions de ventes, en écoulent cent vingt-six millions. Le plus gros pari de l'histoire de la mode sportive. Gagné.",
    "s08": "1988 : le slogan. Just Do It s'inspire des derniers mots d'un condamné à mort, Gary Gilmore : Let's do it. Un publicitaire trouve la phrase, la retourne, et en fait le mantra de plusieurs générations. Personne ne connaît l'origine. Maintenant, si.",
    "s09": "Puis, les scandales. Des ateliers clandestins en Asie, des conditions de travail indignes, des manifestations sur tous les continents. Nike devient le symbole de la mondialisation qui dérape. La marque promet de changer… et finit par transformer ses excuses en campagne publicitaire. Le culot a du bon.",
    "s10": "Aujourd'hui : le Swoosh est l'un des logos les plus reconnaissables de la planète, plus de cinquante milliards de dollars de chiffre d'affaires, des milliards de paires vendues. Et devinez ce qui est exposé au musée de la marque ? Le gaufrier. Le vrai. Celui de madame Bowerman. Il n'a pas eu le choix.",
    "s11": "La suite, presque ironique : la chaussure la plus chère jamais vendue aux enchères, c'est une paire de Jordan. Deux millions deux cent mille dollars. Pour des baskets. L'argent ne court plus, les gars. Il dribble.",
    "s12": "Et le logo ? Le Swoosh n'a jamais changé. Pas une ligne modifiée en cinquante ans. Le design le plus rentable de l'histoire, payé trente-cinq dollars. Il a fallu des années au patron pour comprendre ce qu'il avait acheté ce jour-là.",
    "s13": "La leçon ? Nike ne vend pas des chaussures. Elle vend l'idée que tu pourrais devenir quelqu'un de mieux. Ça marche tellement bien que j'y ai cru. Et pourtant, je ne cours jamais. Jamais.",
    "s14": "De trente-cinq dollars à vingt-six milliards : un mensonge au téléphone, un gaufrier volé à sa femme, et une déesse grecque. Abonne-toi. Enfin… fais ce que tu veux.",
}

INTERLUDE_LINES = {
    "i01": "Salut, c'est encore moi. Le gars de la dérive. Cette fois, pas d'océan : juste un coffre de voiture plein de baskets.",
    "i02": "Née d'un mensonge au téléphone. Franchement, même mon cargo était plus honnête. Bon. Il m'a abandonné aussi.",
    "i03": "Sa mère a dit oui à Nike à la place d'Adidas. Résultat : un milliard. Maman a toujours raison. La mienne aussi. Normalement.",
    "i04": "La leçon ? Un gaufrier peut causer plus de dégâts qu'une tempête. Moi, la tempête, je m'en souviens encore.",
}

# timeline : cards + scènes + interludes dans l'ordre de montage
ORDER = ["00_title", "s01", "i01", "s02", "s03", "i02", "s04", "s05", "s06", "s07",
         "i03", "s08", "s09", "s10", "i04", "s11", "s12", "s13", "s14", "99_outro", "98_sources"]

os.makedirs("segments", exist_ok=True)
os.makedirs("audio_padded", exist_ok=True)


def wav_dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pad_wav(src, dst, lead, tail, exact=None):
    with wave.open(src) as w:
        params, frames = w.getparams(), w.readframes(w.getnframes())
    lead_n = int(lead * params.framerate)
    tail_n = int(tail * params.framerate)
    if exact is not None:
        tail_n = max(0, int(exact * params.framerate) - lead_n - len(frames) // (params.sampwidth * params.nchannels))
    silence = b"\x00" * (lead_n * params.sampwidth * params.nchannels)
    silence2 = b"\x00" * (tail_n * params.sampwidth * params.nchannels)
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


def card_png(path, lines, bold_first=True):
    img = Image.new("RGB", (W, H), (247, 244, 237))
    d = ImageDraw.Draw(img)
    y = H // 2 - sum(sz for _, sz in lines) // 2 - 20
    for i, (txt, size) in enumerate(lines):
        f = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf" if (bold_first and i == 0)
                               else "fonts/DejaVuSans.ttf", size)
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((W - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f)
        y += size + 18
    img.save(path)


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-3000:])
    return r


# 1. durées + audio paddy ; timeline globale
durs = {}
for key in ORDER:
    if key in ("00_title", "99_outro", "98_sources"):
        continue
    kind = "scene" if key.startswith("s") else "inter"
    lead, tail = (LEAD, TAIL) if kind == "scene" else (ILEAD, ITAIL)
    if kind == "scene":
        pad_wav(f"audio/{key}.wav", f"audio_padded/{key}.wav", lead, tail)
    else:
        n_frames = int((wav_dur(f"audio/{key}.wav") + 1.0) * FPS)
        pad_wav(f"audio/{key}.wav", f"audio_padded/{key}.wav", lead, tail, exact=n_frames / FPS)
    durs[key] = wav_dur(f"audio_padded/{key}.wav")
print("durations:", {k: round(v, 2) for k, v in durs.items()})

# 2. cartes
card_png("title.png", [("L'HISTOIRE DE NIKE", 84), ("Un gaufrier, un mensonge et 26 milliards — la vraie histoire", 34)])
card_png("outro.png", [("Abonne-toi.", 64), ("Enfin… fais ce que tu veux.", 36)], bold_first=False)
card_png("sources.png", [("Sources : histoire de Nike / Blue Ribbon Sports, 1964-2024", 30),
                         ("Swoosh (Carolyn Davidson, 1971), Air Jordan (1984), « Just Do It » (1988)", 26),
                         ("Miniature : illustration stickman originale", 24)], bold_first=False)

TITLE_D, OUTRO_D, SOURCES_D = 7.0, 4.0, 9.0


def still_video(png, out, dur, zoom_in=True):
    frames = int(dur * FPS)
    z = "min(1+0.00030*on,1.14)" if zoom_in else "max(1.14-0.00030*on,1.0)"
    vf = (f"scale=2560:1440:flags=lanczos,"
          f"zoompan=z='{z}':d={frames}:s={W}x{H}:fps={FPS},"
          f"format=yuv420p,fade=t=in:st=0:d=0.5")
    run([FF, "-y", "-loop", "1", "-i", png, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-t", str(dur), "-vf", vf, "-r", str(FPS),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-c:a", "aac", "-b:a", "160k", "-shortest", out])


still_video("title.png", "segments/00_title.mp4", TITLE_D, zoom_in=True)
still_video("outro.png", "segments/99_outro.mp4", OUTRO_D, zoom_in=False)
still_video("sources.png", "segments/98_sources.mp4", SOURCES_D, zoom_in=True)

# 3. segments
for key in ORDER:
    if key in ("00_title", "99_outro", "98_sources"):
        continue
    dur = durs[key]
    if key.startswith("s"):
        frames = int(round(dur * FPS))
        zoom_in = int(key[1:]) % 2 == 1
        z = (f"min(1+{0.10 / max(frames, 1):.6f}*on,1.10)" if zoom_in
             else f"max(1.10-{0.10 / max(frames, 1):.6f}*on,1.0)")
        vf = (f"scale=2560:1440:flags=lanczos,"
              f"zoompan=z='{z}':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p")
        run([FF, "-y", "-i", f"images/{key}.jpg", "-i", f"audio_padded/{key}.wav",
             "-vf", vf, "-r", str(FPS), "-t", f"{dur:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-c:a", "aac", "-b:a", "160k", "-map", "0:v:0", "-map", "1:a:0", "-shortest",
             f"segments/{key}.mp4"])
    else:
        fr_dir = f"/tmp/iframes_{key}"
        n_frames = int((wav_dur(f"audio/{key}.wav") + 1.0) * FPS)
        run([FF, "-y", "-framerate", str(FPS), "-i", f"{fr_dir}/%04d.jpg",
             "-i", f"audio_padded/{key}.wav", "-r", str(FPS), "-t", f"{dur:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-c:a", "aac", "-b:a", "160k", "-map", "0:v:0", "-map", "1:a:0", "-shortest",
             f"segments/{key}.mp4"])
    print("segment", key, f"{dur:.2f}s done")

# 4. concat
with open("concat.txt", "w") as f:
    for key in ORDER:
        f.write(f"file 'segments/{key}.mp4'\n")
run([FF, "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "concat.mp4"])

# 5. sous-titres : timeline globale (scènes + interludes)
offset = TITLE_D
events = []


def add_chunked(text, t0, speech):
    words = text.split()
    chunks, cur = [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 88:
            chunks.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        chunks.append(cur)
    total_chars = sum(len(c) for c in chunks)
    for c in chunks:
        share = len(c) / total_chars
        events.append((t0, t0 + share * speech, c))
        t0 += share * speech


for key in ORDER:
    if key == "00_title":
        continue
    if key == "99_outro":
        offset += OUTRO_D
        continue
    if key == "98_sources":
        offset += SOURCES_D
        continue
    dur = durs[key]
    if key.startswith("s"):
        add_chunked(TEXTS[key], offset + LEAD, dur - LEAD - TAIL)
    else:
        add_chunked(INTERLUDE_LINES[key], offset + ILEAD, dur - ILEAD - ITAIL)
    offset += dur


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

# 6. ambience
total = offset
sr = 44100
rng = np.random.default_rng(11)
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

# 7. final : sous-titres + ambience + fondus
vf = (f"subtitles=subs.ass:fontsdir=fonts,"
      f"fade=t=in:st=0:d=0.6,fade=t=out:st={total - 1.2:.2f}:d=1.2")
af = ("[0:a]atrim=0:%.3f[va];[1:a]atrim=0:%.3f,afade=t=in:st=0:d=2,afade=t=out:st=%.2f:d=1.5[am];"
      "[va][am]amix=inputs=2:duration=first:normalize=0[aout]" % (total, total, total - 1.8))
run([FF, "-y", "-i", "concat.mp4", "-i", "ambience.wav",
     "-filter_complex", f"[0:v]{vf}[vout];{af}",
     "-map", "[vout]", "-map", "[aout]",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
     "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", "nike-lhistoire-complete-stickman.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. miniature (le héros + le logo géant)
th = cover(Image.open("images/s01.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("L'HISTOIRE DE NIKE", f1, 60), ("Un logo payé 35 dollars", f2, 170)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-nike.jpg", quality=90)
print("thumbnail ok")
