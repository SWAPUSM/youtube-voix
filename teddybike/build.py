"""Teddy Bike Samui - fabrique les posts d'une semaine.

python teddybike/build.py teddybike/weeks/2026-12-07.json [--no-voice]

Sortie : teddybike/work/<semaine>/ (reel.mp4, reel_cover.jpg, carousel_1.png..., friday.png, posts.json)
"""
import asyncio, json, os, re, shutil, subprocess, sys, urllib.parse, urllib.request, wave
from pathlib import Path

import numpy as np

# Pixabay refuse (403) le User-Agent par defaut de Python
_op = urllib.request.build_opener(); _op.addheaders = [("User-Agent", "Mozilla/5.0 (TeddyBikeBot)")]
urllib.request.install_opener(_op)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TPL = HERE / "templates"
A_REL = "../assets/"
V = json.load(open(HERE / "vehicles.json"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import stills  # noqa: E402

FPS = 30
SR = 44100


# ---------------------------------------------------------------- photos
def resolve_photos(week, work):
    keys = set()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "photo" and isinstance(v, str):
                    keys.add(v)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(week)
    used = set(json.load(open(HERE / "used_photos.json"))) if (HERE / "used_photos.json").exists() else set()
    out = {}
    (work / "photos").mkdir(parents=True, exist_ok=True)
    for key in sorted(keys):
        if key.startswith("site:"):
            out[key] = (HERE / "assets" / "photos" / (key[5:] + ".jpg")).as_uri()
            continue
        q = key.split(":", 1)[1] if ":" in key else key
        api = os.environ.get("PIXABAY_API_KEY")
        path = work / "photos" / (re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-") + ".jpg")
        if api:
            url = ("https://pixabay.com/api/?" + urllib.parse.urlencode(
                {"key": api, "q": q, "image_type": "photo", "min_width": 1600, "safesearch": "true",
                 "per_page": 200, "order": "popular"}))
            try:
                hits = json.load(urllib.request.urlopen(url, timeout=60)).get("hits", [])
            except Exception as err:
                print("pixabay erreur", q, err); hits = []
            # Seulement des photos de Koh Samui : le tag "samui" est obligatoire,
            # et on prefere celles dont les tags contiennent tous les mots cherches.
            hits = [h for h in hits if "samui" in h.get("tags", "").lower()]
            words = [w for w in q.lower().split() if w not in ("koh", "samui", "ko")]
            hits.sort(key=lambda h: -sum(w in h.get("tags", "").lower() for w in words))
            if words and hits:
                best = sum(w in hits[0].get("tags", "").lower() for w in words)
                hits = [h for h in hits if sum(w in h.get("tags", "").lower() for w in words) == best]
                if best == 0:
                    hits = []
            hits = [h for h in hits if str(h["id"]) not in used] or hits
            if hits:
                h = hits[0]
                used.add(str(h["id"]))
                src = h.get("largeImageURL") or h["webformatURL"]
                urllib.request.urlretrieve(src, path)
                print("photo", q, "->", h["id"])
        if not path.exists():  # secours : une photo du site
            shutil.copy(HERE / "assets" / "photos" / "private-car-island-tour.jpg", path)
            stills.FALLBACK.add(key)
            print("photo de secours pour", q)
        out[key] = path.as_uri()
    json.dump(sorted(used), open(HERE / "used_photos.json", "w"))
    return out


# ---------------------------------------------------------------- voix
def el_voice(reel, work):
    """Voix ElevenLabs : le fichier (lien dans "voiceover") est telecharge une fois et garde dans voices/<semaine>.mp3.
    Les temps des mots ("words") donnent le debut de chaque phrase."""
    vo = reel["voiceover"]
    mp3 = HERE / "voices" / f"{reel['_week']}.mp3"
    mp3.parent.mkdir(exist_ok=True)
    if not mp3.exists():
        for u in (vo.get("url"), vo.get("url2")):
            if not u:
                continue
            try:
                urllib.request.urlretrieve(u, mp3); break
            except Exception as err:
                print("voix: telechargement rate", err)
    if not mp3.exists():
        raise RuntimeError("voix ElevenLabs introuvable (lien expire ?)")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(work / "voice_raw.wav")], check=True)
    lead = 0.35
    raw = _read_wav(work / "voice_raw.wav")
    words = [w for w in vo.get("words", []) if w.get("type", "word") == "word"]
    lines = [(i, l) for i, s in enumerate(reel["scenes"]) for l in s["say"]]
    counts = [len(re.sub(r"\*\*", "", l).split()) for _, l in lines]
    if not words or sum(counts) != len(words):  # secours : temps au prorata des lettres
        print("voix: mots non alignes", sum(counts), len(words))
        tot = len(raw) / SR; n = sum(len(l) for _, l in lines); t = 0; words = []
        for (_, l), c in zip(lines, counts):
            d = tot * len(l) / n
            words += [{"start": t + d * j / c, "end": t + d * (j + 1) / c} for j in range(c)]; t += d
    # mots de chaque phrase, puis decoupe par scene avec un silence pour que chaque scene dure au moins "dur"
    k, lw = 0, []
    for (i, l), c in zip(lines, counts):
        lw.append((i, l, words[k:k + c])); k += c
    nsc = len(reel["scenes"])
    first = [next(ws[0]["start"] for j, _, ws in lw if j == i) for i in range(nsc)]
    cuts = [0.0] + [max(0.0, first[i] - 0.08) for i in range(1, nsc)] + [len(raw) / SR]
    out, caps, t = [np.zeros(int(SR * lead))], [], lead
    for i in range(nsc):
        seg = raw[int(cuts[i] * SR):int(cuts[i + 1] * SR)]
        mind = float(reel["scenes"][i].get("dur", 3.4 if i == nsc - 1 else 2.6))
        for j, l, ws in lw:
            if j == i:
                caps.append([round((t + ws[0]["start"] - cuts[i]) * 1000), round((t + ws[-1]["end"] - cuts[i]) * 1000), l, i])
        pad = max(0.0, mind - len(seg) / SR)
        out += [seg, np.zeros(int(SR * pad))]; t += len(seg) / SR + pad
    a = np.concatenate(out)
    wav = work / "voice.wav"; _write_wav(wav, a, 1)
    return wav, caps, len(a) / SR


def make_voice(reel, work, no_voice=False):
    """Fabrique la voix (Kokoro, voix Fenrir) puis enleve les silences trop longs.
    Renvoie (chemin wav, [[debut_ms, fin_ms, texte_html, scene_index]...], duree_s)."""
    if reel.get("voiceover") and not no_voice:
        return el_voice(reel, work)
    lines = []
    for i, s in enumerate(reel["scenes"]):
        for line in s["say"]:
            lines.append((i, line))
    plain = [re.sub(r"\*\*(.+?)\*\*", r"\1", l) for _, l in lines]
    if no_voice:  # test sans Kokoro : 0,075 s par caractere
        caps, t = [], 0.35
        for (i, l), p in zip(lines, plain):
            d = 0.6 + 0.062 * len(p)
            caps.append([int(t * 1000), int((t + d) * 1000), l, i]); t += d + (0.38 if True else 0)
        silence = np.zeros(int(SR * (t + 1)))
        wav = work / "voice.wav"; _write_wav(wav, silence, 1)
        return wav, caps, t
    import make_voice as MV  # le fabricant de voix du depot (non modifie)
    MV.AUDIO = work
    script = work / "voice.txt"
    script.write_text(f"#voice: {reel.get('voice', 'am_fenrir')}\n#speed: {reel.get('speed', 1.05)}\n" + "\n\n".join(plain) + "\n", encoding="utf-8")
    MV.make_audio(None, script)
    meta = json.load(open(work / "voice.json"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "voice.mp3"), "-ar", str(SR), "-ac", "1", str(work / "voice_raw.wav")], check=True)
    a = _read_wav(work / "voice_raw.wav")
    words, paras = meta["words"], meta["paragraphs"]
    out, caps, t = [np.zeros(int(SR * 0.35))], [], 0.35
    for k, (p, (i, l)) in enumerate(zip(paras, lines)):
        ws = [x for x in words if x["s"] >= p["start"] - 0.01 and x["e"] <= p["end"] + 0.01]
        s0 = max(p["start"], (ws[0]["s"] - 0.06) if ws else p["start"])
        e0 = min(p["end"], (ws[-1]["e"] + 0.18) if ws else p["end"])
        seg = a[int(s0 * SR):int(e0 * SR)]
        loud = np.flatnonzero(np.abs(seg) > 0.012)
        if len(loud):
            seg = seg[max(0, loud[0] - int(.03 * SR)):loud[-1] + int(.08 * SR)]
        d = len(seg) / SR
        caps.append([round(t * 1000), round((t + d) * 1000), l, i])
        out.append(seg); t += d
        nxt = lines[k + 1][0] if k + 1 < len(lines) else None
        gap = 0.38 if nxt is not None and nxt != i else 0.18
        out.append(np.zeros(int(SR * gap))); t += gap
    v = np.concatenate(out)
    wav = work / "voice.wav"; _write_wav(wav, v, 1)
    return wav, caps, t


def _read_wav(p):
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


def _write_wav(p, a, ch):
    w = wave.open(str(p), "wb"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()); w.close()


# ---------------------------------------------------------------- musique + effets
def soundtrack(voice_wav, starts, end_s, extra_pops, out):
    n = int(SR * end_s); t = np.arange(n) / SR
    rng = np.random.default_rng(len(starts) * 7 + int(end_s))
    mus, sfx = np.zeros(n), np.zeros(n)
    def add(buf, sig, at, g=1.0):
        i = int(at * SR); j = min(n, i + len(sig))
        if i < n: buf[i:j] += sig[:j - i] * g
    banks = [[[220, 277.18, 329.63, 415.3], [185, 233.08, 277.18, 369.99], [196, 246.94, 293.66, 369.99], [164.81, 207.65, 246.94, 329.63]],
             [[196, 246.94, 293.66, 369.99], [164.81, 196, 246.94, 293.66], [174.61, 220, 261.63, 329.63], [146.83, 185, 220, 277.18]],
             [[233.08, 293.66, 349.23, 440], [196, 233.08, 293.66, 349.23], [207.65, 261.63, 311.13, 392], [174.61, 220, 261.63, 311.13]]]
    chords = banks[int(rng.integers(0, len(banks)))]
    seg = end_s / 5
    for k in range(5):
        ch = chords[[0, 1, 2, 3, 0][k]]; a0 = int(k * seg * SR); b0 = min(n, int((k + 1) * seg * SR)); tt = t[a0:b0] - t[a0]
        env = np.minimum(1, tt / 1.0) * np.minimum(1, (seg - tt) / 1.0)
        mus[a0:b0] += 0.16 * env * sum(np.sin(2*np.pi*f*tt) + .25*np.sin(4*np.pi*f*tt + 1) + .5*np.sin(np.pi*f*tt) for f in ch) / 4
    bpm = float(rng.choice([96, 100, 104, 108])); beat = 60 / bpm
    x, i = 0.0, 0
    while x < end_s - .5:
        ch = chords[[0, 1, 2, 3, 0][min(4, int(x / seg))]]; f = ch[i % 4] * 2; tt = np.arange(int(SR * .35)) / SR
        add(mus, np.sin(2*np.pi*f*tt) * np.exp(-tt*9) * .09, x); x += beat / 2; i += 1
    def kick():
        tt = np.arange(int(SR*.3))/SR; f = 48 + 80*np.exp(-tt*32); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10)
    def hat():
        tt = np.arange(int(SR*.05))/SR; z = np.diff(np.r_[0, rng.standard_normal(len(tt))]); return z*np.exp(-tt*80)
    x = 0.9
    while x < end_s - .8:
        add(mus, kick(), x, .3); add(mus, hat(), x + beat/2, .05); x += beat
    def whoosh(d=.6):
        m = int(SR*d); z = rng.standard_normal(m); y = np.zeros(m); acc = 0.0
        a_ = .01 + .3*np.sin(np.pi*np.arange(m)/m)**2
        for k in range(m):
            acc += a_[k]*(z[k]-acc); y[k] = acc
        return y*np.sin(np.pi*np.arange(m)/m)**2*2
    def pop():
        tt = np.arange(int(SR*.08))/SR; f = 420 + 580*np.exp(-tt*45); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*40)
    w = whoosh()
    for s in starts[1:]: add(sfx, w, s/1000 - .45, .25)
    for p in extra_pops: add(sfx, pop(), p, .10)
    voice = np.zeros(n); v = _read_wav(voice_wav); voice[:min(n, len(v))] = v[:n]
    env = np.convolve(np.abs(voice), np.ones(int(SR*.25))/int(SR*.25), "same")
    duck = np.convolve(np.where(env > .01, .35, 1.0), np.ones(int(SR*.15))/int(SR*.15), "same")
    mix = mus/max(1e-6, np.abs(mus).max())*.30*duck + sfx/max(1e-6, np.abs(sfx).max())*.12
    if np.abs(voice).max() > 0: mix += voice/np.abs(voice).max()*.92
    fo = np.ones(n); m = int(SR*1.2); fo[-m:] = np.linspace(1, 0, m); mix *= fo*np.minimum(1, t/.3)
    mix /= max(1, np.abs(mix).max()/.97)
    _write_wav(out, np.repeat(mix, 2).reshape(-1, 2).reshape(-1), 2)


def pops_for(scenes, starts):
    out = [.45, 1.85]
    for i, s in enumerate(scenes):
        t = starts[i] / 1000 + .15
        out += {"icon": [t + .2, t + 2.1], "card": [t + .1, t + 2.7], "map": [t + .1] + [t + 1.5 + k*.18 for k in range(4)],
                "list": [t + .1] + [t + .8 + k*.45 for k in range(3)], "stats": [t + .1] + [t + 1.2 + k*.15 for k in range(3)],
                "cta": [t + 1.1, t + 1.25, t + 1.4, t + 2.0]}.get(s["type"], [])
    return out



# ---------------------------------------------------------------- styles « story » / « timer » (reel2.html)
SITE = json.load(open(HERE / "assets" / "site" / "site.json"))
CREDITS = json.load(open(HERE / "photo_credits.json")) if (HERE / "photo_credits.json").exists() else {}


def _offset(page, v):
    if v is None or isinstance(v, (int, float)):
        return v
    for k, y in SITE.get(page, {}).items():  # nom d'un titre de la page (ex. "How it works")
        if k.lower().startswith(str(v).lower()):
            return max(0, y - 120)
    raise ValueError(f"titre introuvable dans {page}: {v}")


def _credit(key):
    if key and key.startswith("site:") and "/" in key:  # site:samui/<lieu> ou site:thailand/<sujet>
        c = CREDITS.get(key.rsplit("/", 1)[1])
        if c:
            return f"Photo: {c['author'].split(' from ')[0]}, {c['license']}"
    return None


def build_story_reel(reel, work, photos, no_voice=False):
    """Reel style « story » (photos + téléphone qui fait défiler le site) ou « timer » (chrono)."""
    scenes = reel["scenes"]
    for s in scenes:
        if s["type"] == "phone":
            if s["page"] not in SITE:
                raise ValueError("page du site inconnue: " + s["page"])
            s["from"] = _offset(s["page"], s.get("from", 0)); s["to"] = _offset(s["page"], s.get("to", s["from"]))
        if s["type"] == "phones":
            for p in s["pages"]:
                assert p in SITE, p
        for k in ("photo",):
            if s.get(k):
                s.setdefault("credit", _credit(s[k])); s[k] = photos[s[k]]
    voiced = all(s.get("say") for s in scenes)
    if voiced:
        wav, caps, dur = make_voice(reel, work, no_voice)
        starts = []
        for i in range(len(scenes)):
            first = next(c for c in caps if c[3] == i)[0]
            starts.append(0 if i == 0 else max(first - 250, starts[-1] + 1400))
        end_ms = int(dur * 1000) + 1200
        caps_html = []  # le texte a l'ecran remplace les sous-titres
    else:
        starts, t = [], 0
        for s in scenes:
            starts.append(t); t += int(float(s.get("dur", 2.6)) * 1000)
        end_ms = t + 400
        wav = work / "voice.wav"; _write_wav(wav, np.zeros(int(SR * (end_ms / 1000 + 1))), 1); caps_html = []
    for s, t in zip(scenes, starts):
        s["start"] = t
    bg = reel.get("bg")
    data = {"assets": A_REL, "style": reel.get("style", "story"), "bg": photos.get(bg) if bg else None,
            "scenes": scenes, "caps": caps_html, "end": end_ms}
    (TPL / "data.js").write_text("window.DATA=" + json.dumps(data) + ";", encoding="utf-8")
    pops = []
    for s, t in zip(scenes, starts):
        pops += [t / 1000 + .85 + k * .55 for k in range(len(s.get("stickers", [])))]
        if s.get("chat"): pops.append(t / 1000 + 1.0)
        pops += [t / 1000 + 1.45 + k * .22 for k in range(len(s.get("chips", [])))]
    return wav, starts, end_ms, pops

# ---------------------------------------------------------------- rendu
async def render(jobs_png, reel_job):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        br = await p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"]) if exe else await p.chromium.launch(args=["--allow-file-access-from-files"])
        for html_path, png, w, h in jobs_png:
            pg = await br.new_page(viewport={"width": w, "height": h})
            await pg.goto(html_path.as_uri()); await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(png)); await pg.close()
        if reel_job:
            html_path, frames_dir, end_ms, cover_ms, cover = reel_job
            pg = await br.new_page(viewport={"width": 1080, "height": 1920})
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(html_path.as_uri()); await pg.wait_for_timeout(1000)
            if errs: raise RuntimeError("erreur page reel: " + errs[0])
            for k in range(int(end_ms * FPS / 1000)):
                await pg.evaluate(f"seek({round(k*1000/FPS)})")
                await pg.screenshot(path=str(frames_dir / f"f{k:05d}.jpg"), type="jpeg", quality=92)
            await pg.evaluate(f"seek({cover_ms})"); await pg.screenshot(path=str(cover), type="jpeg", quality=92)
        await br.close()


def build(week_path, no_voice=False):
    week = json.load(open(week_path))
    name = Path(week_path).stem
    work = HERE / "work" / name
    work.mkdir(parents=True, exist_ok=True)
    photos = resolve_photos(week, work)
    import datetime as _dt
    stills.SEED[0] = _dt.date.fromisoformat(week["monday"]).isocalendar()[1] if "monday" in week else 0
    def prep(reel, vname):
        """Prepare un Reel (voix + data.js) ; renvoie (wav, starts, end_ms, pops, tpl, cover_ms)."""
        reel["_week"] = vname
        for sc_ in reel["scenes"]:
            if isinstance(sc_.get("say"), str): sc_["say"] = [sc_["say"]]
        style = reel.get("style", "motion")
        if style in ("story", "timer"):
            if reel.get("bg"): photos.setdefault(reel["bg"], resolve_photos({"photo": reel["bg"]}, work)[reel["bg"]])
            wav, starts, end_ms, pops = build_story_reel(reel, work, photos, no_voice)
            return wav, starts, end_ms, pops, TPL / "reel2.html", min(2400, starts[1] - 300 if len(starts) > 1 else 1500)
        wav, caps, dur = make_voice(reel, work, no_voice)
        starts = []
        for i in range(len(reel["scenes"])):
            first = next(c for c in caps if c[3] == i)[0]
            starts.append(0 if i == 0 else max(first - 170, starts[-1] + 2600))
        end_ms = int(dur * 1000) + 1300
        for s, t in zip(reel["scenes"], starts):
            s["start"] = t
            if s.get("photo"): s["photo"] = photos[s["photo"]]
        caps_html = [[a, b + 250, re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", stills.e(l).replace("&amp;", "&"))] for a, b, l, _ in caps]
        (TPL / "data.js").write_text("window.DATA=" + json.dumps({"assets": A_REL, "scenes": reel["scenes"], "caps": caps_html, "end": end_ms}) + ";", encoding="utf-8")
        return wav, starts, end_ms, pops_for(reel["scenes"], starts), TPL / "reel.html", 2600

    fr = week["friday"]
    friday_video = fr.get("kind") == "reel"  # formule 2027 : 2 videos (lundi, vendredi) + 1 carrousel (mercredi)
    reels = [("reel", week["reel"], name)] + ([("friday", fr, name + "-friday")] if friday_video else [])
    jobs = []
    car = stills.carousel(week["carousel"], A_REL, V, photos)
    for k, h in enumerate(car, 1):
        p = TPL / f"_carousel_{k}.html"; p.write_text(h, encoding="utf-8"); jobs.append((p, work / f"carousel_{k}.png", 1080, 1350))
    if not friday_video:
        p = TPL / "_friday.html"; p.write_text(stills.friday(fr, A_REL, V, photos), encoding="utf-8"); jobs.append((p, work / "friday.png", 1080, 1350))
    for n_, (out, reel, vname) in enumerate(reels):
        wav, starts, end_ms, pops, tpl, cover_ms = prep(reel, vname)
        frames = work / "frames"
        if frames.exists(): shutil.rmtree(frames)
        frames.mkdir()
        asyncio.run(render(jobs if n_ == 0 else [], (tpl, frames, end_ms, cover_ms, work / f"{out}_cover.jpg")))
        soundtrack(wav, starts, end_ms / 1000, pops, work / "mix.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%05d.jpg"), "-i", str(work / "mix.wav"),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", "-movflags", "+faststart", str(work / f"{out}.mp4")], check=True)
        shutil.rmtree(frames)
    for f in list(TPL.glob("_*.html")) + [TPL / "data.js"]:
        f.unlink(missing_ok=True)
    reel = week["reel"]
    json.dump({"week": name, "monday": week["monday"],
               "reel": {"file": "reel.mp4", "cover": "reel_cover.jpg", "caption": reel["caption"]},
               "carousel": {"files": [f"carousel_{k}.png" for k in range(1, len(car) + 1)], "caption": week["carousel"]["caption"]},
               "friday": ({"file": "friday.mp4", "cover": "friday_cover.jpg", "caption": fr["caption"]} if friday_video
                          else {"file": "friday.png", "caption": fr["caption"]})},
              open(work / "posts.json", "w"), indent=1, ensure_ascii=False)
    print("OK", work)
    return work


if __name__ == "__main__":
    build(sys.argv[1], "--no-voice" in sys.argv)
