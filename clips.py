"""
Cherche de vraies videos libres de droits (Wikimedia Commons : domaine public, CC0, CC BY)
pour chaque recherche de videos/<nom>/clip_queries.json, les telecharge en 720p,
et fabrique des planches d'apercu (3 images par video) pour choisir les meilleures.

Resultat : videos/<nom>/candidates/clips.json et videos/<nom>/candidates/clips_XX.jpg
Usage : python clips.py <nom>
"""

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw

import render as R

ROOT = Path(__file__).parent
PER_QUERY = 6
TW, TH = 200, 112


def search_videos(query):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:video", "gsrnamespace": "6", "gsrlimit": "25",
        "prop": "videoinfo", "viprop": "url|size|mime|extmetadata|derivatives",
    }
    data = R.get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        info = (p.get("videoinfo") or [{}])[0]
        meta = info.get("extmetadata", {}) or {}
        lic = meta.get("LicenseShortName", {}).get("value", "")
        w, h = info.get("width", 0), info.get("height", 0)
        dur = float(info.get("duration") or 0)
        title = p.get("title", "")
        if not R.license_ok(lic) or w < 640 or h == 0 or w / h < 1.3 or dur < 4:
            continue
        if any(b in title.lower() for b in R.BAD_WORDS):
            continue
        # version la plus proche de 720p
        best, best_score = None, 1e9
        for d in info.get("derivatives", []) or []:
            dh = d.get("height") or 0
            if not dh or "audio" in (d.get("type") or ""):
                continue
            score = abs(dh - 720) + (0 if "webm" in (d.get("type") or "") or "mp4" in (d.get("type") or "") else 500)
            if score < best_score:
                best, best_score = d, score
        url = (best or {}).get("src") or info.get("url")
        out.append({
            "id": "commons:" + title,
            "url": url,
            "title": title.replace("File:", ""),
            "author": R.strip_html(meta.get("Artist", {}).get("value", "")) or "Unknown",
            "license": lic,
            "page": info.get("descriptionurl", ""),
            "source": "Wikimedia Commons",
            "duration": round(dur, 1),
            "size": [w, h],
        })
    return out


def search_pixabay(query):
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return []
    params = {"key": key, "q": query, "per_page": "20", "safesearch": "true", "video_type": "film"}
    data = R.get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(params))
    out = []
    for h in data.get("hits", []) or []:
        vids = h.get("videos") or {}
        best, best_score = None, 1e9
        for size in ("large", "medium", "small", "tiny"):
            v = vids.get(size) or {}
            if not v.get("url") or not v.get("width"):
                continue
            score = abs(v["width"] - 1280)
            if score < best_score:
                best, best_score = v, score
        if not best or best["width"] < 960 or best["width"] / max(1, best["height"]) < 1.3:
            continue
        dur = float(h.get("duration") or 0)
        if dur < 4:
            continue
        out.append({
            "id": f"pixabay:{h.get('id')}",
            "url": best["url"],
            "title": (h.get("tags") or "pixabay video")[:80],
            "author": h.get("user") or "Pixabay",
            "license": "Pixabay License",
            "page": h.get("pageURL", ""),
            "source": "Pixabay",
            "duration": round(dur, 1),
            "size": [best["width"], best["height"]],
        })
    return out


def frame_at(path, t, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                    "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=increase,crop={TW}:{TH}", str(out)],
                   check=False)
    return out.exists()


def main():
    name = sys.argv[1]
    vdir = ROOT / "videos" / name
    cdir = vdir / "candidates"
    cdir.mkdir(parents=True, exist_ok=True)
    cache = ROOT / "work" / name / "clips"
    cache.mkdir(parents=True, exist_ok=True)
    queries = json.loads((vdir / "clip_queries.json").read_text(encoding="utf-8"))
    table, rows = {}, []
    for key, qs in queries.items():
        qs = [qs] if isinstance(qs, str) else qs
        found, seen = [], set()
        for q in qs:
            res = []
            for fn in (search_pixabay, search_videos):
                try:
                    res += fn(q)
                except Exception as err:
                    print(f"  recherche {fn.__name__} '{q}' impossible : {type(err).__name__}")
            time.sleep(0.5)
            for c in res:
                if c["id"] in seen:
                    continue
                seen.add(c["id"])
                f = cache / (hashlib.md5(c["url"].encode()).hexdigest() + Path(urllib.parse.urlparse(c["url"]).path).suffix)
                if not f.exists() and not R.download(c["url"], f, tries=2):
                    continue
                d = c["duration"]
                thumbs = []
                for k, frac in enumerate((0.2, 0.5, 0.8)):
                    tf = cache / f"{f.stem}_{k}.jpg"
                    if tf.exists() or frame_at(f, d * frac, tf):
                        thumbs.append(str(tf))
                if len(thumbs) < 3:
                    continue
                c["thumbs"] = thumbs
                found.append(c)
                if len(found) >= PER_QUERY:
                    break
            if len(found) >= PER_QUERY:
                break
        print(f"{key}: {len(found)} videos")
        table[key] = [{k: v for k, v in c.items() if k != "thumbs"} for c in found]
        rows.append((key, qs, found))
    (cdir / "clips.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")

    # planches : 3 recherches par image, 6 videos par recherche (3 images chacune)
    font = R.font(R.FONT_BOLD, 20)
    num = R.font(R.FONT_ANTON, 26)
    cell_w = TW * 3 + 8
    row_h = 34 + (TH + 22) * 2
    for s in range(0, len(rows), 3):
        chunk = rows[s:s + 3]
        sheet = Image.new("RGB", (cell_w * 3 + 8, row_h * len(chunk)), (20, 20, 28))
        d = ImageDraw.Draw(sheet)
        for r, (key, qs, found) in enumerate(chunk):
            y0 = r * row_h
            d.text((6, y0 + 6), f"{key}  —  {' / '.join(qs)}", font=font, fill=(255, 205, 40))
            for i, c in enumerate(found):
                x, y = 4 + (i % 3) * cell_w, y0 + 34 + (i // 3) * (TH + 22)
                for k, tf in enumerate(c["thumbs"]):
                    sheet.paste(Image.open(tf).convert("RGB"), (x + k * TW, y))
                d.rectangle((x, y, x + 30, y + 32), fill=(232, 36, 66))
                d.text((x + 7, y), str(i), font=num, fill=(255, 255, 255))
                d.text((x + 2, y + TH + 2), f"{c['duration']:.0f}s {c['size'][0]}x{c['size'][1]} {c['license']}",
                       font=R.font(R.FONT_SEMI, 15), fill=(190, 190, 200))
        sheet.save(cdir / f"clips_{s // 3:02d}.jpg", quality=80)
    print(f"{len(rows)} recherches, {sum(len(f) for _, _, f in rows)} videos")


if __name__ == "__main__":
    main()
