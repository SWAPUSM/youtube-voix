"""Miniature YouTube (1280x720) avec une vraie photo : videos/<nom>/thumb.json -> videos/<nom>/thumb_auto.png

thumb.json : {"photo": "real:cle:index", "pos": "center 25%", "lines": [["TEXTE", "#fff", 120], ...],
              "brand": {"text": "ZARA", "font": "serif", "size": 70, "x": 820, "y": 560}, "glow": "rgba(...)"}
"""
import json
import sys
import urllib.parse
from pathlib import Path

from carousel import resolve_photo

ROOT = Path(__file__).resolve().parent


def main(video):
    vdir = ROOT / "videos" / video
    cfg = json.loads((vdir / "thumb.json").read_text(encoding="utf-8"))
    realf = vdir / "candidates" / "real.json"
    real = json.loads(realf.read_text()) if realf.exists() else {}
    work = vdir / "thumb_photos"
    work.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    variants = cfg if isinstance(cfg, list) else [cfg]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        for k, v in enumerate(variants, 1):
            v = dict(v)
            path, credit = resolve_photo(v.get("photo"), real, work)
            v["photo"] = path.as_uri() if path else ""
            v["logo"] = (ROOT / "assets" / "logo.png").as_uri()
            url = (ROOT / "hf" / "thumb.html").as_uri() + f"?v={k}#" + urllib.parse.quote(json.dumps(v))
            page.goto(url)
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(300)
            out = vdir / f"thumb_auto_{k}.png"
            page.screenshot(path=str(out))
            print(out.name, "ok", credit)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])
