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
    "s01": "En 1959, BMW est à quelques semaines de mourir. Les banques refusent de prêter, les usines tournent à vide, et Mercedes se prépare à racheter la marque… pour ses usines. Un plan de sauvetage improbable, une assemblée électrique, et une voiture en forme d'œuf plus tard : BMW vaut aujourd'hui plus de cinquante milliards d'euros. Voici comment la marque a failli disparaître. Et comment elle s'en est sortie.",
    "s02": "Tout commence en 1916, à Munich. BMW, c'est alors Bayerische Motoren Werke : des moteurs d'avions. Et pas n'importe lesquels. L'avion du Baron Rouge, l'as des as de la Première Guerre mondiale, était motorisé par BMW. La marque naît littéralement dans la guerre.",
    "s03": "Problème : en 1918, l'Allemagne perd. Et le traité de Versailles interdit aux Allemands de fabriquer des avions. Panique. BMW bricole : des freins de trains, des moteurs de moto, puis des motos complètes. Au passage, le fameux logo bleu et blanc ? Ce n'est pas une hélice. C'est le drapeau de la Bavière. Le mythe de l'hélice a été inventé de toutes pièces par une publicité en 1929. Et il fonctionne toujours, un siècle plus tard.",
    "s04": "Dans les années trente, BMW se relance avec des voitures de sport. La 328 écrase les courses et devient une légende. Tout sourit. Et c'est exactement là que tout s'effondre.",
    "s05": "Seconde Guerre mondiale : les usines produisent pour l'armée, sont bombardées, puis confisquées. Pire : l'usine d'Eisenach se retrouve derrière le rideau de fer, et continue de fabriquer des voitures… sans BMW, sous un autre nom. La marque doit tout recommencer, de zéro, dans une Allemagne en ruines.",
    "s06": "Années cinquante : BMW sort des limousines de luxe magnifiques… que personne ne peut s'offrir. L'Allemagne veut des voitures pas chères, BMW vend du prestige. Résultat : les ventes s'effondrent, les dettes explosent.",
    "s07": "Le salut vient d'Italie : une mini-voiture bizarre, l'Isetta. Une porte à l'avant, un moteur de moto, la taille d'un réfrigérateur. BMW la fabrique sous licence, et l'œuf à roulettes devient un hit : plus de 160 000 exemplaires vendus. La marque respire. Mais c'est un pansement sur une hémorragie.",
    "s08": "Décembre 1959 : l'assemblée générale vote la fusion avec Daimler-Benz. Traduction : BMW disparaît. Et là, un actionnaire, Herbert Quandt, refuse. Il met plus d'argent sur la table, double la mise, et sauve la marque à quelques voix près. Sans lui, vous rouleriez tous en Mercedes.",
    "s09": "1961 : la revanche. La BMW 1500, dite « Nouvelle Classe » : la bonne voiture, au bon moment, au bon prix. Suivie par la 2002, la compacte sportive qui invente un segment entier. BMW n'est plus une survivante : c'est une marque qui gagne des courses et des clients.",
    "s10": "Puis BMW comprend quelque chose que les autres n'avaient pas saisi : on n'achète pas une voiture, on achète une sensation. « Plaisir de conduire » devient la signature mondiale. En 1972, la division M est créée, et la M3 deviendra la sportive la plus vendue de l'histoire. Le tour est joué.",
    "s11": "Ensuite, la marque avale le monde. Elle rachète Mini en 1994, et après un passage à vide coûteux, garde le joyau et revend le reste. En 1998, bataille féroce contre Volkswagen pour Rolls-Royce : Volkswagen repart avec l'usine et Bentley… et BMW repart avec le nom. L'ironie parfaite.",
    "s12": "Aujourd'hui : plus de trente usines, des millions de voitures par an, une valeur de plus de cinquante milliards d'euros, et une transition électrique lancée avec la série i. La marque aux quadrants bleus et blancs est passée de moteurs d'avions interdits à l'une des marques les plus connues de la planète.",
    "s13": "Et le meilleur ? Le logo, celui que tout le monde croit être une hélice d'avion, n'en a jamais été une. Un siècle de légende, construit sur une publicité mensongère.",
    "s14": "De 1916 à aujourd'hui : deux guerres, deux interdictions, une quasi-faillite, et un œuf à roulettes. Abonne-toi. Enfin… fais ce que tu veux.",
}

INTERLUDE_LINES = {
    "i01": "Salut, c'est encore moi. Le gars de la dérive. Cette fois, exit le bateau : place aux voitures.",
    "i02": "Donc non, jamais une hélice. Un drapeau bavarois. On arrête le mythe ici.",
    "i03": "Un œuf à roulettes a sauvé BMW. Franchement, plus crédible que ma dérive.",
    "i04": "La leçon ? Vends une sensation, pas un objet. Moi, mon cargo, je l'attends toujours.",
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
card_png("title.png", [("L'HISTOIRE DE BMW", 84), ("Des moteurs d'avion à la M3 — la vraie histoire", 36)])
card_png("outro.png", [("Abonne-toi.", 64), ("Enfin… fais ce que tu veux.", 36)], bold_first=False)
card_png("sources.png", [("Sources : Bayerische Motoren Werke — histoire de la marque, 1916-2024", 30),
                         ("Isetta, BMW 1500 « Neue Klasse », BMW M (1972)", 26),
                         ("Miniature : illustration cartoon originale", 24)], bold_first=False)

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
     "-movflags", "+faststart", "bmw-lhistoire-complete-cartoon.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. miniature (le héros + le logo géant)
th = cover(Image.open("images/s03.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("L'HISTOIRE DE BMW", f1, 60), ("1959 : elle a failli disparaître", f2, 170)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-bmw2.jpg", quality=90)
print("thumbnail ok")
