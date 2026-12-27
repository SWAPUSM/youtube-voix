"""HTML of the still posts (carousel slides and the Friday post), 1080x1350."""
import html as H

WA = '<svg width="34" height="34" viewBox="0 0 24 24" fill="#25D366"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.6 11.6 0 0 0 4.5 3.9c1.7.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .2-1.2c-.1-.1-.3-.2-.5-.3z"/></svg>'
ARROW = '<svg width="34" height="20" viewBox="0 0 34 20" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 10h28M22 2l8 8-8 8"/></svg>'
FOOT = f'<div class="foot2"><span class="wa">{WA}+66 62 418 3134</span><span class="sep"></span><span>teddybikesamui.com</span></div>'

CSS = '''
body{width:1080px;height:1350px}
.s{width:1080px;height:1350px;position:relative;overflow:hidden}
.top{position:absolute;left:70px;right:70px;top:64px;display:flex;justify-content:space-between;align-items:center}
.top img{width:96px}
.idx{font-size:24px;font-weight:600;letter-spacing:.3em;color:#5E7A96}
.name{position:absolute;left:70px;top:200px;font-family:'Playfair Display',serif;font-weight:800;line-height:1}
.name small{display:block;font-family:Outfit;font-size:30px;font-weight:600;letter-spacing:.32em;color:#A9802F;margin-bottom:18px}
.price{position:absolute;right:70px;top:208px;text-align:right}
.price b{display:block;font-family:'Playfair Display',serif;font-size:96px;line-height:1;color:#1C3350}
.price span{font-size:26px;color:#5E7A96}
.veh{position:absolute;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 46px 40px rgba(20,38,57,.30))}
.floor{position:absolute;height:50px;border-radius:50%;background:radial-gradient(closest-side,rgba(20,38,57,.30),rgba(20,38,57,0))}
.best{position:absolute;left:70px;right:70px;bottom:120px;background:#1C3350;border-radius:30px;padding:32px 40px;color:#fff;display:grid;grid-template-columns:1.25fr 1fr;gap:30px}
.bl{display:flex;flex-direction:column;gap:18px}.bl h3{font-size:24px;letter-spacing:.3em;color:#E8CF92;font-weight:600}
.bl div{display:flex;align-items:center;gap:18px;font-size:32px;line-height:1.2}
.bl div::before{content:"";width:14px;height:14px;border-radius:50%;background:#C9A24D;flex:none}
.rt{display:flex;flex-direction:column;justify-content:center;gap:18px;border-left:1.5px solid rgba(255,255,255,.15);padding-left:30px}
.rt p{display:flex;justify-content:space-between;align-items:center;font-size:26px;color:rgba(255,255,255,.85)}
.rt em{display:flex;gap:6px}.rt u{width:26px;height:10px;border-radius:5px;background:rgba(255,255,255,.18)}.rt u.on{background:#C9A24D}
.foot{position:absolute;left:70px;right:70px;bottom:56px;display:flex;justify-content:space-between;align-items:center;font-size:26px;color:#5E7A96}
.dots{display:flex;gap:10px}.dots i{width:12px;height:12px;border-radius:6px;background:rgba(28,51,80,.2)}.dots i.on{width:40px;background:#1C3350}
.line{position:absolute;height:3px;background:linear-gradient(90deg,#C9A24D,rgba(201,162,77,0))}
.foot2{display:flex;align-items:center;justify-content:center;gap:28px;font-size:30px;font-weight:500;color:#fff}
.foot2 .sep{width:2px;height:30px;background:rgba(201,162,77,.8)}.wa{display:flex;align-items:center;gap:12px}
.fbar{position:absolute;left:0;right:0;bottom:0;height:96px;background:#1C3350;display:flex;align-items:center;justify-content:center;border-top:3px solid #C9A24D}
.trust{display:flex;justify-content:space-between}
.trust div{flex:1;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;font-size:21px;line-height:1.2;color:#1C3350}
.trust div+div{border-left:1.5px solid rgba(28,51,80,.14)}.trust b{font-weight:600;font-size:23px}
.grade{filter:saturate(1.32) contrast(1.09) brightness(1.05)}
.warm{pointer-events:none;mix-blend-mode:soft-light;background:linear-gradient(160deg,rgba(255,170,80,.75) 0%,rgba(255,150,80,.18) 42%,rgba(10,110,150,.45) 100%)!important;filter:none!important}
.sun{position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;background:radial-gradient(760px 560px at 88% 4%,rgba(255,200,120,.38),transparent 70%),radial-gradient(600px 500px at 0% 100%,rgba(255,130,70,.14),transparent 70%)}
.grain{position:absolute;inset:0;pointer-events:none;z-index:99;opacity:.10;mix-blend-mode:overlay;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 1.6 -.3'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")}
'''
import re as _re
_IMG = _re.compile(r'<img class="abs" src="([^"]+)" style="([^"]*object-fit:cover[^"]*)">')


def _grade(body):
    """Etalonnage chaud de toutes les photos (plus de couleur et de lumiere) + reflet de soleil + grain."""
    body = _IMG.sub(lambda m: f'<img class="abs grade" src="{m.group(1)}" style="{m.group(2)}"><div class="abs warm" style="{m.group(2)}"></div>', body)
    i = body.rfind('</div>')
    return body[:i] + '<div class="sun"></div><div class="grain"></div>' + body[i:]


def e(s):
    return H.escape(str(s or ''))


def fit(s, base, maxlen):
    return min(base, int(base * maxlen / max(1, len(str(s or '')))))


def page(body, assets):
    return ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">'
            '<script src="icons.js"></script><style>' + CSS + '</style></head><body>' + _grade(body) +
            '<script>document.querySelectorAll("[data-icon]").forEach(el=>el.innerHTML=iconSVG(el.dataset.icon,+el.dataset.size,el.dataset.color,+(el.dataset.sw||2)))</script></body></html>')


def icon(name, size, color, sw=2):
    return f'<span data-icon="{e(name)}" data-size="{size}" data-color="{color}" data-sw="{sw}"></span>'


def dots(k, n):
    return '<div class="dots">' + ''.join(f'<i class="{"on" if i == k else ""}"></i>' for i in range(n)) + '</div>'


def veh_box(v, area_top=380, area_bottom=920, max_w=820):
    """Place a vehicle image (w,h) centred in the area, keeping its ratio."""
    w, h = v['size']
    H_ = area_bottom - area_top
    s = min(max_w / w, H_ / h)
    W, HH = int(w * s), int(h * s)
    left = (1080 - W) // 2
    top = area_bottom - HH
    return left, top, W, HH


import json as _json
from pathlib import Path as _P
_HERE = _P(__file__).resolve().parent
_CRED = _json.load(open(_HERE / "photo_credits.json")) if (_HERE / "photo_credits.json").exists() else {}
SCENES = ["lamai-beach", "silver-beach-view", "bophut-boats", "big-buddha-sea", "hin-ta-hin-yai"]
PLACE = {"lamai-beach": "Lamai Beach", "silver-beach-view": "Silver Beach", "silver-beach": "Silver Beach", "bophut-boats": "Bophut",
         "big-buddha-sea": "Big Buddha", "big-buddha": "Big Buddha", "hin-ta-hin-yai": "Hin Ta Hin Yai", "na-muang-waterfall": "Na Muang Waterfall",
         "chaweng-beach": "Chaweng Beach", "maenam-beach": "Mae Nam Beach"}
SEED = [0]  # change chaque semaine (build) pour varier les photos


def scene(k):
    """Photo vérifiée de Samui n° k (tourne chaque semaine) -> (uri, lieu, crédit)."""
    return scene_named(SCENES[(k + SEED[0]) % len(SCENES)])


def scene_named(name, folder="samui"):
    c = _CRED.get(name, {})
    cred = f"Photo: {c.get('author', '').split(' from ')[0]}, {c.get('license', '')}" if c else ""
    place = PLACE.get(name, "Koh Samui") if folder == "samui" else ""  # hors Samui : pas d'etiquette de lieu
    return (_HERE / "assets" / "photos" / folder / f"{name}.jpg").as_uri(), place, cred


def photo_of(key, photos):
    """Clé "site:samui/x" -> (uri, lieu, crédit) ; autre clé -> (uri, '', '')."""
    if key and key.startswith("site:") and "/" in key:
        folder, name = key[5:].rsplit("/", 1)
        return scene_named(name, folder)
    return (photos.get(key), "", "") if key else (None, "", "")


def credit(c, pos="right:26px;bottom:18px"):
    if not c:
        return ''
    return f'<div class="abs" style="font-size:17px;color:rgba(255,255,255,.85);text-shadow:0 1px 4px rgba(0,0,0,.5);{pos}">{e(c)}</div>'


def pin(place, x, y):
    if not place:
        return ''
    return (f'<div class="abs" style="left:{x}px;top:{y}px;display:flex;align-items:center;gap:10px;padding:12px 22px;border-radius:999px;'
            f'background:rgba(14,27,42,.66);border:1.5px solid rgba(232,207,146,.7);color:#fff;font-size:26px;font-weight:600">{icon("pin", 30, "#E8CF92", 2.4)}{e(place)}</div>')


def idx(k, n):
    return f'<span class="idx" style="color:#fff;padding:10px 20px;border-radius:999px;background:rgba(14,27,42,.55)">{k:02d} / {n:02d}</span>'


def cover(c, A, V, photos):
    vs = c.get('vehicles') or []
    uri, place, cred = photo_of(c['photo'], photos) if c.get('photo') else scene(0)
    imgs = ''
    # un seul vehicule sur la couverture (plusieurs scooters superposes, c'est moins beau)
    spots = [(330, 790, 580)]
    for (x, y, w), k in zip(spots, vs[:1]):
        imgs += f'<div class="abs" style="left:{x + 40}px;top:{y + int(w * 0.8) - 50}px;width:{w - 80}px;height:80px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.75),transparent)"></div>'
        imgs += f'<img class="veh" src="{A}vehicles/{k}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{int(w * 0.8)}px;filter:drop-shadow(0 40px 36px rgba(0,0,0,.6))">'
    return f'''<div class="s nv">
<img class="abs" src="{uri}" style="inset:0;width:1080px;height:1350px;object-fit:cover">
<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(14,27,42,.92) 0%,rgba(14,27,42,.62) 38%,rgba(14,27,42,.15) 62%,rgba(14,27,42,.75) 100%)"></div>
<div class="abs" style="left:40px;right:40px;top:40px;bottom:40px;border:2px solid rgba(232,207,146,.55);border-radius:28px"></div>
<div class="abs" style="left:0;right:0;top:90px;display:flex;flex-direction:column;align-items:center;text-align:center">
<img src="{A}badge.png" style="width:140px;filter:drop-shadow(0 8px 20px rgba(0,0,0,.4))">
<div style="display:flex;align-items:center;gap:22px;margin-top:28px"><i style="width:70px;height:2px;background:#C9A24D"></i><span class="eyebrow" style="color:#E8CF92">{e(c.get("eyebrow"))}</span><i style="width:70px;height:2px;background:#C9A24D"></i></div>
<h1 class="serif" style="font-size:{fit(c.get("title1"), 128, 11)}px;line-height:1.0;font-weight:800;margin-top:22px;text-shadow:0 6px 30px rgba(0,0,0,.5)">{e(c.get("title1"))}<br><i style="color:#E8CF92">{e(c.get("title2"))}</i></h1>
<p style="font-size:34px;color:#fff;margin-top:24px;padding:12px 30px;border-radius:999px;background:rgba(14,27,42,.55)">{e(c.get("subtitle"))}</p></div>
{imgs}
<div class="abs" style="left:76px;bottom:80px;display:flex;align-items:center;gap:14px;font-size:30px;font-weight:600;color:#142639;padding:16px 30px;border-radius:999px;background:#E8CF92">Swipe {ARROW.format(c="#142639")}</div>
{pin(place, 640, 1192) if not vs else ''}{credit(cred, pos="right:60px;bottom:52px")}</div>'''


def vehicle_slide(s, k, n, A, V, photos=None):
    v = V[s['vehicle']]
    uri, place, cred = photo_of(s['photo'], photos or {}) if s.get('photo') else scene(k)
    w, h = v['size']
    sc = min(860 / w, 430 / h)
    W, HH = int(w * sc), int(h * sc)
    left, top = (1080 - W) // 2, 905 - HH
    name = s.get('name') or v['name']
    rates = ''.join(f'<p><span>{e(l)}</span><em>' + ''.join(f'<u class="{"on" if j < r else ""}"></u>' for j in range(5)) + '</em></p>'
                    for l, r in (s.get('rates') or [])[:3])
    best = ''.join(f'<div>{e(b)}</div>' for b in (s.get('best') or [])[:2])
    foot = s.get('footnote') or ('Helmets & phone holder included' if v['type'] == 'scooter' else 'Free delivery from 4 days')
    return f'''<div class="s" style="background:#F3F1EA">
<img class="abs" src="{uri}" style="left:0;top:0;width:1080px;height:780px;object-fit:cover">
<div class="abs" style="left:0;top:0;width:1080px;height:782px;background:linear-gradient(180deg,rgba(14,27,42,.85) 0%,rgba(14,27,42,.35) 30%,rgba(14,27,42,0) 55%,rgba(243,241,234,0) 78%,rgba(243,241,234,1) 100%)"></div>
<div class="top"><img src="{A}badge.png" style="filter:drop-shadow(0 6px 14px rgba(0,0,0,.4))">{idx(k, n)}</div>
<div class="abs" style="left:70px;top:200px;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.5)"><div style="font-size:28px;font-weight:600;letter-spacing:.32em;color:#E8CF92">{e((s.get("category") or v["category"]).upper())}</div>
<div class="serif" style="font-size:{fit(name, 110, 11)}px;font-weight:800;line-height:1;margin-top:14px">{e(name)}</div></div>
<div class="abs" style="right:66px;top:186px;width:220px;height:220px;border-radius:50%;background:#C9A24D;border:6px solid #fff;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#142639;box-shadow:0 20px 50px rgba(0,0,0,.35);transform:rotate(-6deg)">
<span style="font-size:22px;font-weight:600;letter-spacing:.12em">FROM</span><b class="serif" style="font-size:{60 if v["price"] >= 1000 else 70}px;line-height:1">{v["price"]:,}</b><span style="font-size:24px;font-weight:600">฿ / day</span></div>
{pin(place, 70, 380)}{credit(cred, pos="left:80px;top:452px")}
<div class="floor" style="left:{left + 40}px;top:{top + HH - 34}px;width:{W - 80}px;height:60px;background:radial-gradient(closest-side,rgba(20,38,57,.45),rgba(20,38,57,0))"></div>
<img class="veh" src="{A}vehicles/{s["vehicle"]}.png" style="left:{left}px;top:{top}px;width:{W}px;height:{HH}px;filter:drop-shadow(0 40px 34px rgba(20,38,57,.4))">
<div class="best" style="bottom:120px;box-shadow:0 30px 60px rgba(20,38,57,.25);border:2px solid rgba(201,162,77,.5)"><div class="bl"><h3>BEST FOR</h3>{best}</div><div class="rt">{rates}</div></div>
<div class="foot"><span>{e(foot)}</span>{dots(k, n + 2)}<span>{ARROW.format(c="#1C3350")}</span></div></div>'''


FALLBACK = set()  # photos Pixabay non trouvees a Samui : la slide montre l'icone


def tip_slide(s, k, n, A, photos):
    ok = s.get('photo') and s.get('photo') not in FALLBACK
    uri, place, cred = photo_of(s.get('photo'), photos) if ok else (None, '', '')
    if uri:
        visual = (f'<img class="abs" src="{uri}" style="inset:0;width:1080px;height:1350px;object-fit:cover">'
                  '<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(14,27,42,.55) 0%,rgba(14,27,42,0) 24%,rgba(14,27,42,0) 40%,rgba(14,27,42,.88) 66%,rgba(14,27,42,.97) 100%)"></div>')
    elif s.get('vehicle'):
        bu, _, _ = scene(k + 2)
        visual = (f'<img class="abs" src="{bu}" style="inset:-30px;width:1140px;height:1410px;object-fit:cover;filter:blur(5px) brightness(.62) saturate(1.3)">'
                  '<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(14,27,42,.35) 0%,rgba(14,27,42,0) 30%,rgba(14,27,42,.75) 58%,rgba(14,27,42,.97) 72%)"></div>'
                  '<div class="abs" style="left:190px;top:130px;width:700px;height:700px;border-radius:50%;background:radial-gradient(rgba(232,207,146,.38),transparent 68%)"></div>'
                  '<div class="abs" style="left:220px;top:705px;width:640px;height:70px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.85),transparent)"></div>'
                  f'<img class="veh" src="{A}vehicles/{s["vehicle"]}.png" style="left:190px;top:250px;width:700px;height:490px;filter:drop-shadow(0 30px 30px rgba(0,0,0,.55))">')
    else:
        bu, _, _ = scene(k + 2)
        visual = (f'<img class="abs" src="{bu}" style="inset:-30px;width:1140px;height:1410px;object-fit:cover;filter:blur(14px) brightness(.45)">'
                  f'<div class="abs" style="left:290px;top:200px;width:500px;height:500px;border-radius:50%;background:radial-gradient(rgba(201,162,77,.28),transparent 70%)"></div>'
                  f'<div class="abs" style="left:0;right:0;top:150px;height:600px;display:flex;align-items:center;justify-content:center">{icon(s.get("icon", "star"), 320, "#E8CF92", 1.4)}</div>')
    return f'''<div class="s nv">{visual}
<div class="top"><img src="{A}badge.png" style="filter:drop-shadow(0 6px 14px rgba(0,0,0,.4))">{idx(k, n)}</div>
<div class="abs" style="left:70px;right:70px;top:800px;color:#fff">
<div style="display:flex;align-items:center;gap:20px"><span style="width:96px;height:96px;border-radius:50%;background:#C9A24D;display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 14px 30px rgba(0,0,0,.35)">{icon(s.get("icon", "star"), 56, "#142639", 2.4)}</span>
<span style="font-size:26px;font-weight:600;letter-spacing:.3em;color:#E8CF92">{e(("Koh Samui" if not place or place.lower() == str(s.get("title", "")).lower() else place).upper())} · {k:02d}</span></div>
<div class="serif" style="font-size:{fit(s.get("title"), 88, 20)}px;font-weight:800;line-height:1.02;margin-top:26px">{e(s.get("title"))}</div>
<p style="font-size:35px;line-height:1.42;color:rgba(255,255,255,.86);margin-top:20px">{e(s.get("text"))}</p></div>
<div class="foot" style="color:rgba(255,255,255,.75)"><span style="font-size:19px">{e(s.get("footnote") or cred)}</span><span>{ARROW.format(c="#E8CF92")}</span></div></div>'''


def cta_slide(c, A, V=None, vehicle=None):
    uri, place, cred = scene(3)
    veh = (f'<div class="abs" style="left:300px;top:742px;width:480px;height:40px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.55),transparent)"></div>'
           f'<img class="veh" src="{A}vehicles/{vehicle}.png" style="left:340px;top:500px;width:400px;height:270px;filter:drop-shadow(0 30px 24px rgba(0,0,0,.6))">') if vehicle else ''
    feats = ''.join(f'<div style="display:flex;align-items:center;gap:14px;padding:22px 24px;border-radius:22px;background:rgba(255,255,255,.08);border:1.5px solid rgba(201,162,77,.6);font-size:28px">{icon(i, 44, "#C9A24D", 1.8)}{e(t)}</div>'
                    for i, t in [("truck", "Free delivery"), ("helmet", "Helmets included"), ("star", "4.9 · 245+ reviews"), ("clock", "Open 9 am – 7 pm")])
    t = max(c.get("title1", ""), c.get("title2", ""), key=len)
    return f'''<div class="s nv">
<img class="abs" src="{uri}" style="inset:0;width:1080px;height:1350px;object-fit:cover">
<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(14,27,42,.9) 0%,rgba(14,27,42,.45) 30%,rgba(14,27,42,.55) 50%,rgba(14,27,42,.94) 66%,rgba(14,27,42,.98) 100%)"></div>
<div class="abs" style="left:40px;right:40px;top:40px;bottom:40px;border:2px solid rgba(232,207,146,.5);border-radius:28px"></div>
<div class="abs" style="left:80px;right:80px;top:90px;display:flex;flex-direction:column;align-items:center;text-align:center">
<img src="{A}badge.png" style="width:130px"><span class="eyebrow" style="color:#E8CF92;margin-top:24px">{e(c.get("eyebrow", "Teddy Bike Samui"))}</span>
<h1 class="serif" style="font-size:{fit(t, 96, 17)}px;line-height:1.04;font-weight:800;margin-top:18px">{e(c.get("title1"))}<br><i style="color:#E8CF92">{e(c.get("title2"))}</i></h1></div>
{veh}
<p class="abs" style="left:110px;right:110px;top:{790 if vehicle else 560}px;text-align:center;font-size:32px;line-height:1.4;color:rgba(255,255,255,.9)">{e(c.get("text"))}</p>
<div class="abs" style="left:90px;right:90px;top:900px;display:grid;grid-template-columns:1fr 1fr;gap:18px;color:#fff">{feats}</div>
<div class="abs" style="left:0;right:0;top:1110px;display:flex;flex-direction:column;align-items:center;gap:20px">
<span style="display:flex;align-items:center;gap:16px;background:#25D366;color:#fff;font-size:44px;font-weight:600;padding:24px 54px;border-radius:999px;box-shadow:0 20px 50px rgba(37,211,102,.35)">{WA.replace('fill="#25D366"', 'fill="#fff"').replace('34', '46')}+66 62 418 3134</span>
<span style="font-size:30px;color:rgba(255,255,255,.8)">teddybikesamui.com</span></div></div>'''


def carousel(c, A, V, photos):
    slides = c['slides']
    n = len(slides)
    out = [cover(c, A, V, photos)]
    for k, s in enumerate(slides, 1):
        out.append(vehicle_slide(s, k, n, A, V, photos) if s.get('kind') == 'vehicle' else tip_slide(s, k, n, A, photos))
    out.append(cta_slide(c.get('cta', {}), A, V, c.get('cta', {}).get('vehicle') or (c.get('vehicles') or [None])[0]))
    return [page(b, A) for b in out]


TRUST = None


def friday(f, A, V, photos):
    trust = ''.join(f'<div>{icon(i, 46, "#C9A24D", 1.6)}<b>{e(a)}</b><span>{e(b)}</span></div>' for i, a, b in [
        ('truck', 'Free delivery', 'scooters 3+ days'), ('helmet', 'Helmets included', 'with every scooter'),
        ('star', '4.9 on Google', '245+ reviews'), ('people', 'English & French', 'spoken')])
    if f.get('kind') == 'paysage':
        uri, place, cred = photo_of(f['photo'], photos)
        offers = ''.join(f'<div style="padding:16px 28px;border-radius:999px;background:rgba(14,27,42,.6);border:1.5px solid rgba(232,207,146,.8);color:#fff;font-size:28px;font-weight:600">{e(o)}</div>' for o in f.get('offers', [])[:2])
        body = f'''<div class="s" style="background:#142639">
<img class="abs" src="{uri}" style="inset:0;width:1080px;height:1254px;object-fit:cover">
<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(14,27,42,.55) 0%,rgba(14,27,42,0) 22%,rgba(14,27,42,0) 45%,rgba(14,27,42,.85) 72%,#142639 93%)"></div>
<div class="abs" style="left:40px;right:40px;top:40px;bottom:136px;border:2px solid rgba(232,207,146,.55);border-radius:28px"></div>
<img class="abs" src="{A}badge.png" style="left:76px;top:76px;width:130px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.45))">
{pin(place, 600, 96)}
<div class="abs" style="left:80px;right:80px;top:760px;color:#fff">
<span class="eyebrow" style="color:#E8CF92">{e(f.get("eyebrow"))}</span>
<h1 class="serif" style="font-size:{fit(max(f.get("title1", ""), f.get("title2", ""), key=len), 112, 14)}px;line-height:1.0;font-weight:800;margin-top:16px;text-shadow:0 6px 30px rgba(0,0,0,.5)">{e(f.get("title1"))}<br><i style="color:#E8CF92">{e(f.get("title2"))}</i></h1>
<p style="font-size:33px;line-height:1.4;color:rgba(255,255,255,.88);margin-top:18px;max-width:880px">{e(f.get("text"))}</p>
<div style="margin-top:26px;display:flex;gap:16px">{offers}</div></div>
{credit(cred, pos="right:76px;top:160px")}
<div class="fbar" style="background:#0E1B2A">{FOOT}</div></div>'''
        return page(body, A)
    v = V[f['vehicle']]
    uri, place, cred = photo_of(f['photo'], photos) if f.get('photo') else scene(1)
    w, h = v['size']
    sc = min(760 / w, 560 / h)
    W, HH = int(w * sc), int(h * sc)
    left, top = 70 + (700 - W) // 2, 1060 - HH
    p2 = f.get('second_price') or {'label': 'Cars from', 'value': 1100}
    body = f'''<div class="s" style="background:#F3F1EA">
<img class="abs" src="{uri}" style="left:0;top:0;width:1080px;height:860px;object-fit:cover">
<div class="abs" style="left:0;top:0;width:1080px;height:862px;background:linear-gradient(180deg,rgba(14,27,42,.88) 0%,rgba(14,27,42,.45) 32%,rgba(14,27,42,0) 58%,rgba(243,241,234,0) 80%,#F3F1EA 100%)"></div>
<div class="abs" style="top:54px;left:0;right:0;display:flex;flex-direction:column;align-items:center;text-align:center;color:#fff">
<img src="{A}badge.png" style="width:126px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.45))">
<div style="display:flex;align-items:center;gap:20px;margin-top:20px"><i style="width:60px;height:2px;background:#C9A24D"></i><span class="eyebrow" style="color:#E8CF92">{e(f.get("eyebrow", "Koh Samui · Thailand"))}</span><i style="width:60px;height:2px;background:#C9A24D"></i></div>
<h1 class="serif" style="font-size:{fit(f.get("title1"), 128, 11)}px;line-height:.98;font-weight:800;margin-top:12px;text-shadow:0 6px 30px rgba(0,0,0,.5)">{e(f.get("title1"))}<i style="display:block;color:#E8CF92;font-size:{fit(f.get("title2"), 104, 12)}px;margin-top:4px">{e(f.get("title2"))}</i></h1></div>
{pin(place, 70, 560)}{credit(cred, pos="right:30px;top:830px")}
<div class="floor" style="left:{left + 30}px;top:{top + HH - 30}px;width:{W - 60}px;height:56px;background:radial-gradient(closest-side,rgba(20,38,57,.45),rgba(20,38,57,0))"></div>
<img class="veh" src="{A}vehicles/{f["vehicle"]}.png" style="left:{left}px;top:{top}px;width:{W}px;height:{HH}px;filter:drop-shadow(0 40px 34px rgba(20,38,57,.42))">
<div class="abs" style="right:60px;top:700px;display:flex;flex-direction:column;gap:16px">
<div style="width:260px;padding:20px 24px;border-radius:24px;background:#1C3350;color:#fff;display:flex;flex-direction:column;gap:2px;box-shadow:0 18px 40px rgba(20,38,57,.3);border:2px solid #C9A24D"><span style="font-size:22px;opacity:.85">{e(v["name"])}</span><b class="serif" style="font-size:60px;line-height:1">{v["price"]:,} ฿</b><small style="font-size:22px;opacity:.75">per day</small></div>
<div style="width:260px;padding:20px 24px;border-radius:24px;background:#fff;color:#1C3350;display:flex;flex-direction:column;gap:2px;box-shadow:0 18px 40px rgba(20,38,57,.15)"><span style="font-size:22px;opacity:.8">{e(p2["label"])}</span><b class="serif" style="font-size:60px;line-height:1">{p2["value"]:,} ฿</b><small style="font-size:22px;opacity:.75">per day</small></div></div>
<div class="abs" style="left:50px;right:50px;top:1100px;padding:20px 10px;background:#fff;border-radius:26px;box-shadow:0 16px 40px rgba(20,38,57,.1)"><div class="trust">{trust}</div></div>
<div class="fbar">{FOOT}</div></div>'''
    return page(body, A)
