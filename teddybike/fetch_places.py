"""Cherche sur Wikimedia Commons des photos des VRAIS lieux de Samui (teddybike/places.json).

Les candidates vont dans candidates/<lieu>/ (branche teddybike-candidates) : Claude les regarde,
ne garde que celles qui montrent vraiment le lieu, et les copie dans assets/photos/samui/<lieu>.jpg
(credits dans photo_credits.json). Les semaines utilisent ensuite "site:samui/<lieu>".
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://commons.wikimedia.org/w/api.php?"
UA = {"User-Agent": "TeddyBikeSamuiBot/1.0 (https://teddybikesamui.com)"}
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "candidates")
ONLY = sys.argv[2:]


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def clean(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()[:200]


# "_hd" : retelecharge en grand (2400 px de haut au moins si possible) les photos deja choisies (photo_credits.json),
# pour des images bien nettes en plein ecran vertical.
if "_hd" in ONLY:
    cred = json.load(open(HERE / "photo_credits.json"))
    d = OUT / "_hd"; d.mkdir(parents=True, exist_ok=True); info = {}
    for key, c in cred.items():
        q = {"action": "query", "format": "json", "titles": c["title"], "prop": "imageinfo", "iiprop": "url|size|mime"}
        try:
            pg = next(iter(json.loads(get(API + urllib.parse.urlencode(q)))["query"]["pages"].values()))
            ii = pg["imageinfo"][0]; w, h = ii["width"], ii["height"]
            tw = min(w, max(2400, int(2600 * w / h)))  # assez grand pour 1920 px de haut
            q["iiurlwidth"] = tw
            ii = next(iter(json.loads(get(API + urllib.parse.urlencode(q)))["query"]["pages"].values()))["imageinfo"][0]
            url = ii.get("thumburl") if tw < w else ii["url"]
            (d / f"{key}.jpg").write_bytes(get(url)); info[key] = {"orig": [w, h], "url": url}
            print("hd", key, w, h, "->", tw)
        except Exception as err:
            print("hd rate", key, err)
        time.sleep(2)
    json.dump(info, open(d / "info.json", "w"), indent=1)
    ONLY = [x for x in ONLY if x != "_hd"]
    if not ONLY:
        sys.exit(0)

places = json.load(open(HERE / "places.json"))
for slug, p in places.items():
    if ONLY and slug not in ONLY:
        continue
    seen, picks = set(), []
    for term in p["search"]:
        q = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
             "gsrsearch": f"{term} filetype:bitmap", "gsrlimit": 30, "prop": "imageinfo",
             "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 2400}
        pages = {}
        for essai in range(4):  # Commons limite parfois la recherche : on reessaie
            try:
                r = json.loads(get(API + urllib.parse.urlencode(q)))
            except Exception as err:
                print("erreur", slug, term, err); r = {}
            pages = r.get("query", {}).get("pages", {})
            if pages or not (r.get("error") or r.get("warnings")):
                break
            print("reessai", slug, term, str(r.get("error") or r.get("warnings"))[:200]); time.sleep(10 * (essai + 1))
        print(" ", term, "->", len(pages)); time.sleep(2)
        for pg in sorted(pages.values(), key=lambda x: x.get("index", 99)):
            ii = (pg.get("imageinfo") or [{}])[0]
            if pg["title"] in seen or ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 2400:  # assez grand pour etre net en plein ecran
                continue
            seen.add(pg["title"])
            m = ii.get("extmetadata", {})
            picks.append({"title": pg["title"], "thumb": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl"),
                          "author": clean(m.get("Artist", {}).get("value")), "license": clean(m.get("LicenseShortName", {}).get("value")),
                          "description": clean(m.get("ImageDescription", {}).get("value")), "date": clean(m.get("DateTimeOriginal", {}).get("value"))})
    d = OUT / slug
    d.mkdir(parents=True, exist_ok=True)
    for k, c in enumerate(picks[:8], 1):
        try:
            (d / f"{k}.jpg").write_bytes(get(c["thumb"]))
            c["file"] = f"{k}.jpg"
        except Exception as err:
            print("telechargement rate", c["title"], err)
    json.dump(picks[:8], open(d / "info.json", "w"), indent=1, ensure_ascii=False)
    print(slug, len(picks), "trouvees,", len(picks[:8]), "gardees")
