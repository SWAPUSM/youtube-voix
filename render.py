"""
Monte une video YouTube a partir de :
  - la voix off  : audio/<nom>.mp3 et ses temps audio/<nom>.json (faits par make_voice.py)
  - le decoupage : videos/<nom>/scenes.json (quelles images, quels textes, a quel paragraphe)

Images : Wikimedia Commons puis Openverse, seulement sous licences libres qui autorisent
l'usage commercial et la modification (domaine public, CC0, CC BY). Les credits sont ecrits
dans videos/<nom>/credits.md.

Usage : python render.py <nom> [--offline]
  --offline : pas d'internet, les images sont remplacees par des fonds de couleur (pour tester).
"""

import hashlib
import html
import json
import math
import random
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent
W, H, FPS = 1920, 1080, 30
BIG_W, BIG_H = 3840, 2160          # images agrandies pour un mouvement fluide
UA = "youtube-voix-bot/1.0 (https://github.com/SWAPUSM/youtube-voix)"

NAVY = (11, 15, 26)
RED = (232, 36, 66)
YELLOW = (255, 204, 41)
WHITE = (255, 255, 255)
GREY = (190, 198, 214)

FONT_ANTON = str(ROOT / "fonts" / "Anton-Regular.ttf")
FONT_BOLD = str(ROOT / "fonts" / "Montserrat-Bold.ttf")
FONT_SEMI = str(ROOT / "fonts" / "Montserrat-SemiBold.ttf")

BAD_WORDS = ("logo", "icon", "flag of", "coat of arms", "diagram", "screenshot", "map of",
             "chart", "seal of", "signature", "emblem", "portrait")


# ---------------------------------------------------------------- outils

def run(cmd):
    subprocess.run(cmd, check=True)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_size(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1], box


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if text_size(draw, test, f)[0] <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, path, size, max_w, max_lines=2, min_size=40):
    while size > min_size:
        f = font(path, size)
        if len(wrap(draw, text, f, max_w)) <= max_lines:
            return f
        size -= 6
    return font(path, min_size)


def draw_lines(draw, lines, f, cx, y, fill, spacing=1.08, anchor="center", x_left=0):
    for line in lines:
        w, h, box = text_size(draw, line, f)
        x = cx - w / 2 if anchor == "center" else x_left
        draw.text((x - box[0], y - box[1]), line, font=f, fill=fill)
        y += int(f.size * spacing)
    return y


def number_like(text):
    return bool(re.match(r"^[\s~≈<>+\-−$€£#0-9]", text or ""))


def strip_html(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url, dest, tries=3):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60 if tries > 1 else 25) as r:
                dest.write_bytes(r.read())
            return True
        except Exception as err:
            print(f"    telechargement rate ({err}), nouvel essai")
            time.sleep(2 + attempt * 3)
    return False


# ---------------------------------------------------------------- recherche d'images

def license_ok(lic):
    lic = (lic or "").strip()
    low = lic.lower()
    if any(x in low for x in ("-sa", " sa ", "nc", "nd", "fair use", "non-free")):
        return False
    return bool(re.match(r"^(cc0|public domain|pd|cc by \d|cc-by-\d|cc by$|cc-by$)", low))


def search_commons(query, relaxed=False):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": "6", "gsrlimit": "30",
        "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "2560",
    }
    data = get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {}) or {}
        lic = meta.get("LicenseShortName", {}).get("value", "")
        title = p.get("title", "")
        w, h = info.get("width", 0), info.get("height", 0)
        if info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if relaxed:   # portraits, affiches : verticales et plus petites acceptees
            if not license_ok(lic) or w < 450 or h == 0 or not (0.55 <= w / h <= 2.4):
                continue
            if any(b in title.lower() for b in BAD_WORDS if b != "portrait"):
                continue
        else:
            if not license_ok(lic) or w < 1500 or h == 0 or not (1.25 <= w / h <= 2.4):
                continue
            if any(b in title.lower() for b in BAD_WORDS):
                continue
        out.append({
            "id": "commons:" + title,
            "url": info.get("thumburl") or info.get("url"),
            "title": title.replace("File:", ""),
            "author": strip_html(meta.get("Artist", {}).get("value", "")) or "Unknown",
            "license": lic,
            "page": info.get("descriptionurl", ""),
            "source": "Wikimedia Commons",
        })
    return out


def search_openverse(query, relaxed=False):
    params = {"q": query, "license": "by,cc0,pdm", "aspect_ratio": "wide",
              "size": "large", "page_size": "20", "mature": "false"}
    if relaxed:
        params.pop("aspect_ratio")
        params["size"] = "medium"
    data = get_json("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(params))
    out = []
    for r in data.get("results", []):
        w, h = r.get("width") or 0, r.get("height") or 0
        if w and not relaxed and (w < 1500 or not (1.25 <= w / max(h, 1) <= 2.4)):
            continue
        if w and relaxed and (w < 450 or not (0.55 <= w / max(h, 1) <= 2.4)):
            continue
        if any(b in (r.get("title") or "").lower() for b in BAD_WORDS):
            continue
        lic = f"CC {r.get('license', '').upper()} {r.get('license_version', '')}".strip()
        if r.get("license") in ("cc0", "pdm"):
            lic = "CC0" if r.get("license") == "cc0" else "Public domain"
        out.append({
            "id": "openverse:" + r.get("id", ""),
            "url": r.get("url"),
            "title": r.get("title") or "Untitled",
            "author": r.get("creator") or "Unknown",
            "license": lic,
            "page": r.get("foreign_landing_url") or r.get("url"),
            "source": r.get("source") or "Openverse",
            "thumb": r.get("thumbnail"),
        })
    return out


class ImageFinder:
    def __init__(self, cache: Path, offline: bool):
        self.cache = cache
        self.offline = offline
        self.used = set()
        cache.mkdir(parents=True, exist_ok=True)

    def fetch(self, cand):
        """Telecharge une photo deja choisie dans candidates.json."""
        if self.offline or not cand:
            return None
        raw = self.cache / (hashlib.md5(cand["url"].encode()).hexdigest() + ".src")
        if not raw.exists() and not download(cand["url"], raw):
            return None
        try:
            Image.open(raw).convert("RGB")
        except Exception:
            return None
        self.used.add(cand["id"])
        return {**cand, "file": str(raw)}

    def find(self, queries, seed):
        if isinstance(queries, str):
            queries = [queries]
        if self.offline:
            return None
        for q in queries:
            for engine in (search_commons, search_openverse):
                try:
                    results = engine(q)
                except Exception as err:
                    print(f"    recherche '{q}' ({engine.__name__}) impossible : {err}")
                    results = []
                time.sleep(0.3)
                for r in results:
                    if r["id"] in self.used or not r.get("url"):
                        continue
                    name = hashlib.md5(r["url"].encode()).hexdigest()
                    raw = self.cache / f"{name}.src"
                    if not raw.exists() and not download(r["url"], raw):
                        continue
                    try:
                        img = Image.open(raw).convert("RGB")
                    except Exception:
                        continue
                    if img.width < 1200:
                        continue
                    self.used.add(r["id"])
                    r["query"] = q
                    r["file"] = str(raw)
                    return r
        return None


# ---------------------------------------------------------------- images fixes

def cover(img, w, h):
    scale = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * scale), math.ceil(img.height * scale)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def background(seed=0):
    """Fond sombre avec un leger degrade et une lueur."""
    img = Image.new("RGB", (W, H), NAVY)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(glow)
    rnd = random.Random(seed)
    cx, cy = rnd.choice([(W * 0.2, H * 0.2), (W * 0.8, H * 0.3), (W * 0.5, H * 0.9)])
    d.ellipse((cx - 900, cy - 700, cx + 900, cy + 700), fill=(60, 22, 44))
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    img = Image.blend(img, glow, 0.55)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 96):                       # quadrillage tres discret
        d.line([(x, 0), (x, H)], fill=(20, 26, 42), width=1)
    for y in range(0, H, 96):
        d.line([(0, y), (W, y)], fill=(20, 26, 42), width=1)
    return img


def make_card(shot, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    kicker, big, sub = shot.get("kicker"), shot.get("card", ""), shot.get("sub")
    blocks = []
    if kicker:
        fk = font(FONT_BOLD, 44)
        blocks.append(("k", [kicker.upper()], fk, RED))
    fb = fit_font(d, big, FONT_ANTON, 230 if len(big) < 14 else 170, W - 320, max_lines=3, min_size=90)
    blocks.append(("b", wrap(d, big, fb, W - 320), fb, YELLOW if number_like(big) else WHITE))
    if sub:
        fs = fit_font(d, sub, FONT_SEMI, 58, W - 400, max_lines=2, min_size=40)
        blocks.append(("s", wrap(d, sub, fs, W - 400), fs, GREY))
    total = sum(len(l) * int(f.size * 1.08) for _, l, f, _ in blocks) + 40 * (len(blocks) - 1)
    y = (H - total) / 2 - 20
    for kind, lines, f, col in blocks:
        if kind == "k":
            w = text_size(d, lines[0], f)[0]
            d.rectangle((W / 2 - w / 2 - 24, y - 14, W / 2 + w / 2 + 24, y + f.size + 10), fill=RED)
            col = WHITE
        y = draw_lines(d, lines, f, W / 2, y, col) + 40
    return img


def make_cols(shot, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    cols = shot["cols"]
    if shot.get("title"):
        ft = font(FONT_BOLD, 54)
        draw_lines(d, [shot["title"].upper()], ft, W / 2, 140, GREY)
    cw = W / len(cols)
    for i, c in enumerate(cols):
        cx = cw * i + cw / 2
        fb = fit_font(d, c["big"], FONT_ANTON, 200, cw - 120, max_lines=1, min_size=80)
        col = RED if c.get("highlight") else (YELLOW if number_like(c["big"]) else WHITE)
        draw_lines(d, [c["big"]], fb, cx, 400, col)
        fs = font(FONT_SEMI, 50)
        draw_lines(d, wrap(d, c.get("sub", ""), fs, cw - 140), fs, cx, 400 + fb.size + 50, GREY)
        if i:
            d.line([(cw * i, 380), (cw * i, 760)], fill=(60, 70, 92), width=3)
    if shot.get("note"):
        fn = font(FONT_SEMI, 32)
        draw_lines(d, [shot["note"]], fn, W / 2, 235, (130, 140, 160))
    return img


def make_bars(shot, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    bars = shot["bars"]
    ft = font(FONT_BOLD, 58)
    draw_lines(d, [shot.get("title", "").upper()], ft, 0, 150, WHITE, anchor="left", x_left=160)
    fl, fv = font(FONT_SEMI, 50), font(FONT_ANTON, 92)
    max_v = max(b["value"] for b in bars)
    label_w = max(text_size(d, b["label"], fl)[0] for b in bars)
    value_w = max(text_size(d, b.get("text", str(b["value"])), fv)[0] for b in bars)
    left, right = max(420, 160 + label_w + 40), W - 160 - value_w - 40
    row_h = min(190, 620 / len(bars))
    y = 330 + (620 - row_h * len(bars)) / 2
    for i, b in enumerate(bars):
        lw = text_size(d, b["label"], fl)[0]
        d.text((left - 40 - lw, y + row_h * 0.28), b["label"], font=fl, fill=GREY)
        bw = max(14, (right - left) * b["value"] / max_v)
        col = RED if b.get("highlight") else (92, 104, 132)
        d.rounded_rectangle((left, y + 18, left + bw, y + row_h - 30), radius=10, fill=col)
        d.text((left + bw + 28, y + 6), b.get("text", str(b["value"])), font=fv,
               fill=YELLOW if b.get("highlight") else WHITE)
        y += row_h
    if shot.get("note"):
        fn = font(FONT_SEMI, 34)
        d.text((160, 235), shot["note"], font=fn, fill=(130, 140, 160))
    return img


def photo_overlay(shot):
    """Calque transparent : etiquette en haut a gauche et/ou grand texte au centre."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if shot.get("big"):
        big, sub = shot["big"], shot.get("sub")
        fb = fit_font(d, big, FONT_ANTON, 200, W - 360, max_lines=2, min_size=90)
        lines = wrap(d, big, fb, W - 360)
        fs = font(FONT_SEMI, 54)
        sub_lines = wrap(d, sub, fs, W - 500) if sub else []
        h = len(lines) * int(fb.size * 1.08) + (len(sub_lines) * int(fs.size * 1.1) + 30 if sub else 0)
        top = (H - h) / 2 - 40
        scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(scrim).rectangle((0, top - 70, W, top + h + 70), fill=(5, 8, 16, 170))
        ov = Image.alpha_composite(ov, scrim)
        d = ImageDraw.Draw(ov)
        y = draw_lines(d, lines, fb, W / 2, top, YELLOW if number_like(big) else WHITE)
        if sub_lines:
            draw_lines(d, sub_lines, fs, W / 2, y + 30, (225, 230, 240))
    if shot.get("label"):
        fl = font(FONT_BOLD, 40)
        label = shot["label"].upper()
        w, h, box = text_size(d, label, fl)
        d.rectangle((90, 90, 90 + w + 56, 90 + 76), fill=RED + (255,))
        d.text((90 + 28 - box[0], 90 + 38 - h / 2 - box[1]), label, font=fl, fill=WHITE)
    return ov


def placeholder(text, seed):
    img = background(seed)
    d = ImageDraw.Draw(img)
    f = font(FONT_SEMI, 48)
    draw_lines(d, wrap(d, "[image] " + text, f, W - 400), f, W / 2, H / 2 - 40, (90, 100, 125))
    return img


# ---------------------------------------------------------------- rendu des plans

MOVES = ["in", "out", "left", "right", "in", "up"]


def render_still(still: Image.Image, overlay, frames, out: Path, move: str, work: Path, tag: str):
    """Fait un plan video a partir d'une image fixe, avec un lent mouvement de camera."""
    big = work / f"{tag}_big.jpg"
    cover(still, BIG_W, BIG_H).save(big, quality=93)
    n = max(frames, 1)
    z0, z1 = {"in": (1.0, 1.10), "out": (1.10, 1.0)}.get(move, (1.10, 1.10))
    zexpr = f"{z0}+({z1}-{z0})*on/{n}"
    xexpr, yexpr = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if move == "left":
        xexpr = f"(iw-iw/zoom)*(1-on/{n})"
    elif move == "right":
        xexpr = f"(iw-iw/zoom)*on/{n}"
    elif move == "up":
        yexpr = f"(ih-ih/zoom)*(1-on/{n})"
    vf = (f"zoompan=z='{zexpr}':x='{xexpr}':y='{yexpr}':d={n}:s={W}x{H}:fps={FPS},"
          f"format=yuv420p")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(big)]
    if overlay is not None:
        ovp = work / f"{tag}_ov.png"
        overlay.save(ovp)
        cmd += ["-loop", "1", "-framerate", str(FPS), "-i", str(ovp)]
        filt = (f"[0:v]{vf.replace(',format=yuv420p', '')}[bg];"
                f"[1:v]format=rgba,fade=t=in:st=0.15:d=0.45:alpha=1[ov];"
                f"[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]")
        cmd += ["-filter_complex", filt, "-map", "[v]"]
    else:
        cmd += ["-vf", vf]
    cmd += ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "17", "-pix_fmt", "yuv420p", str(out)]
    run(cmd)
    big.unlink()


# ---------------------------------------------------------------- sous-titres

def ass_time(t):
    t = max(t, 0)
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_subtitles(words, out: Path):
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["w"] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["s"] - w["e"]) if nxt else 9
        end_sentence = w["w"].endswith((".", "?", "!", ":"))
        soft = w["w"].endswith((",", ";")) and len(text) >= 18
        if end_sentence or soft or gap > 0.35 or len(text) >= 34 or len(cur) >= 7 or not nxt:
            lines.append(cur)
            cur = []
    events = []
    for i, line in enumerate(lines):
        start = line[0]["s"]
        end = line[-1]["e"] + 0.12
        if i + 1 < len(lines):
            end = min(end, lines[i + 1][0]["s"] - 0.01)
        text = " ".join(x["w"] for x in line).replace("{", "(").replace("}", ")")
        events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Sub,,0,0,0,,{text}")
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3.5,1.5,2,160,160,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def bottom_shade(out: Path):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(H - 330, H):
        a = int(150 * ((y - (H - 330)) / 330) ** 1.6)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    ov.save(out)


# ---------------------------------------------------------------- miniature

def make_thumbnail(spec, finder, out: Path, seed=7, pic=None):
    tw, th = 1280, 720
    img = Image.new("RGB", (tw, th), NAVY)
    if pic is None and spec.get("img"):
        pic = finder.find(spec["img"], seed)
    if pic:
        p = cover(Image.open(pic["file"]).convert("RGB"), 760, th)
        p = Image.blend(p, Image.new("RGB", p.size, (0, 0, 0)), 0.25)
        img.paste(p, (0, 0))
        fade = Image.new("L", (760, th), 0)
        fd = ImageDraw.Draw(fade)
        for x in range(460, 760):
            fd.line([(x, 0), (x, th)], fill=int(255 * (x - 460) / 300))
        img.paste(Image.new("RGB", (760, th), NAVY), (0, 0), fade)
    d = ImageDraw.Draw(img)
    x0 = 600
    d.text((x0, 40), spec.get("top", ""), font=font(FONT_ANTON, 150), fill=RED)
    d.text((x0, 230), spec.get("line1", ""), font=font(FONT_ANTON, 160), fill=WHITE)
    w1 = d.textlength(spec.get("line1", ""), font=font(FONT_ANTON, 160))
    d.line([(x0, 330), (x0 + w1, 330)], fill=RED, width=16)
    d.text((x0, 430), spec.get("line2", ""), font=font(FONT_ANTON, 200), fill=YELLOW)
    img.save(out)
    return pic


# ---------------------------------------------------------------- programme principal

def main():
    name = sys.argv[1]
    offline = "--offline" in sys.argv
    vdir = ROOT / "videos" / name
    work = ROOT / "work" / name
    (work / "shots").mkdir(parents=True, exist_ok=True)
    scenes = json.loads((vdir / "scenes.json").read_text(encoding="utf-8"))
    timing = json.loads((ROOT / "audio" / f"{name}.json").read_text(encoding="utf-8"))
    paras = {p["index"]: p for p in timing["paragraphs"]}
    duration = timing["duration"]

    # 1. liste des plans avec leurs temps
    shots = []
    covered = set()
    for sc in scenes["scenes"]:
        ps = sc["p"] if isinstance(sc["p"], list) else [sc["p"]]
        start, end = paras[ps[0]]["start"], paras[ps[-1]]["end"]
        covered.update(ps)
        weights = [s.get("w", 1) for s in sc["shots"]]
        t = start
        for j, (s, wgt) in enumerate(zip(sc["shots"], weights)):
            d = (end - start) * wgt / sum(weights)
            shots.append({**s, "t0": t, "t1": t + d, "p": ps[0], "key": f"{ps[0]}.{j}"})
            t += d
    missing = sorted(set(paras) - covered)
    if missing:
        sys.exit(f"Paragraphes sans images dans scenes.json : {missing}")
    shots.sort(key=lambda s: s["t0"])
    shots[0]["t0"] = 0.0
    shots[-1]["t1"] = duration

    # 2. fabrication de chaque plan
    finder = ImageFinder(work / "cache", offline)
    cand_file = vdir / "candidates" / "candidates.json"
    candidates = json.loads(cand_file.read_text(encoding="utf-8")) if cand_file.exists() else {}
    def chosen(s):
        """Photo choisie : "pick": 3 (ce plan) ou "pick": "8.1:0" (photo proposee pour un autre plan)."""
        if "pick" not in s:
            return None
        key, idx = s["key"], s["pick"]
        if isinstance(idx, str) and ":" in idx:
            key, idx = idx.split(":")
        lst = candidates.get(key) or []
        return lst[int(idx)] if int(idx) < len(lst) else None

    for s in shots:  # les photos choisies a la main ne sont pas reprises ailleurs
        if chosen(s):
            finder.used.add(chosen(s)["id"])
    credits, report, files = [], [], []
    for i, s in enumerate(shots):
        f0, f1 = round(s["t0"] * FPS), round(s["t1"] * FPS)
        frames = max(f1 - f0, 1)
        out = work / "shots" / f"{i:04d}.mp4"
        tag = f"{i:04d}"
        kind = "card" if "card" in s else "cols" if "cols" in s else "bars" if "bars" in s else "img"
        print(f"plan {i + 1}/{len(shots)} ({kind}, {frames / FPS:.1f}s, paragraphe {s['p']})")
        info = {"shot": i, "key": s["key"], "paragraph": s["p"], "kind": kind,
                "seconds": round(frames / FPS, 2)}
        if kind == "card":
            render_still(make_card(s, i), None, frames, out, "in", work, tag)
        elif kind == "cols":
            render_still(make_cols(s, i), None, frames, out, "in", work, tag)
        elif kind == "bars":
            render_still(make_bars(s, i), None, frames, out, "in", work, tag)
        else:
            pic = None
            if chosen(s):
                pic = finder.fetch(chosen(s))
            if pic is None:
                pic = finder.find(s["img"], i)
            if pic:
                still = Image.open(pic["file"]).convert("RGB")
                credits.append(pic)
                info.update({k: pic[k] for k in ("query", "title", "license", "page")})
            else:
                q = s["img"] if isinstance(s["img"], str) else s["img"][0]
                print(f"    aucune image libre pour '{q}' : fond de remplacement")
                still = placeholder(q, i) if offline else background(i)
                info["missing"] = q
            ov = photo_overlay(s) if (s.get("big") or s.get("label")) else None
            render_still(still, ov, frames, out, s.get("move", MOVES[i % len(MOVES)]), work, tag)
        files.append(out)
        report.append(info)

    # 3. assemblage, sous-titres, voix
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    silent = work / "silent.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c", "copy", str(silent)])
    shade = work / "shade.png"
    bottom_shade(shade)
    final = work / f"{name}.mp4"
    audio = ROOT / "audio" / f"{name}.mp3"
    if scenes.get("subtitles", True):
        subs = work / "subs.ass"
        make_subtitles(timing["words"], subs)
        vf = (f"[0:v][1:v]overlay=0:0,subtitles='{subs}':fontsdir='{ROOT / 'fonts'}'[v]")
    else:
        vf = "[0:v]null[v]"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-loop", "1", "-i", str(shade),
         "-i", str(audio), "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
         "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf",
         str(scenes.get("crf", 23)), "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "192k", str(final)])

    # 4. miniature, credits, rapport
    if scenes.get("thumbnail"):
        spec = scenes["thumbnail"]
        tpic = finder.fetch(chosen({"key": "thumb", "pick": spec["pick"]})) if spec.get("pick") else None
        make_thumbnail(spec, finder, vdir / "thumbnail.png", pic=tpic)
    lines = ["# Credits images", "",
             "Toutes les images sont sous licence libre (domaine public, CC0 ou CC BY).", ""]
    for c in credits:
        lines.append(f"- \"{c['title']}\" by {c['author']} ({c['license']}), {c['source']}: {c['page']}")
    (vdir / "credits.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (vdir / "shots.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = [r for r in report if r.get("missing")]
    print(f"Video prete : {final} ({duration / 60:.1f} min, {len(shots)} plans, "
          f"{len(credits)} images, {len(missing)} sans image)")


if __name__ == "__main__":
    main()
