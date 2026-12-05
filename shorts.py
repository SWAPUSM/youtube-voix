"""Shorts verticaux (TikTok, Instagram Reels, YouTube Shorts) tires de la video finale.

Usage : python shorts.py shein
Lit videos/<nom>/scenes.json -> "shorts": [{"key", "title", "from", "to"}]  (numeros de paragraphes)
Ecrit work/<nom>/short_<key>.mp4 (1080x1920) :
  - la video au milieu, un fond flou de la meme image derriere
  - un titre en haut, les sous-titres mot par mot en bas (le mot dit s'allume en jaune)
  - une fin "Full story on YouTube"
"""
import json
import subprocess
import sys
from pathlib import Path

FONT_DIR = "fonts"


def ass_time(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def chunks(words, max_words=3, max_gap=0.35):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w["s"] - cur[-1]["e"] > max_gap):
            out.append(cur)
            cur = []
        cur.append(w)
        if w["w"].rstrip()[-1:] in ".?!,:;":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def build_ass(path, title, words, t0, dur, channel, tail=2.2, cover=False):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,104,&H0040D6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,7,3,2,60,60,430,1
Style: Title,Anton,88,&H00FFFFFF,&H00FFFFFF,&H004224E8,&H004224E8,0,0,0,0,100,100,1,0,3,16,0,8,70,70,170,1
Style: End,Anton,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,24,0,{{end_al}},80,80,{{end_mv}},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    head = head.replace("{end_al}", "2" if cover else "5").replace("{end_mv}", "300" if cover else "0")
    lines = [f"Dialogue: 1,{ass_time(0)},{ass_time(dur - (tail if cover else 0))},Title,,0,0,0,,{title.upper()}"]
    for ch in chunks(words):
        a, b = ch[0]["s"] - t0, ch[-1]["e"] - t0 + 0.12
        if a > dur - tail:
            break
        parts, prev = [], a
        for w in ch:
            k = max(1, int(round((w["s"] - t0 - prev) * 100)))
            prev = w["s"] - t0
            parts.append(f"{{\\k{k}}}{w['w'].upper()} ")
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{''.join(parts).strip()}")
    lines.append(f"Dialogue: 2,{ass_time(dur - 2.2)},{ass_time(dur)},End,,0,0,0,,"
                 f"FULL STORY ON YOUTUBE\\N{{\\c&H0040D6FF&}}{channel.upper()}")
    Path(path).write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def make_cover(photo, title, accent, out):
    """Miniature du Short (1080x1920) : vraie photo, titre en gros dans la zone 3:4 du profil Instagram."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 1080, 1920
    im = Image.open(photo).convert("RGB")
    sc = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    shade = Image.new("L", (W, H))
    d = ImageDraw.Draw(shade)
    for y in range(H):   # plus sombre au centre, la ou est le titre
        dist = abs(y - 900) / 900
        d.line([(0, y), (W, y)], fill=int(200 - 110 * min(1, dist)))
    im = Image.composite(Image.new("RGB", (W, H), (8, 8, 12)), im, shade)
    d = ImageDraw.Draw(im)
    font_path = str(Path(FONT_DIR) / "Anton-Regular.ttf")
    words = title.replace("\\N", " ").upper().split()
    size = 230
    while size > 90:   # le plus gros possible, sur 4 lignes au maximum
        f = ImageFont.truetype(font_path, size)
        lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and d.textlength(t, font=f) > W - 110:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
        if len(lines) <= 4 and max(d.textlength(l, font=f) for l in lines) <= W - 110:
            break
        size -= 8
    lh = int(size * 1.12)
    total = lh * len(lines)
    y = 900 - total // 2
    kf = ImageFont.truetype(font_path, 54)
    k = "HIDDEN EMPIRES"
    kw = d.textlength(k, font=kf)
    d.rectangle([W / 2 - kw / 2 - 22, y - 120, W / 2 + kw / 2 + 22, y - 40], fill=tuple(accent))
    d.text((W / 2, y - 80), k, font=kf, fill=(255, 255, 255), anchor="mm")
    for i, l in enumerate(lines):
        col = tuple(accent) if (i >= (len(lines) + 1) // 2 and len(lines) > 1) else (255, 255, 255)
        d.text((W / 2, y + lh * i + lh // 2), l, font=f, fill=col, anchor="mm", stroke_width=6,
               stroke_fill=(0, 0, 0))
    logo = Image.open("assets/logo.png").convert("RGBA")
    logo = logo.resize((int(logo.width * 110 / logo.height), 110))
    im.paste(logo, (W // 2 - logo.width // 2, y + total + 60), logo)
    im.save(out, quality=92)
    return out


def main(name):
    vdir, work = Path("videos") / name, Path("work") / name
    scenes = json.loads((vdir / "scenes.json").read_text())
    timing = json.loads((Path("audio") / f"{name}.json").read_text())
    paras = {p["index"]: p for p in timing["paragraphs"]}
    src = work / f"{name}.mp4"
    channel = scenes.get("channel", "")
    made = []
    for sh in scenes.get("shorts", []):
        a = 0.0 if sh["from"] == 1 else paras[sh["from"]]["start"] - 0.15
        b = paras[sh["to"]]["end"] - 0.5 + 2.2    # on coupe avant la transition suivante, + la carte de fin
        dur = b - a
        words = [w for w in timing["words"] if a <= w["s"] < b - 2.2]
        ass = work / f"short_{sh['key']}.ass"
        build_ass(ass, sh["title"], words, a, dur, channel)
        out = work / f"short_{sh['key']}.mp4"
        vs = work / f"vshort_{sh['key']}.mp4"
        if vs.exists():   # vrai Short vertical fabrique par motion.py --vertical
            info = json.loads((work / f"vshort_{sh['key']}.json").read_text())
            off = a - info["t0"]
            body = dur - 2.2
            cover = None
            if info.get("cover"):
                try:
                    accent = scenes.get("theme", {}).get("accent", [232, 36, 66])
                    cover = make_cover(info["cover"], sh["title"], accent, work / f"cover_{sh['key']}.jpg")
                except Exception as err:
                    print("miniature impossible :", err)
            if cover:   # fin = la miniature (2,7 s), que Buffer prend comme couverture
                tail = 2.7
                dur = body + tail
                build_ass(ass, sh["title"], words, a, dur, channel, tail=tail, cover=True)
                vf = (f"[0:v]trim={off:.3f}:{off + body:.3f},setpts=PTS-STARTPTS[m];"
                      f"[2:v]loop=loop=-1:size=1:start=0,trim=0:{tail},fps=30,scale=1080:1920,setsar=1,"
                      f"format=yuv420p,setpts=PTS-STARTPTS[c];"
                      f"[m]format=yuv420p,setsar=1[m2];[m2][c]concat=n=2:v=1:a=0,ass={ass}:fontsdir={FONT_DIR}[out];"
                      f"[1:a]atrim=0:{body:.2f},asetpts=PTS-STARTPTS,apad=pad_dur={tail}[aud]")
                (work / f"short_{sh['key']}.json").write_text(json.dumps({"thumb_ms": int((body + 0.3) * 1000),
                                                                           "dur": round(dur, 2)}))
                extra = ["-i", str(cover)]
            else:
                vf = (f"[0:v]trim={off:.3f}:{off + body:.3f},setpts=PTS-STARTPTS,"
                      f"tpad=stop_mode=clone:stop_duration=2.2,ass={ass}:fontsdir={FONT_DIR}[out];"
                      f"[1:a]atrim=0:{body:.2f},asetpts=PTS-STARTPTS,apad=pad_dur=2.2[aud]")
                extra = []
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(vs), "-ss", f"{a:.2f}", "-t", f"{dur:.2f}",
                   "-i", str(src)] + extra + ["-filter_complex", vf, "-map", "[out]", "-map", "[aud]", "-t", f"{dur:.2f}",
                   "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                   "-b:a", "160k", "-movflags", "+faststart", str(out)]
            subprocess.run(cmd, check=True)
            made.append(out)
            print(f"short vertical {sh['key']}: {dur:.0f}s -> {out}")
            continue
        fg_y = 540
        body = dur - 2.2
        vf = (f"[0:v]trim=0:{body:.2f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2.2,split[a][b];"
              f"[a]scale=-2:1920,crop=1080:1920,boxblur=24:2,eq=brightness=-0.18[bg];"
              f"[b]scale=1300:-2,crop=1080:ih,setsar=1[fg];"
              f"[bg][fg]overlay=0:{fg_y}[v];"
              f"[v]ass={ass}:fontsdir={FONT_DIR}[subs];"
              f"[1:v]scale=-1:96,format=rgba,colorchannelmixer=aa=0.85[logo];"
              f"[subs][logo]overlay=W-w-44:{fg_y + 731 - 96 - 30}[out]")
        vf += f";[0:a]atrim=0:{body:.2f},asetpts=PTS-STARTPTS,apad=pad_dur=2.2[aud]"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{dur:.2f}", "-i", str(src), "-i", "assets/logo.png",
               "-filter_complex", vf, "-map", "[out]", "-map", "[aud]", "-c:v", "libx264", "-preset", "medium",
               "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        made.append(out)
        print(f"short {sh['key']}: {dur:.0f}s -> {out}")
    return made


if __name__ == "__main__":
    main(sys.argv[1])
