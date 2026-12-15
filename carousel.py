"""Carrousels Instagram (1080x1350) a partir de videos/<nom>/carousels.json.

python carousel.py <nom>            -> videos/<nom>/carousels/<cle>/01.jpg, 02.jpg...

Chaque diapo : {"kind": "cover"|"fact"|"end", "photo": "real:cle:index" ou URL, "kicker", "title", "body", "n", "size", "pos"}
Dans title/body : *mots* en jaune, _mots_ dans la couleur de la marque.
"""
import json
import sys
import urllib.parse
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
UA = {"User-Agent": "youtube-voix-bot/1.0 (https://github.com/SWAPUSM/youtube-voix)"}   # meme UA que render.py


def resolve_photo(ref, real, work):
    """Renvoie (chemin local, credit) pour une photo."""
    if not ref:
        return None, ""
    credit = ""
    if ref.startswith("real:"):
        _, key, idx = ref.split(":")
        item = real[key][int(idx)]
        url = item["url"]
        author = (item.get("author") or "").strip()
        h = len(author) // 2
        if author and len(author) % 2 == 0 and author[:h] == author[h:]:
            author = author[:h]
        lic = (item.get("license") or "").strip()
        credit = " · ".join(x for x in [author[:40], lic] if x)
    else:
        url = None
    if url is None and Path(ref).exists():
        return Path(ref).resolve(), ""
    if url is None:
        url = ref
    got = fetch(url, work)
    return (got, credit) if got else (None, "")


def fetch(url, work):
    import re
    import time
    import hashlib
    name = work / (hashlib.md5(url.encode()).hexdigest()[:16] + ".jpg")
    if name.exists():
        return name
    tries = [url] + ([url.split("?")[0]] if "?" in url else [])
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons/)([0-9a-f]/[0-9a-f]{2})/([^/]+)$", url.split("?")[0])
    if m:   # vignette 1280 px d'abord : plus legere, moins de refus (429)
        f = m.group(3)
        tries.insert(0, f"{m.group(1)}thumb/{m.group(2)}/{f}/1280px-{f}")
    for u in tries:
        for attempt in range(6):
            r = requests.get(u, headers=UA, timeout=60)
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            break
        if r.ok:
            name.write_bytes(r.content)
            time.sleep(1.5)
            return name
    print("ATTENTION photo impossible :", url, r.status_code)
    return None


def main(video):
    vdir = ROOT / "videos" / video
    cfg = json.loads((vdir / "carousels.json").read_text(encoding="utf-8"))
    realf = vdir / "candidates" / "real.json"
    real = json.loads(realf.read_text()) if realf.exists() else {}
    work = vdir / "carousels" / "_photos"   # garde les photos dans le depot : pas de nouveau telechargement
    work.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        for car in cfg["carousels"]:
            out = vdir / "carousels" / car["key"]
            out.mkdir(parents=True, exist_ok=True)
            for f in out.glob("*.jpg"):
                f.unlink()
            for i, s in enumerate(car["slides"], 1):
                s = dict(s)
                path, credit = resolve_photo(s.get("photo"), real, work)
                s["photo"] = path.as_uri() if path else ""
                s.setdefault("credit", credit)
                data = {"slide": s, "accent": cfg.get("accent", [232, 36, 66]), "gold": cfg.get("gold", [255, 200, 60]),
                        "handle": cfg.get("handle", "@thehiddenempirestv"),
                        "logo": (ROOT / "assets" / "logo.png").as_uri()}
                url = (ROOT / "hf" / "carousel.html").as_uri() + f"?s={car['key']}{i}#" + urllib.parse.quote(json.dumps(data))
                page.goto(url)
                page.wait_for_load_state("networkidle")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(300)
                page.screenshot(path=str(out / f"{i:02d}.jpg"), type="jpeg", quality=90)
                print(car["key"], i, "ok")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])
