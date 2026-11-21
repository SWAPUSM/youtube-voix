"""
Cherche plusieurs photos libres pour chaque plan d'une video, puis fabrique des
planches d'apercu (videos/<nom>/candidates/sheet_XX.jpg) pour choisir les meilleures.

Le choix se note ensuite dans scenes.json avec "pick": <numero> sur le plan.

Usage : python candidates.py <nom>
"""

import hashlib
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

import render

ROOT = Path(__file__).parent
PER_SHOT = 8
TW, TH = 300, 169


def small_urls(c):
    """Adresses a essayer pour l'apercu, de la plus legere a la plus lourde."""
    url = c["url"]
    out = []
    if "/thumb/" in url and "/2560px-" in url:
        out += [url.replace("/2560px-", "/500px-"), url.replace("/2560px-", "/960px-")]
    out.append(url)
    return out


def gather(queries):
    if isinstance(queries, str):
        queries = [queries]
    seen, out = set(), []
    for q in queries:
        for engine, limit in ((render.search_commons, 6), (render.search_openverse, 4)):
            try:
                res = engine(q)
            except Exception as err:
                print(f"   recherche '{q}' impossible : {err}")
                res = []
            time.sleep(0.3)
            for r in res[:limit]:
                if r["id"] in seen:
                    continue
                seen.add(r["id"])
                r["query"] = q
                out.append(r)
        if len(out) >= PER_SHOT * 2:
            break
    return out


def main():
    name = sys.argv[1]
    vdir = ROOT / "videos" / name
    cdir = vdir / "candidates"
    cdir.mkdir(parents=True, exist_ok=True)
    cache = ROOT / "work" / name / "thumbs"
    cache.mkdir(parents=True, exist_ok=True)
    scenes = json.loads((vdir / "scenes.json").read_text(encoding="utf-8"))

    table, rows = {}, []
    for sc in scenes["scenes"]:
        p = sc["p"][0] if isinstance(sc["p"], list) else sc["p"]
        for j, shot in enumerate(sc["shots"]):
            if "img" not in shot:
                continue
            key = f"{p}.{j}"
            print(f"plan {key} : {shot['img']}")
            found = []
            for c in gather(shot["img"]):
                thumb = cache / (hashlib.md5(c["url"].encode()).hexdigest() + ".jpg")
                if not thumb.exists():
                    for u in small_urls(c):
                        if render.download(u, thumb, tries=1):
                            break
                    else:
                        continue
                try:
                    im = Image.open(thumb).convert("RGB")
                except Exception:
                    continue
                c["thumb_file"] = str(thumb)
                found.append(c)
                if len(found) >= PER_SHOT:
                    break
            table[key] = [{k: v for k, v in c.items() if k != "thumb_file"} for c in found]
            rows.append((key, shot, found))

    (cdir / "candidates.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")

    # planches : 4 plans par image, 8 photos par plan
    label_font = render.font(render.FONT_BOLD, 22)
    num_font = render.font(render.FONT_ANTON, 30)
    per_sheet = 4
    row_h = 40 + TH * 2 + 8
    for s in range(0, len(rows), per_sheet):
        chunk = rows[s:s + per_sheet]
        sheet = Image.new("RGB", (TW * 4 + 5 * 6, row_h * len(chunk)), (20, 20, 28))
        d = ImageDraw.Draw(sheet)
        for r, (key, shot, found) in enumerate(chunk):
            y0 = r * row_h
            q = shot["img"] if isinstance(shot["img"], str) else " / ".join(shot["img"])
            d.text((8, y0 + 8), f"PLAN {key}  —  {q}", font=label_font, fill=(255, 205, 40))
            for i, c in enumerate(found):
                im = render.cover(Image.open(c["thumb_file"]).convert("RGB"), TW, TH)
                x, y = 6 + (i % 4) * (TW + 6), y0 + 40 + (i // 4) * (TH + 4)
                sheet.paste(im, (x, y))
                d.rectangle((x, y, x + 34, y + 38), fill=(232, 36, 66))
                d.text((x + 8, y), str(i), font=num_font, fill=(255, 255, 255))
        sheet.save(cdir / f"sheet_{s // per_sheet:02d}.jpg", quality=80)
    print(f"{len(rows)} plans, {sum(len(f) for _, _, f in rows)} photos proposees")


if __name__ == "__main__":
    main()
