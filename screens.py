"""Captures de vraies pages (articles, sites officiels) pour les videos.

Usage : python screens.py shein
Lit videos/<nom>/screens.json : [{"key", "url", "mark": "phrase a surligner", "domain": "affiche"}]
Ecrit videos/<nom>/screens/<key>.png + screens/index.json (positions du titre et de la phrase).
Les photos des articles sont masquees : on ne garde que le texte (titre, source, date).
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ACCEPT = ["Accept all", "Accept All", "Accept", "I Accept", "I agree", "Agree", "AGREE", "Allow all",
          "Tout accepter", "J'accepte", "OK", "Got it", "Continue"]

CLEAN_CSS = """
img, picture, video, figure, iframe, svg image, [class*="ad-"], [id*="ad-"], [class*="Ad "],
[class*="advert"], [class*="newsletter"], [class*="related"], aside { visibility: hidden !important; }
figure, picture, video, iframe { display: none !important; }
"""

FIND_JS = """
([mark]) => {
  const out = {h1: null, mark: []};
  const h1 = document.querySelector('h1');
  if (h1) { const r = h1.getBoundingClientRect(); out.h1 = [r.left, r.top + scrollY, r.right, r.bottom + scrollY]; }
  if (!mark) return out;
  const low = mark.toLowerCase();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.textContent.toLowerCase();
    const i = t.indexOf(low);
    if (i >= 0) {
      const range = document.createRange();
      range.setStart(n, i); range.setEnd(n, i + mark.length);
      for (const r of range.getClientRects()) out.mark.push([r.left, r.top + scrollY, r.right, r.bottom + scrollY]);
      if (out.mark.length) break;
    }
  }
  return out;
}
"""

KILL_OVERLAYS_JS = """
() => {
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    if ((s.position === 'fixed' || s.position === 'sticky') && el.tagName !== 'HTML') el.remove();
  }
  document.documentElement.style.overflow = 'auto';
  document.body.style.overflow = 'auto';
}
"""


def capture(page, item, out_dir):
    page.goto(item["url"], wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3500)
    for label in ACCEPT:
        try:
            btn = page.get_by_role("button", name=label, exact=True)
            if btn.count():
                btn.first.click(timeout=1500)
                page.wait_for_timeout(800)
                break
        except Exception:
            pass
    page.evaluate(KILL_OVERLAYS_JS)
    if not item.get("keep_images"):
        page.add_style_tag(content=CLEAN_CSS)
    page.wait_for_timeout(800)
    info = page.evaluate(FIND_JS, [item.get("mark", "")])
    top = 0
    if info.get("h1"):
        top = max(0, int(info["h1"][1]) - 260)
    height = 1600
    path = out_dir / f"{item['key']}.png"
    page.screenshot(path=str(path), clip={"x": 0, "y": top, "width": 1440, "height": height}, full_page=True)
    shift = lambda r: [r[0], r[1] - top, r[2], r[3] - top]
    return {
        "file": path.name,
        "url": item["url"],
        "domain": item.get("domain") or item["url"].split("/")[2].replace("www.", ""),
        "h1": shift(info["h1"]) if info.get("h1") else None,
        "mark": [shift(r) for r in info.get("mark", [])],
        "size": [1440, height],
    }


def main(name):
    vdir = Path("videos") / name
    items = json.loads((vdir / "screens.json").read_text())
    out_dir = vdir / "screens"
    out_dir.mkdir(exist_ok=True)
    index_path = out_dir / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1.5,
                                  locale="en-US",
                                  user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                             "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
        for item in items:
            page = ctx.new_page()
            try:
                index[item["key"]] = capture(page, item, out_dir)
                m = index[item["key"]]
                print(f"OK  {item['key']}: titre={'oui' if m['h1'] else 'non'} phrase={len(m['mark'])}")
            except Exception as err:
                print(f"RATE {item['key']}: {type(err).__name__} {str(err)[:120]}")
            finally:
                page.close()
        browser.close()
    index_path.write_text(json.dumps(index, indent=1))


def real_photos(name):
    """Vraies photos libres (Commons, Openverse) des lieux et evenements reels -> candidates/real.json + planches."""
    import time
    import urllib.request
    from PIL import Image, ImageDraw
    import render
    vdir = Path("videos") / name
    qfile = vdir / "real_queries.json"
    if not qfile.exists():
        return
    queries = json.loads(qfile.read_text())
    cdir0 = vdir / "candidates" / "real.json"
    old = json.loads(cdir0.read_text()) if cdir0.exists() else {}
    table = {}
    fresh = []
    for key, qs in queries.items():
        # on garde les resultats deja trouves (les numeros choisis ne bougent pas) ; on ne cherche que le nouveau
        if old.get(key):
            table[key] = old[key]
            continue
        fresh.append(key)
        seen, res = set(), []
        for q in qs:
            for engine in (render.search_commons, render.search_openverse):
                try:
                    for r in engine(q, relaxed=key.endswith("_pt")):
                        if r["id"] not in seen and render.license_ok(r.get("license", "")):
                            seen.add(r["id"])
                            res.append(r)
                except Exception as err:
                    print(f"  recherche '{q}' impossible : {type(err).__name__}")
                time.sleep(0.3)
        table[key] = res[:8]
        print(f"{key}: {len(table[key])} photos")
    cdir = vdir / "candidates"
    cdir.mkdir(parents=True, exist_ok=True)
    (cdir / "real.json").write_text(json.dumps(table, ensure_ascii=False, indent=1))
    TW, TH = 300, 169
    keys = fresh if old else list(table)
    prefix = "real_n" if old else "real_"
    for s0 in range(0, len(keys), 4):
        sheet = Image.new("RGB", (8 * (TW + 6) + 6, 4 * (TH + 30) + 6), (20, 20, 24))
        d = ImageDraw.Draw(sheet)
        for row, key in enumerate(keys[s0:s0 + 4]):
            for col, c in enumerate(table[key]):
                x, y = 6 + col * (TW + 6), 6 + row * (TH + 30)
                # meme image que celle du rendu final (pleine taille, meme User-Agent) : si l'apercu marche,
                # la photo marchera aussi dans la video
                im = None
                for u in (c["url"], c.get("thumb")):
                    if not u:
                        continue
                    f = Path("work") / name / "thumbs" / (str(abs(hash(u))) + ".src")
                    f.parent.mkdir(parents=True, exist_ok=True)
                    if f.exists() or render.download(u, f, tries=2):
                        try:
                            im = Image.open(f).convert("RGB")
                            break
                        except Exception:
                            pass
                time.sleep(0.4)
                if im is not None:
                    im.thumbnail((TW, TH))
                    sheet.paste(im, (x, y))
                else:
                    d.rectangle((x, y, x + TW, y + TH), outline=(90, 90, 90))
                    d.text((x + 8, y + 70), c.get("title", "")[:40], fill=(160, 160, 170))
                d.text((x + 2, y + TH + 2), f"{key}:{col}  {c.get('title', '')[:30]}", fill=(255, 220, 80))
        sheet.save(cdir / f"{prefix}{s0 // 4:02d}.jpg", quality=85)


if __name__ == "__main__":
    if (Path("videos") / sys.argv[1] / "screens.json").exists():
        main(sys.argv[1])
    real_photos(sys.argv[1])
