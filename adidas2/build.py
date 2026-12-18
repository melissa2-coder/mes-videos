#!/usr/bin/env python3
"""Adidas (version longue) : title card, scènes ken-burns, 6 MINI-VIDÉOS interludes,
sous-titres globaux, ambience mix."""
import os, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import imageio_ffmpeg

from make_tts_adidas import SCENES, INTERLUDES

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1280, 720, 25
LEAD, TAIL = 0.50, 0.80
ILEAD, ITAIL = 0.50, 0.50

TEXTS = dict(SCENES)
INTERLUDE_LINES = dict(INTERLUDES)

# timeline : cards + scènes + interludes dans l'ordre de montage
ORDER = ["00_title", "s01", "s02", "s03", "s04", "i01", "s05", "i02", "s06", "i03",
         "s07", "s08", "s09", "i04", "s10", "s11", "s12", "i05", "s13", "s14", "i06",
         "s15", "s16", "s17", "s18", "s19", "s20", "99_outro", "98_sources"]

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
card_png("title.png", [("L'HISTOIRE D'ADIDAS", 84),
                       ("Deux frères, une rivière et 60 ans de guerre — la vraie histoire", 32)])
card_png("outro.png", [("Abonne-toi.", 64), ("Enfin… fais ce que tu veux.", 36)], bold_first=False)
card_png("sources.png", [("Sources : histoire d'Adidas et de Puma (frères Dassler, 1923-2024)", 28),
                         ("Miracle de Berne (1954), Munich 1972, rachat Tapie (1990), Yeezy (2015-2022)", 25),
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
        run([FF, "-y", "-framerate", str(FPS), "-i", f"{fr_dir}/%04d.jpg",
             "-i", f"audio_padded/{key}.wav", "-r", str(FPS), "-t", f"{dur:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-c:a", "aac", "-b:a", "160k", "-map", "0:v:0", "-map", "1:a:0", "-shortest",
             f"segments/{key}.mp4"])
    print("segment", key, f"{dur:.2f}s done", flush=True)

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
     "-movflags", "+faststart", "adidas-lhistoire-complete-stickman.mp4"])
print("TOTAL:", round(total, 1), "s")

# 8. miniature (le héros + titre)
th = cover(Image.open("images/s01.jpg").convert("RGB"), 1280, 720)
d = ImageDraw.Draw(th)
f1 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 88)
f2 = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 44)
for txt, f, y in [("L'HISTOIRE D'ADIDAS", f1, 60), ("Une guerre de frères de 60 ans", f2, 170)]:
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((1280 - (bb[2] - bb[0])) // 2, y), txt, fill=(20, 20, 20), font=f,
           stroke_width=6, stroke_fill=(247, 244, 237))
th.save("thumbnail-adidas.jpg", quality=90)
print("thumbnail ok")
