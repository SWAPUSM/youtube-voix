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
'''


def e(s):
    return H.escape(str(s or ''))


def fit(s, base, maxlen):
    return min(base, int(base * maxlen / max(1, len(str(s or '')))))


def page(body, assets):
    return ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">'
            '<script src="icons.js"></script><style>' + CSS + '</style></head><body>' + body +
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


def cover(c, A, V, photos):
    vs = c.get('vehicles') or []
    imgs = ''
    spots = [(20, 830, 420), (590, 890, 450), (380, 720, 330)]
    for (x, y, w), k in zip(spots, vs[:3]):
        imgs += f'<img class="veh" src="{A}vehicles/{k}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{int(w*0.78)}px;filter:drop-shadow(0 40px 40px rgba(0,0,0,.5))">'
    bg = ''
    if c.get('photo'):
        bg = (f'<img class="abs" src="{photos[c["photo"]]}" style="inset:0;width:1080px;height:1350px;object-fit:cover">'
              '<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(16,31,48,.92) 0%,rgba(16,31,48,.55) 50%,rgba(16,31,48,.85) 100%)"></div>')
    return f'''<div class="s nv">{bg}
<div class="abs" style="left:0;right:0;top:80px;display:flex;flex-direction:column;align-items:center;text-align:center">
<img src="{A}badge.png" style="width:150px"><span class="eyebrow" style="color:#E8CF92;margin-top:30px">{e(c.get("eyebrow"))}</span>
<h1 class="serif" style="font-size:{fit(c.get("title1"),124,11)}px;line-height:1.02;font-weight:800;margin-top:24px">{e(c.get("title1"))}<br><i style="color:#E8CF92">{e(c.get("title2"))}</i></h1>
<p style="font-size:34px;color:rgba(255,255,255,.8);margin-top:24px">{e(c.get("subtitle"))}</p></div>
{imgs}
<div class="abs" style="left:60px;bottom:60px;display:flex;align-items:center;gap:14px;font-size:30px;font-weight:600;color:#fff;padding:16px 28px;border-radius:999px;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.35)">Swipe {ARROW.format(c="#fff")}</div>
<div class="line" style="left:0;width:700px;top:1290px"></div></div>'''


def vehicle_slide(s, k, n, A, V):
    v = V[s['vehicle']]
    left, top, W, HH = veh_box(v)
    name = s.get('name') or v['name']
    rates = ''.join(f'<p><span>{e(l)}</span><em>' + ''.join(f'<u class="{"on" if j < r else ""}"></u>' for j in range(5)) + '</em></p>'
                    for l, r in (s.get('rates') or [])[:3])
    best = ''.join(f'<div>{e(b)}</div>' for b in (s.get('best') or [])[:2])
    foot = s.get('footnote') or ('Helmets & phone holder included' if v['type'] == 'scooter' else 'Free delivery from 4 days')
    return f'''<div class="s cr">
<div class="line" style="left:-200px;width:1400px;top:180px;opacity:.6"></div>
<div class="top"><img src="{A}badge.png"><span class="idx">{k:02d} / {n:02d}</span></div>
<div class="name" style="font-size:{fit(name,100,11)}px"><small>{e((s.get("category") or v["category"]).upper())}</small>{e(name)}</div>
<div class="price"><span>from</span><b>{v["price"]:,} ฿</b><span>per day</span></div>
<div class="floor" style="left:{left+30}px;top:{top+HH-30}px;width:{W-60}px"></div><img class="veh" src="{A}vehicles/{s["vehicle"]}.png" style="left:{left}px;top:{top}px;width:{W}px;height:{HH}px">
<div class="best"><div class="bl"><h3>BEST FOR</h3>{best}</div><div class="rt">{rates}</div></div>
<div class="foot"><span>{e(foot)}</span>{dots(k, n + 2)}<span>{ARROW.format(c="#1C3350")}</span></div></div>'''


FALLBACK = set()  # photos Pixabay non trouvees a Samui : la slide montre l'icone


def tip_slide(s, k, n, A, photos):
    ph = photos.get(s.get('photo')) if s.get('photo') and s.get('photo') not in FALLBACK else None
    top_area = (f'<div class="abs" style="left:70px;right:70px;top:190px;height:560px;border-radius:34px;overflow:hidden;box-shadow:0 30px 60px rgba(20,38,57,.25)"><img src="{ph}" style="width:100%;height:100%;object-fit:cover"></div>'
                if ph else f'<div class="abs" style="left:70px;right:70px;top:190px;height:560px;border-radius:34px;background:#1C3350;display:flex;align-items:center;justify-content:center">{icon(s.get("icon","star"),300,"#C9A24D",1.6)}</div>')
    return f'''<div class="s cr">
<div class="top"><img src="{A}badge.png"><span class="idx">{k:02d} / {n:02d}</span></div>
{top_area}
<div class="abs" style="left:110px;top:700px;width:120px;height:120px;border-radius:50%;background:#C9A24D;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 30px rgba(201,162,77,.45)">{icon(s.get("icon","star"),70,"#142639",2.4)}</div>
<div class="abs" style="left:70px;right:70px;top:850px">
<div class="serif" style="font-size:{fit(s.get("title"),76,22)}px;font-weight:800;line-height:1.05">{e(s.get("title"))}</div>
<p style="font-size:34px;line-height:1.45;color:#3C5470;margin-top:22px">{e(s.get("text"))}</p></div>
<div class="foot"><span>{e(s.get("footnote",""))}</span>{dots(k, n + 2)}<span>{ARROW.format(c="#1C3350")}</span></div></div>'''


def cta_slide(c, A):
    return f'''<div class="s nv">
<div class="abs" style="left:0;right:0;top:110px;display:flex;flex-direction:column;align-items:center;text-align:center">
<img src="{A}badge.png" style="width:170px"><span class="eyebrow" style="color:#E8CF92;margin-top:34px">{e(c.get("eyebrow","Teddy Bike Samui"))}</span>
<h1 class="serif" style="font-size:{fit(c.get("title1"),112,18)}px;line-height:1.04;font-weight:800;margin-top:24px">{e(c.get("title1"))}<br><i style="color:#E8CF92">{e(c.get("title2"))}</i></h1>
<p style="font-size:36px;line-height:1.45;color:rgba(255,255,255,.82);margin-top:30px;padding:0 120px">{e(c.get("text"))}</p></div>
<div class="abs" style="left:90px;right:90px;top:880px;display:grid;grid-template-columns:1fr 1fr;gap:20px;color:#fff">
<div style="padding:26px;border-radius:24px;border:1.5px solid rgba(201,162,77,.6);font-size:30px;display:flex;align-items:center;gap:14px">{icon("truck",48,"#C9A24D",1.8)}Free delivery</div>
<div style="padding:26px;border-radius:24px;border:1.5px solid rgba(201,162,77,.6);font-size:30px;display:flex;align-items:center;gap:14px">{icon("star",48,"#C9A24D",1.8)}4.9 · 245+ reviews</div></div>
<div class="abs" style="left:0;right:0;top:1060px;display:flex;flex-direction:column;align-items:center;gap:26px">
<span style="display:flex;align-items:center;gap:16px;background:#25D366;color:#fff;font-size:44px;font-weight:600;padding:26px 54px;border-radius:999px;box-shadow:0 20px 50px rgba(37,211,102,.35)">{WA.replace('fill="#25D366"', 'fill="#fff"').replace('34', '46')}+66 62 418 3134</span>
<span style="font-size:32px;color:rgba(255,255,255,.8)">teddybikesamui.com</span></div></div>'''


def carousel(c, A, V, photos):
    slides = c['slides']
    n = len(slides)
    out = [cover(c, A, V, photos)]
    for k, s in enumerate(slides, 1):
        out.append(vehicle_slide(s, k, n, A, V) if s.get('kind') == 'vehicle' else tip_slide(s, k, n, A, photos))
    out.append(cta_slide(c.get('cta', {}), A))
    return [page(b, A) for b in out]


TRUST = None


def friday(f, A, V, photos):
    if f.get('kind') == 'paysage':
        offers = ''.join(f'<div style="display:flex;align-items:center;gap:8px;padding:16px 26px;border-radius:18px;border:1.5px solid rgba(201,162,77,.75);color:#fff;font-size:27px">{e(o)}</div>' for o in f.get('offers', [])[:2])
        body = f'''<div class="s" style="background:#1C3350">
<img class="abs" src="{photos[f["photo"]]}" style="left:0;top:0;width:1080px;height:800px;object-fit:cover">
<div class="abs" style="left:0;top:500px;width:1080px;height:302px;background:linear-gradient(180deg,rgba(28,51,80,0),#1C3350)"></div>
<img class="abs" src="{A}badge.png" style="right:44px;top:40px;width:118px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.35))">
<div class="abs" style="left:70px;right:70px;top:720px;text-align:center;display:flex;flex-direction:column;align-items:center">
<span class="eyebrow" style="color:#C9A24D">{e(f.get("eyebrow"))}</span>
<h1 class="serif" style="font-size:{fit(f.get("title1"),96,16)}px;line-height:1.02;color:#fff;font-weight:700;margin-top:18px">{e(f.get("title1"))}<br><i style="color:#9FB4CB">{e(f.get("title2"))}</i></h1>
<p style="font-size:32px;line-height:1.4;color:rgba(255,255,255,.82);margin-top:22px;max-width:820px">{e(f.get("text"))}</p>
<div style="margin-top:34px;display:flex;gap:18px">{offers}</div></div>
<div class="fbar" style="background:#142639;border-top:none">{FOOT}</div></div>'''
    else:
        v = V[f['vehicle']]
        left, top, W, HH = veh_box(v, 470, 1060, 650)
        left = 80 + (650 - W) // 2
        trust = ''.join(f'<div>{icon(i,46,"#C9A24D",1.6)}<b>{e(a)}</b><span>{e(b)}</span></div>' for i, a, b in [
            ('truck', 'Free delivery', 'scooters 3+ days'), ('helmet', 'Helmets included', 'with every scooter'),
            ('star', '4.9 on Google', '245+ reviews'), ('people', 'English & French', 'spoken')])
        p2 = f.get('second_price') or {'label': 'Cars from', 'value': 900}
        body = f'''<div class="s" style="background:radial-gradient(900px 620px at 50% 58%,#FFFFFF 0%,#EEF1EE 55%,#E2E8E3 100%)">
<div class="abs" style="top:56px;left:0;right:0;display:flex;flex-direction:column;align-items:center;text-align:center">
<img src="{A}badge.png" style="width:132px"><span class="eyebrow" style="color:#5E7A96;margin-top:22px">{e(f.get("eyebrow","Koh Samui · Thailand"))}</span>
<h1 class="serif" style="font-size:{fit(f.get("title1"),132,10)}px;line-height:.95;font-weight:800;letter-spacing:-1px;margin-top:14px">{e(f.get("title1"))}<i style="display:block;font-style:italic;color:#5E7A96;font-weight:700;font-size:{fit(f.get("title2"),104,10)}px;margin-top:6px">{e(f.get("title2"))}</i></h1></div>
<div class="floor" style="left:{left+20}px;top:{top+HH-28}px;width:{W-40}px"></div><img class="veh" src="{A}vehicles/{f["vehicle"]}.png" style="left:{left}px;top:{top}px;width:{W}px;height:{HH}px">
<div class="abs" style="right:70px;top:640px;display:flex;flex-direction:column;gap:16px">
<div style="width:250px;padding:18px 22px;border-radius:22px;background:#1C3350;color:#fff;display:flex;flex-direction:column;gap:2px;box-shadow:0 18px 40px rgba(20,38,57,.22)"><span style="font-size:22px;opacity:.8">{e(v["name"])} from</span><b class="serif" style="font-size:56px;line-height:1">{v["price"]:,} ฿</b><small style="font-size:22px;opacity:.75">per day</small></div>
<div style="width:250px;padding:18px 22px;border-radius:22px;background:#fff;color:#1C3350;display:flex;flex-direction:column;gap:2px;box-shadow:0 18px 40px rgba(20,38,57,.12)"><span style="font-size:22px;opacity:.8">{e(p2["label"])}</span><b class="serif" style="font-size:56px;line-height:1">{p2["value"]:,} ฿</b><small style="font-size:22px;opacity:.75">per day</small></div></div>
<div class="abs" style="left:50px;right:50px;top:1110px;padding:20px 10px;background:rgba(255,255,255,.75);border-radius:26px;border:1px solid rgba(28,51,80,.08)"><div class="trust">{trust}</div></div>
<div class="fbar">{FOOT}</div></div>'''
    return page(body, A)
