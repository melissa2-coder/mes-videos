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
    's01': "En 1963, Henry Ford II veut acheter Ferrari. Les négociations avancent, le contrat est prêt, les cash florissants. Et Enzo Ferrari dit non. À la dernière minute, avec la classe d'un camion. Vexé au plus haut point, Ford prend une décision de milliardaire blessé : il va battre Ferrari là où ça fait le plus mal. Aux 24 Heures du Mans. Ce qui suit est l'une des guerres les plus folles de l'histoire industrielle.",
    's02': "Le contexte. Ferrari, c'est un petit constructeur italien qui domine la course automobile mondiale. Les 24 Heures du Mans ? Il les gagne six fois de suite. Enzo est un tyran génial : il vend des voitures de route aux riches pour financer ses voitures de course. Tout l'argent part dans les moteurs. Les clients attendent des mois. Ils paient quand même.",
    's03': "En face, Ford, c'est le géant américain. Des millions de voitures vendues, mais une image qui vieillit mal : pour les jeunes, Ford, c'est la marque de papa. Un cadre, Lee Iacocca, a l'idée du siècle : racheter Ferrari, récupérer le sel, la gloire, la course. Henry Ford II rencontre Enzo. L'accord est proche : environ dix-huit millions de dollars. De quoi faire de Ferrari la filiale course de Ford.",
    's04': "Et puis, au dernier moment, Enzo refuse. Officiellement parce que Ford veut contrôler sa compétition. Officieusement, avec une pique bien sentie sur les voitures de fermiers américains. Il signera finalement avec Fiat quelques années plus tard. Mais en 1963, l'humiliation est publique. À Dearborn, Henry Ford II enrage. Et lance une mission à ses équipes : écrasez Ferrari au Mans.",
    's05': 'Ford crée une division course et dépense sans compter. Objectif : une voiture de course construite en un an. Le GT40. Résultat 1964 : échec cuisant, toutes les voitures abandonnent. Résultat 1965 : échec encore. La presse se moque, Ferrari souffle. Deux saisons, des dizaines de millions brûlés, zéro victoire.',
    's06': "Alors Ford appelle Carroll Shelby, le Texan qui a déjà battu Ferrari avec des voitures signées de son nom. Character fort, gueule de bois légendaire, aversion particulière pour Enzo. Shelby reprend le programme, vire ce qui traîne, et transforme le GT40 en arme : moteur V8 de sept litres, freins refroidis, équipe militaire. L'Amérique attaque en 1966.",
    's07': 'Le Mans, juin 1966. Sous la pluie, les GT40 dominent, les Ferrari cassent. En fin de course, Ford a trois voitures aux trois premières places. Le directeur de course organise une arrivée en photo : les trois Ford franchissent la ligne main dans la main. Mais derrière la mise en scène, la victoire est donnée à la voiture du deuxième rang. Ken Miles, celui qui a mené toute la course, se fait voler son triomphe par des managers. Il mourra en course quelques mois plus tard. La victoire a un goût amer.',
    's08': "Ford enchaîne : 1967, victoire. 1968, victoire. 1969, quatrième victoire consécutive. Quatre fois de suite, le constructeur de Dearborn bat le maître de Maranello sur son propre terrain. Ferrari, dégoûté, boude le Mans. L'humiliation est totale, et le slogan de Ford, « total performance », devient une légende du marketing.",
    's09': "Et l'ironie de l'histoire ? Ford arrête tout en 1969, mission accomplie. Le GT40, né de la rage d'un patron vexé, devient un mythe absolu : les exemplaires d'origine se vendent aujourd'hui à plus de dix millions de dollars pièce, et Hollywood racontera l'histoire au cinéma en 2019, avec Matt Damon dans le rôle de Shelby.",
    's10': "De son côté, Enzo Ferrari digère, signe avec Fiat en 1969 — Fiat prend la moitié, lui garde le contrôle de la course — et continue de gagner partout ailleurs. La Formule 1, les titres, les légendes. Le vieux lion n'a jamais reconnu sa défaite au Mans. Il n'en a jamais parlé, en fait.",
    's11': "La suite est connue : Ford redevient désirable, la Mustang cartonne, et Ferrari devient l'une des marques les plus valorisées de la planète quand elle entre en bourse en 2015, à une valorisation supérieure à celle de Ford. Relisez la phrase : Ferrari, qui produit une fraction des voitures de Ford, valait plus cher que Ford.",
    's12': "Alors qui a gagné ? Ford a eu ses quatre victoires, son film, son mythe. Enzo a gardé son indépendance, son nom sur les voitures, et la postérité. Réponse honnête : tout le monde. Et c'est ce qui rend cette guerre si bonne à raconter.",
    's13': "Mais retenez la leçon du début : tout est parti d'un refus et d'une pique de trop. Les plus grandes légendes de l'industrie sont souvent nées d'une humiliation. Ford ne voulait pas une voiture. Il voulait une revanche.",
    's14': 'Dix-huit millions refusés. Quatre victoires au Mans. Une guerre de milliardaires. Abonne-toi. Enfin… fais ce que tu veux.',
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
card_png("title.png", [("FERRARI CONTRE FORD", 68), ("La guerre des 24 Heures du Mans, 1963-1969", 36)])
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
card_png("sources.png", [("Ford v Ferrari : 18 M$ refusés en 1963", 32), ("4 victoires consécutives de Ford au Mans, 1966-1969", 24)], bold_first=False)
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
     "-movflags", "+faststart", "ferrari-la-guerre-du-mans.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. thumbnail
th = cover(Image.open("images/s07.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("FERRARI", f1, 70), ("CONTRE FORD", f1, 170), ("La guerre des milliardaires.", f2, 300)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-ferrari.jpg", quality=90)
print("thumbnail ok")
