#!/usr/bin/env python3
"""Assemble the Alavarenga video: title card, ken-burns scenes, subtitles, ambience mix."""
import os, subprocess, wave, math
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1280, 720, 25
LEAD, TAIL = 0.40, 0.55

TEXTS = {
    "s01": "En novembre 2012, un homme part pêcher des requins pour un week-end. Il rentre chez lui… 438 jours plus tard. À la rame. Enfin, sans rame. Sans moteur. Sans nourriture. Sans rien. Et pourtant, il est vivant. Voilà l'histoire de Salvador Alvarenga. Accroche-toi.",
    "s02": "Salvador, c'est un pêcheur salvadorien installé au Mexique. Trente-six ans, costaud, avec une chance de survie en mer largement supérieure à la moyenne. Parce que ce gars-là… ne sait même pas nager. Oui. Le gars qui va survivre plus d'un an en pleine mer ne sait pas nager. Retiens ça, ça va être drôle.",
    "s03": "Le 17 novembre 2012, il embarque avec un apprenti, Ezequiel, sur un bateau de sept mètres. Le plan : sortir deux jours, pêcher des requins, rentrer, toucher le cash. Simple.",
    "s04": "Sauf que la météo avait d'autres projets. Une tempête s'annonce. Le patron dit : allez-y, ça va tenir. Spoiler : ça n'a pas tenu. En pleine nuit, le moteur meurt. La radio aussi. Et la tempête les pousse carrément au large.",
    "s05": "Ils appellent au secours. Sauf que le gars du ranch qui les avait vus partir… a oublié de prévenir les secours. Bravo. Encore un qui méritait une promotion.",
    "s06": "Pendant trois jours, ils dérivent. Ils mangent des poissons volants qui atterrissent dans le bateau. Oui, le buffet vient à eux, c'est le seul point positif de l'histoire. Puis un oiseau s'écrase sur le pont. Ils le mangent aussi.",
    "s07": "Mais Ezequiel, le jeune apprenti, refuse de boire l'eau de pluie, refuse de manger le poisson cru. Son corps lâche. Quatre jours plus tard, il meurt. Salvador est seul, en pleine mer, avec un mort pour seul passager. Et là, il fait un truc qu'on ne peut même pas juger : il parle au corps d'Ezequiel pendant des heures, pour ne pas perdre la tête. Puis un matin… le corps a disparu. On ne sait pas ce qui s'est passé cette nuit-là. Et honnêtement ? On ne veut pas savoir.",
    "s08": "À partir de là, Salvador décide de survivre. Pas de négocier. Survivre. Son quotidien pendant plus d'un an : attraper des poissons volants à la main. Oui, à la main. Fabriquer des hameçons avec des déchets métalliques trouvés dans l'océan. Parce que la mer est tellement polluée que même les détritus deviennent des outils de survie.",
    "s09": "Pour boire ? De l'eau de pluie, collectée dans un conteneur. Et quand il n'y a pas de pluie pendant des semaines ? Il boit son urine. On avait dit qu'on voulait pas savoir. On savait quand même.",
    "s10": "Les mois passent. Sa peau se décolle, ses ongles poussent dans ses chairs, il maigrit de presque trente kilos. Il voit des cargos passer au loin. Il crie. Il agite les bras. Ils ne le voient pas. Tu survis quatre cents jours en mangeant des oiseaux crus, et le seul humain que tu croises te prend pour un rocher.",
    "s11": "À un moment, il pense même au suicide. Mais il se dit qu'il ne peut pas le faire sans l'accord de sa mère. Alors il décide de demander à sa fille de quatorze ans. Qui vit à plusieurs milliers de kilomètres. Et qui, donc, ne peut pas lui répondre. C'est absurde. Et pourtant, c'est ce qui l'a maintenu en vie.",
    "s12": "Finalement, après 438 jours, un point noir apparaît à l'horizon. Une île. Une vraie. Le 30 janvier 2014, son bateau s'échoue sur un récif. Deux habitants le trouvent, squelettique, la barbe jusqu'aux genoux. Ils pensent d'abord à un fou. Puis ils comprennent. Le gars qui ne savait pas nager vient de survivre quatorze mois en pleine mer. Près de neuf mille kilomètres à la dérive. C'est le record mondial. Un record que personne ne veut battre, on est d'accord.",
    "s13": "La suite ? Presque plus ironique. On l'accuse d'abord d'être un espion cubain. Puis d'avoir tué son coéquipier. Les analyses confirment finalement son histoire. Il retrouve sa fille, écrit un livre… et retourne pêcher. En mer. Respect. Ou folie pure. Les deux.",
    "s14": "Quatre cent trente-huit jours. Sans équipement. Sans plan. Sans savoir nager. Et tout ça, pour un gars qui voulait juste pêcher un requin et rentrer avant dimanche. Abonne-toi. Enfin… fais ce que tu veux.",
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
card_png("title.png", [("438 JOURS EN MER", 84), ("L'histoire vraie de Salvador Alvarenga", 40), ("Franchement c'est ça", 30)])
card_png("outro.png", [("Abonne-toi.", 64), ("Enfin… fais ce que tu veux.", 36)], bold_first=False)

TITLE_D, OUTRO_D, SOURCES_D = 6.0, 4.0, 8.0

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
card_png("sources.png", [("Histoire vraie — Salvador Alvarenga, 2012-2014", 34), ("Record de survie en mer : 438 jours", 28)], bold_first=False)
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
     "-movflags", "+faststart", "alvarenga-438-jours.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. thumbnail
th = cover(Image.open("images/s01.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("438 JOURS", f1, 70), ("EN MER", f1, 170), ("Seul. Sans rien. 14 mois.", f2, 300)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-alvarenga.jpg", quality=90)
print("thumbnail ok")
