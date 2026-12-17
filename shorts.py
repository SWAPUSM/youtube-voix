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


def chunks(words, max_words=4, max_gap=0.35, max_chars=20):
    """Petits groupes de mots qui tiennent toujours sur UNE ligne (pas de saut haut/bas)."""
    out, cur = [], []
    for w in words:
        size = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (len(cur) >= max_words or size > max_chars or w["s"] - cur[-1]["e"] > max_gap):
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
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,5,2,2,40,40,470,1
Style: Title,Anton,88,&H00FFFFFF,&H00FFFFFF,&H004224E8,&H004224E8,0,0,0,0,100,100,1,0,3,16,0,8,70,70,170,1
Style: End,Anton,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,24,0,{{end_al}},80,80,{{end_mv}},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    head = head.replace("{end_al}", "2" if cover else "5").replace("{end_mv}", "300" if cover else "0")
    lines = [f"Dialogue: 1,{ass_time(0)},{ass_time(dur - (tail if cover else 0))},Title,,0,0,0,,{title.upper()}"]
    groups = chunks(words)
    for gi, ch in enumerate(groups):
        a, b = ch[0]["s"] - t0, ch[-1]["e"] - t0 + 0.12
        if gi + 1 < len(groups):   # jamais deux legendes en meme temps (sinon elles s'empilent)
            b = min(b, groups[gi + 1][0]["s"] - t0 - 0.01)
        if a > dur - tail:
            break
        text = " ".join(w["w"] for w in ch).strip()
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{{\\fad(60,0)}}{text}")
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


def find_start(words, para, phrase):
    """Debut du Short a une phrase precise du paragraphe (pour sauter un titre de chapitre)."""
    import re
    norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
    target = [norm(x) for x in phrase.split() if norm(x)]
    ws = [w for w in words if para["start"] - 0.05 <= w["s"] <= para["end"] + 0.05]
    toks = [norm(w["w"]) for w in ws]
    for i in range(len(toks)):
        if toks[i:i + len(target)] == target:
            return ws[i]["s"] - 0.12
    print("phrase de depart introuvable :", phrase)
    return para["start"] - 0.15


def hook_montage(sh, work, dur, src, shots, specs, paras):
    """Fond de l'accroche : des morceaux courts des plus belles videos et photos (sans texte a l'ecran),
    pris dans la video longue et recadres en vertical, en coupes rapides."""
    lo, hi = paras[sh["from"]]["start"], paras[sh["to"]]["end"]
    cands = []
    for x in shots:
        if x["kind"] not in ("clip", "img"):
            continue
        sp = specs.get(x["key"], {})
        if sp.get("card") or sp.get("profile") or sp.get("style") == "side":   # (les etiquettes, en haut a gauche, sortent du cadre vertical)
            continue
        lim = (x.get("cues") or {}).get("big", x["dur"]) - 0.15 if sp.get("big") else x["dur"] - 0.15
        if lim - 0.25 < 0.6:
            continue
        mid = x["t0"] + x["dur"] / 2
        dist = 0 if lo <= mid <= hi else min(abs(mid - lo), abs(mid - hi))
        cands.append((dist - (5 if x["kind"] == "clip" else 0), dict(x, _lim=lim)))
    if sh.get("hook_shots"):   # plans choisis a la main (dans l'ordre) : 4 rapides puis les lents
        byk = {x["key"]: x for x in shots}
        allc = {c[1]["key"]: c[1] for c in cands}
        chosen = []
        for ref in sh["hook_shots"]:            # "cle" ou "cle@decalage" (en secondes dans le plan)
            k, _, off = ref.partition("@")
            if k not in byk:
                continue
            x = dict(allc.get(k) or dict(byk[k], _lim=byk[k]["dur"] - 0.15))
            if off:
                x["t0"] += float(off); x["_lim"] -= float(off)
            chosen.append(x)
        fast, slow = chosen[:4], chosen[4:]
        rest = max(0.0, dur - 2.6)
        seg2 = rest / len(slow) + 0.05 if slow else 0
        for x in slow:
            if x["_lim"] - 0.25 < seg2:
                print(f"accroche {sh['key']}: plan {x['key']} trop court ({x['_lim']:.1f}s < {seg2:.1f}s)")
        return _hook_render(sh, work, dur, src, fast, slow, seg2, rest)
    if len(cands) < 3:
        return None
    # 4 coupes rapides pendant le grand titre (2,6 s), puis des plans plus longs (~2,2 s) pour la suite
    best = [c[1] for c in sorted(cands, key=lambda c: c[0])]
    fast = best[:4]
    rest = max(0.0, dur - 2.6)
    n2 = max(1, round(rest / 2.2)) if rest > 0.5 else 0
    seg2 = rest / n2 + 0.05 if n2 else 0
    slow = [x for x in best[4:] if x["_lim"] - 0.25 >= seg2][:n2]
    if len(slow) < n2:        # pas assez de longs plans : on etire ceux qu'on a
        n2 = max(1, len(slow)) if slow else 0
        seg2 = rest / n2 + 0.05 if n2 else 0
        slow = slow[:n2] or best[:1]
    fast.sort(key=lambda x: x["t0"]); slow.sort(key=lambda x: x["t0"])
    return _hook_render(sh, work, dur, src, fast, slow, seg2, rest)


def _hook_render(sh, work, dur, src, fast, slow, seg2, rest):
    picks = fast + slow
    segs = [2.6 / len(fast) + 0.02] * len(fast) + [seg2 or rest + 0.05] * len(slow)
    n = len(picks)
    inputs, parts = [], []
    for i, x in enumerate(picks):   # une entree par morceau (lecture rapide, peu de memoire)
        inputs += ["-ss", f"{x['t0'] + 0.25:.3f}", "-t", f"{segs[i]:.3f}", "-i", str(src)]
        parts.append(f"[{i}:v]fps=30,scale=-2:2300,crop=1080:1920:(iw-1080)/2:360,setsar=1,setpts=PTS-STARTPTS[s{i}]")
    vf = ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    out = work / f"hook_{sh['key']}_bg.mp4"
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", vf, "-map", "[v]",
                        "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(out)], check=True)
        return out
    except Exception as err:
        print("montage d'accroche impossible :", err)
        return None


def make_hook(sh, work, cover_img, theme, src=None, shots=None, specs=None, paras=None):
    """Accroche des 3 premieres secondes : une phrase choc dite par la meme voix, sur une image forte."""
    import numpy as np
    import wave
    import make_voice as MV
    import audio_fx as FX
    import render_hf
    voice = sh.get("voice", "am_fenrir")
    pipe = MV.get_pipeline(voice)
    chunks, ws, t = MV.run_pipeline(pipe, MV.apply_pronunciations(sh["hook"]), 0.25, voice, sh.get("hook_speed", 1.0))
    sr = MV.SAMPLE_RATE
    voice_audio = np.concatenate([np.zeros(int(0.25 * sr), np.float32)] + chunks)
    dur = len(voice_audio) / sr + 0.35
    n = int(dur * sr)
    mix = np.zeros(n, np.float32)
    mix[:len(voice_audio)] += voice_audio * 0.95
    # bruitages : un impact au debut, une montee qui mene a la suite
    fx = np.zeros(int(dur * FX.SR) + 1)
    FX.add(fx, 0.02, FX.impact(1.0) * 0.5)
    FX.add(fx, max(0, dur - 1.4), FX.riser(1.4) * 0.6)
    fxr = np.interp(np.arange(n) / sr, np.arange(len(fx)) / FX.SR, fx)
    mix = np.clip(mix + fxr * 0.14, -1, 1)
    wav = work / f"hook_{sh['key']}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    silent = work / f"hook_{sh['key']}_v.mp4"
    th = {"accent": theme.get("accent", [232, 36, 66]), "gold": theme.get("gold", [255, 200, 60])}
    bg = hook_montage(sh, work, dur, src, shots, specs, paras) if (src and shots) else None
    if bg:   # titre transparent par-dessus un montage rapide des meilleurs plans du Short
        txt = work / f"hook_{sh['key']}_t.mov"
        render_hf.render("hook", txt, dur, 1080, 1920, {"img": "", "line": sh.get("hook_line", ""), "transparent": True},
                         {}, th, alpha=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bg), "-i", str(txt), "-filter_complex",
                        "[0:v]eq=saturation=1.15:contrast=1.05,format=yuv420p[b];[b][1:v]overlay=0:0:format=auto,"
                        "format=yuv420p[v]", "-map", "[v]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "16", "-r", "30", str(silent)], check=True)
    else:
        render_hf.render("hook", silent, dur, 1080, 1920, {"img": str(cover_img) if cover_img else "",
                                                           "line": sh.get("hook_line", "")}, {}, th)
    out = work / f"hook_{sh['key']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-af", "aresample=48000", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                    "-shortest", str(out)], check=True)
    return out, ws, dur

OUTRO = "The full story is on our channel. Follow Hidden Empires."


def make_outro(sh, work):
    """Phrase de fin dite par la meme voix, sur la miniature : invite a s'abonner."""
    import numpy as np
    import wave
    import make_voice as MV
    voice = sh.get("voice", "am_fenrir")
    pipe = MV.get_pipeline(voice)
    chunks, ws, t = MV.run_pipeline(pipe, MV.apply_pronunciations(sh.get("outro", OUTRO)), 0.15, voice, 1.0)
    sr = MV.SAMPLE_RATE
    audio = np.concatenate([np.zeros(int(0.15 * sr), np.float32)] + chunks) * 0.95
    dur = len(audio) / sr + 0.45
    audio = np.concatenate([audio, np.zeros(int(0.45 * sr), np.float32)])
    wav = work / f"outro_{sh['key']}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    return wav, ws, dur


def main(name):
    vdir, work = Path("videos") / name, Path("work") / name
    scenes = json.loads((vdir / "scenes.json").read_text())
    timing = json.loads((Path("audio") / f"{name}.json").read_text())
    paras = {p["index"]: p for p in timing["paragraphs"]}
    src = work / f"{name}.mp4"
    channel = scenes.get("channel", "")
    made = []
    shots = json.loads((vdir / "shots.json").read_text()) if (vdir / "shots.json").exists() else []
    specs = {f"{sc['p']}.{k}": sp for sc in scenes["scenes"] for k, sp in enumerate(sc["shots"])}
    extra = vdir / "shorts_extra.json"   # reglages de Shorts ajoutes apres coup (sans relancer la video longue)
    if extra.exists():
        ex = json.loads(extra.read_text(encoding="utf-8"))
        for sh in scenes.get("shorts", []):
            sh.update(ex.get(sh["key"], {}))
    for sh in scenes.get("shorts", []):
        a = 0.0 if sh["from"] == 1 else paras[sh["from"]]["start"] - 0.15
        if sh.get("start_at"):
            a = find_start(timing["words"], paras[sh["from"]], sh["start_at"])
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
            hook = None
            if sh.get("hook") and cover:
                try:
                    hook = make_hook(sh, work, info.get("cover"), scenes.get("theme", {}), src, shots, specs, paras)
                except Exception as err:
                    print("accroche impossible :", err)
            outro = None
            if cover and hook and sh.get("outro", OUTRO):
                try:
                    outro = make_outro(sh, work)
                except Exception as err:
                    print("fin parlee impossible :", err)
            if cover and hook:   # accroche + histoire + miniature (+ phrase d'abonnement)
                hk, hwords, hd = hook
                tail = max(2.7, outro[2]) if outro else 2.7
                dur = hd + body + tail
                allw = [dict(w) for w in hwords] + [dict(w, s=w["s"] - a + hd, e=w["e"] - a + hd) for w in words]
                if outro:
                    allw += [dict(w, s=w["s"] + hd + body, e=w["e"] + hd + body) for w in outro[1]]
                build_ass(ass, sh["title"], allw, 0.0, dur, channel, tail=tail, cover=True)
                vf = (f"[0:v]trim={off:.3f}:{off + body:.3f},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[m];"
                      f"[2:v]loop=loop=-1:size=1:start=0,trim=0:{tail},fps=30,scale=1080:1920,setsar=1,"
                      f"format=yuv420p,setpts=PTS-STARTPTS[c];"
                      f"[3:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[h];"
                      f"[h][m][c]concat=n=3:v=1:a=0,ass={ass}:fontsdir={FONT_DIR}[out];"
                      f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{hd:.3f},apad=whole_dur={hd:.3f}[ha];"
                      f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{body:.2f},asetpts=PTS-STARTPTS[ba];"
                      + (f"[4:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={tail:.3f}[oa];"
                         f"[ha][ba][oa]concat=n=3:v=0:a=1[aud]" if outro else
                         f"[ha][ba]concat=n=2:v=0:a=1,apad=pad_dur={tail}[aud]"))
                (work / f"short_{sh['key']}.json").write_text(json.dumps({"thumb_ms": int((hd + body + 0.3) * 1000),
                                                                           "dur": round(dur, 2)}))
                extra = ["-i", str(cover), "-i", str(hk)] + (["-i", str(outro[0])] if outro else [])
            elif cover:   # fin = la miniature (2,7 s), que Buffer prend comme couverture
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
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(vs), "-ss", f"{a:.2f}", "-t", f"{body + 3:.2f}",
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
