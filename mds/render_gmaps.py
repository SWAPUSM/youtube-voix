"""Vidéo éducative Motion Digital Studio : photos sur Google Maps (1080x1920, 30 i/s)."""
import json, math, subprocess, sys, wave
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, "/home/claude/youtube-voix")
import audio_fx as fx

W, H, FPS = 1080, 1920, 30
NAVY = (6, 20, 36); BLUE = (0, 123, 255); CYAN = (0, 209, 255); WHITE = (255, 255, 255)
GREY = (120, 135, 155); CARD = (13, 34, 58); GREEN = (40, 200, 120)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
VOICE = "/home/claude/youtube-voix/audio/mds-google-maps-photos"
data = json.load(open(VOICE + ".json"))
WORDS = data["words"]
DUR = 32.45
S = [p["start"] for p in data["paragraphs"]] + [DUR]


def wt(word, after=0.0):
    for w in WORDS:
        if w["s"] >= after and w["w"].lower().strip(".,?!").startswith(word):
            return w["s"]
    raise KeyError(word)


@lru_cache(None)
def font(size, weight=800):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def prog(t, t0, d): return clamp((t - t0) / d)


# ------------------------------------------------------------------ sprites (dessinés en 3x puis réduits = bords lisses)
SS = 3
def sprite(w, h, fn):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), SS)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def text_img(txt, size, color=WHITE, weight=800, spacing=0):
    f = font(size * SS, weight)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), txt, font=f)
    w = x1 - x0 + spacing * SS * len(txt) + 4 * SS
    im = Image.new("RGBA", (w, y1 - y0 + 8 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spacing:
        x = 0
        for ch in txt:
            d.text((x - x0, 4 * SS - y0), ch, font=f, fill=color)
            x += tmp.textlength(ch, font=f) + spacing * SS
    else:
        d.text((2 * SS - x0, 4 * SS - y0), txt, font=f, fill=color)
    return im.resize((max(1, im.width // SS), max(1, im.height // SS)), Image.LANCZOS)


def paste(frame, spr, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if rot:
        spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = spr.getchannel("A").point(lambda v: int(v * alpha))
        spr = spr.copy(); spr.putalpha(a)
    frame.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


# ------------------------------------------------------------------ fond
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + NAVY
    for (cx, cy, r, col, k) in [(200, 500, 900, BLUE, 0.22), (950, 1500, 900, CYAN, 0.12)]:
        g = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * (r / 2) ** 2))[..., None]
        img += g * (np.array(col) - NAVY) * k
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for gx in range(0, W, 90):
        d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 7))
    for gy in range(0, H, 90):
        d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 7))
    return im
BG = make_bg()

LOGO = Image.open("/home/claude/mds/mark.png").convert("RGBA")
def logo(h):
    return LOGO.resize((int(LOGO.width * h / LOGO.height), h), Image.LANCZOS)
LOGO_SMALL = logo(46)
BRAND1 = text_img("MOTION", 24, WHITE, 800, 5)
BRAND2 = text_img("DIGITAL STUDIO", 13, CYAN, 600, 4)


def header(fr):
    paste(fr, LOGO_SMALL, 432, 128)
    fr.alpha_composite(BRAND1, (478, 102))
    fr.alpha_composite(BRAND2, (480, 136))


# ------------------------------------------------------------------ éléments
def pin_sprite(size, col):
    def fn(d, s):
        w = size * s
        r = w * 0.38
        cx, cy = w / 2, r + 2 * s
        d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, w * 1.3 - 4 * s)], fill=col)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=WHITE)
    return sprite(size, int(size * 1.3), fn)


def map_card():
    def fn(d, s):
        w, h = 900 * s, 1000 * s
        d.rounded_rectangle([0, 0, w - 1, h - 1], 48 * s, fill=(16, 40, 66))
        rnd = np.random.default_rng(4)
        for _ in range(9):  # pâtés de maisons
            x, y = rnd.uniform(40, 760) * s, rnd.uniform(160, 860) * s
            d.rounded_rectangle([x, y, x + rnd.uniform(90, 170) * s, y + rnd.uniform(70, 140) * s], 14 * s, fill=(22, 52, 84))
        d.line([(0, 420 * s), (w, 560 * s)], fill=(38, 74, 112), width=34 * s)
        d.line([(300 * s, 140 * s), (380 * s, h)], fill=(38, 74, 112), width=28 * s)
        d.line([(0, 820 * s), (w, 760 * s)], fill=(38, 74, 112), width=22 * s)
        d.line([(640 * s, 140 * s), (720 * s, h)], fill=(30, 62, 96), width=18 * s)
        d.ellipse([560 * s, 600 * s, 820 * s, 720 * s], fill=(20, 80, 90))  # parc
        d.rounded_rectangle([40 * s, 40 * s, w - 40 * s, 130 * s], 45 * s, fill=WHITE)
        d.ellipse([75 * s, 68 * s, 109 * s, 102 * s], outline=GREY, width=5 * s)
        d.line([(104 * s, 98 * s), (120 * s, 114 * s)], fill=GREY, width=6 * s)
        d.text((145 * s, 62 * s), "coffee near me", font=font(38 * s, 500), fill=(60, 70, 85))
    return sprite(900, 1000, fn)


def photo_tile(size, kind, col1, col2):
    def fn(d, s):
        w = size * s
        for i in range(size):
            k = i / size
            c = tuple(int(col1[j] * (1 - k) + col2[j] * k) for j in range(3))
            d.line([(0, i * s), (w, i * s)], fill=c, width=s + 1)
        m = Image.new("L", (w, w), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, w - 1], 22 * s, fill=255)
        ic = WHITE
        if kind == "door":
            d.rounded_rectangle([w * .32, w * .22, w * .68, w * .86], 10 * s, outline=ic, width=7 * s)
            d.ellipse([w * .57, w * .52, w * .62, w * .57], fill=ic)
            d.line([(w * .2, w * .86), (w * .8, w * .86)], fill=ic, width=7 * s)
        elif kind == "cup":
            d.rounded_rectangle([w * .26, w * .38, w * .64, w * .76], 16 * s, outline=ic, width=7 * s)
            d.arc([w * .56, w * .44, w * .78, w * .66], -90, 90, fill=ic, width=7 * s)
            for x in (.36, .45, .54):
                d.arc([w * x - 8 * s, w * .16, w * x + 8 * s, w * .32], 100, 260, fill=ic, width=5 * s)
        elif kind == "team":
            for x, r in ((.35, .1), (.65, .1), (.5, .12)):
                d.ellipse([w * (x - r * .8), w * .26, w * (x + r * .8), w * (.26 + r * 1.6)], fill=ic)
                d.pieslice([w * (x - r * 1.6), w * .52, w * (x + r * 1.6), w * .95], 180, 360, fill=ic)
        elif kind == "plate":
            d.ellipse([w * .2, w * .25, w * .8, w * .85], outline=ic, width=7 * s)
            d.ellipse([w * .35, w * .4, w * .65, w * .7], fill=(255, 255, 255, 120))
        elif kind == "sun":
            d.ellipse([w * .55, w * .18, w * .8, w * .43], fill=(255, 220, 120))
            d.polygon([(0, w), (w * .38, w * .45), (w * .7, w)], fill=(255, 255, 255, 170))
            d.polygon([(w * .4, w), (w * .7, w * .6), (w, w)], fill=(255, 255, 255, 110))
        out = Image.new("RGBA", (w, w), (0, 0, 0, 0))
        out.paste(d._image, (0, 0), m)
        d._image.paste(out)
    return sprite(size, size, fn)


PALS = [((255, 140, 90), (220, 60, 110)), ((40, 200, 160), (0, 123, 255)), ((255, 200, 80), (255, 120, 60)),
        ((120, 110, 255), (0, 209, 255)), ((255, 100, 140), (140, 60, 220))]
KINDS = ["door", "cup", "team", "plate", "sun"]


def listing_card(with_photos):
    def fn(d, s):
        w, h = 440 * s, 640 * s
        d.rounded_rectangle([0, 0, w - 1, h - 1], 36 * s, fill=CARD, outline=(40, 70, 105), width=3 * s)
        if not with_photos:
            d.rounded_rectangle([24 * s, 24 * s, w - 24 * s, 300 * s], 22 * s, fill=(35, 52, 72))
            cx, cy = w / 2, 162 * s
            d.rounded_rectangle([cx - 60 * s, cy - 45 * s, cx + 60 * s, cy + 45 * s], 12 * s, outline=GREY, width=6 * s)
            d.ellipse([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s], outline=GREY, width=6 * s)
            d.line([(cx - 75 * s, cy + 65 * s), (cx + 75 * s, cy - 65 * s)], fill=GREY, width=7 * s)
        for i, ww in enumerate((300, 220, 260)):
            d.rounded_rectangle([30 * s, (340 + i * 52) * s, (30 + ww) * s, (366 + i * 52) * s], 13 * s,
                                fill=(70, 95, 125) if not with_photos else (90, 130, 175))
        for k in range(5):
            x = (34 + k * 44) * s
            d.regular_polygon(((x + 16 * s, 532 * s), 17 * s), 5, fill=(255, 196, 0) if with_photos else (70, 85, 105))
        d.rounded_rectangle([30 * s, 572 * s, w - 30 * s, 616 * s], 22 * s, fill=BLUE if with_photos else (45, 62, 85))
    im = sprite(440, 640, fn)
    if with_photos:
        big = photo_tile(390, "sun", *PALS[1])
        im.alpha_composite(big.crop((0, 0, 390, 276)), (25, 24))
    return im


def phone_frame():
    def fn(d, s):
        w, h = 700 * s, 1060 * s
        d.rounded_rectangle([0, 0, w - 1, h - 1], 80 * s, fill=(8, 14, 24), outline=(60, 90, 130), width=6 * s)
        d.rounded_rectangle([24 * s, 24 * s, w - 24 * s, h - 24 * s], 60 * s, fill=(245, 247, 250))
        d.rounded_rectangle([w / 2 - 70 * s, 40 * s, w / 2 + 70 * s, 72 * s], 16 * s, fill=(8, 14, 24))
        d.text((64 * s, 110 * s), "Your Business", font=font(44 * s, 800), fill=(20, 30, 45))
        for k in range(5):
            d.regular_polygon(((80 * s + k * 38 * s, 192 * s), 15 * s), 5, fill=(255, 196, 0))
        d.text((280 * s, 175 * s), "Open now", font=font(28 * s, 700), fill=(30, 160, 90))
        d.text((64 * s, 240 * s), "Photos", font=font(32 * s, 700), fill=(80, 90, 105))
    return sprite(700, 1060, fn)


def check_sprite(size):
    def fn(d, s):
        w = size * s
        d.ellipse([0, 0, w - 1, w - 1], fill=CYAN)
        d.line([(w * .27, w * .52), (w * .44, w * .68), (w * .74, w * .34)], fill=NAVY, width=int(w * .11), joint="curve")
    return sprite(size, size, fn)


def item_card(kind, pal, label):
    im = Image.new("RGBA", (860, 220), (0, 0, 0, 0))
    bg = sprite(860, 220, lambda d, s: d.rounded_rectangle([0, 0, 860 * s - 1, 220 * s - 1], 40 * s, fill=CARD,
                                                            outline=(40, 70, 105), width=3 * s))
    im.alpha_composite(bg)
    im.alpha_composite(photo_tile(170, kind, *pal), (25, 25))
    t = text_img(label, 46, WHITE, 800)
    im.alpha_composite(t, (230, 110 - t.height // 2))
    im.alpha_composite(check_sprite(70), (760, 75))
    return im


def week_cell(n, filled):
    def fn(d, s):
        w, h = 190 * s, 250 * s
        d.rounded_rectangle([0, 0, w - 1, h - 1], 30 * s, fill=CARD, outline=(40, 70, 105), width=3 * s)
        d.rounded_rectangle([0, 0, w - 1, 64 * s], 30 * s, fill=BLUE)
        d.rectangle([0, 34 * s, w - 1, 64 * s], fill=BLUE)
        f = font(30 * s, 800)
        tw = d.textlength(f"WEEK {n}", font=f)
        d.text(((w - tw) / 2, 14 * s), f"WEEK {n}", font=f, fill=WHITE)
    im = sprite(190, 250, fn)
    if filled:
        im.alpha_composite(photo_tile(130, KINDS[(n + 1) % 5], *PALS[n % 5]), (30, 90))
    return im


def badge(txt, col, size=46):
    t = text_img(txt, size, WHITE if col != CYAN else NAVY, 800)
    w, h = t.width + 70, t.height + 36
    b = sprite(w, h, lambda d, s: d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], h * s // 2, fill=col))
    b.alpha_composite(t, (35, 18))
    return b


def arrow_icon(size):
    def fn(d, s):
        w = size * s
        d.rounded_rectangle([0, 0, w - 1, w - 1], w * .28, fill=BLUE)
        d.polygon([(w * .5, w * .16), (w * .84, w * .5), (w * .5, w * .84), (w * .16, w * .5)], fill=WHITE)
        d.line([(w * .4, w * .62), (w * .4, w * .5), (w * .6, w * .5)], fill=BLUE, width=int(w * .07))
        d.polygon([(w * .58, w * .42), (w * .68, w * .5), (w * .58, w * .58)], fill=BLUE)
    return sprite(size, size, fn)


# ------------------------------------------------------------------ pré-calcul
MAP = map_card()
PINS = [pin_sprite(90, c) for c in (BLUE, CYAN, BLUE, (255, 90, 90), CYAN)]
PIN_POS = [(540 + (x - 540) * 0.8, 980 + (y - 1060) * 0.8) for x, y in [(260, 900), (560, 760), (760, 1080), (420, 1180), (700, 640)]]
CARD_NO, CARD_YES = listing_card(False), listing_card(True)
PHONE = phone_frame()
TILES = [photo_tile(190, KINDS[i % 5], *PALS[(i * 2) % 5]) for i in range(10)]
ITEMS = [item_card("door", PALS[0], "Your front door"), item_card("cup", PALS[2], "Your best products"),
         item_card("team", PALS[1], "Your team, smiling")]
ARROW = arrow_icon(120)
FINAL_LOGO = logo(250)


def headline(fr, lines, t, t0, y=330, col=WHITE, hi=None):
    for i, ln in enumerate(lines):
        p = ease(prog(t, t0 + i * 0.12, 0.45))
        c = CYAN if hi == i else col
        paste(fr, text_img(ln, 78, c, 900), W / 2, y + i * 96 + (1 - p) * 40, alpha=p)


# ------------------------------------------------------------------ scènes
def scene1(fr, t):
    t0 = S[0]
    headline(fr, ["MORE CUSTOMERS", "FROM GOOGLE MAPS?"], t, t0 + 0.1, hi=1)
    p = ease(prog(t, t0, 0.6))
    paste(fr, MAP, W / 2, 980 + (1 - p) * 120, scale=0.72 + 0.08 * p, alpha=p)
    for i, (x, y) in enumerate(PIN_POS):
        q = prog(t, t0 + 0.6 + i * 0.28, 0.45)
        if q > 0:
            paste(fr, PINS[i], x, y - (1 - back(q)) * 160, scale=0.85, alpha=clamp(q * 3))


def scene2(fr, t):
    t0 = S[1]
    paste(fr, text_img("GOOGLE SAYS:", 52, CYAN, 800, 6), W / 2, 420, alpha=ease(prog(t, t0, 0.4)))
    tc = wt("forty") - 0.1
    q = ease(prog(t, tc, 0.9))
    n = int(round(42 * q))
    sc = 1 + 0.12 * math.exp(-max(0, t - tc - 0.9) * 6) * (t > tc + 0.9)
    paste(fr, text_img(f"+{n}%", 260, WHITE, 900), W / 2, 760, scale=sc, alpha=ease(prog(t, tc - 0.2, 0.3)))
    a = ease(prog(t, wt("more", 6.9) - 0.1, 0.4))
    paste(fr, ARROW, W / 2, 1010, scale=0.7 + 0.3 * back(a), alpha=a)
    paste(fr, text_img("more requests", 66, WHITE, 800), W / 2, 1140 + (1 - a) * 30, alpha=a)
    paste(fr, text_img("for directions", 66, CYAN, 800), W / 2, 1220 + (1 - a) * 30, alpha=a)
    paste(fr, text_img("for businesses WITH photos", 44, (200, 215, 235), 700), W / 2, 560, alpha=ease(prog(t, wt("businesses") , 0.5)))


def scene3(fr, t):
    t0 = S[2]
    headline(fr, ["JUST FROM", "PHOTOS."], t, wt("just", 10) - 0.15, y=330, hi=1)
    a = ease(prog(t, t0, 0.5)); b = ease(prog(t, t0 + 0.35, 0.5))
    paste(fr, CARD_NO, 290 - (1 - a) * 200, 900, alpha=a * 0.95)
    paste(fr, CARD_YES, 790 + (1 - b) * 200, 900, alpha=b)
    paste(fr, text_img("No photos", 44, GREY, 700), 290, 1260, alpha=a)
    paste(fr, text_img("With photos", 44, WHITE, 800), 790, 1260, alpha=b)
    c = prog(t, t0 + 0.8, 0.5)
    paste(fr, badge("+42%", CYAN, 64), 900, 590, scale=back(c), alpha=clamp(c * 3), rot=-8)


def scene4(fr, t):
    t0 = S[3]
    headline(fr, ["ADD 10+ REAL", "PHOTOS"], t, wt("open", 13) - 0.2, y=300, hi=1)
    p = ease(prog(t, t0, 0.6))
    ph = PHONE.copy()
    ta = wt("add", 15) - 0.3
    k = int(clamp((t - ta) / 1.6) * 10) if t > ta else 0
    for i in range(10):
        x, y = 64 + (i % 3) * 196, 300 + (i // 3) * 196
        if i < k:
            ph.alpha_composite(TILES[i].resize((182, 182), Image.LANCZOS), (x, y))
        elif i < 9:
            ImageDraw.Draw(ph).rounded_rectangle([x, y, x + 181, y + 181], 22, outline=(200, 208, 218), width=3)
    cnt = badge(f"{k}/10", BLUE if k < 10 else (30, 160, 90), 40)
    ph.alpha_composite(cnt, (700 - 40 - cnt.width, 228))
    paste(fr, ph, W / 2, 1000 + (1 - p) * 300, scale=0.78, alpha=p)
    if k >= 10:
        q = prog(t, ta + 1.65, 0.4)
        paste(fr, check_sprite(120), 820, 600, scale=back(q), alpha=clamp(q * 3))


def scene5(fr, t):
    t0 = S[4]
    headline(fr, ["WHAT TO SHOW"], t, t0, y=380)
    for i, w in enumerate(["door", "products", "team"]):
        q = prog(t, wt(w, 18.5) - 0.35, 0.45)
        if q > 0:
            paste(fr, ITEMS[i], W / 2 + (1 - ease(q)) * 500, 640 + i * 260, alpha=clamp(q * 2))


def scene6(fr, t):
    t0 = S[5]
    headline(fr, ["1 NEW PHOTO", "EVERY WEEK"], t, t0 + 0.1, y=330, hi=1)
    tw = wt("every", 25) - 0.3
    for i in range(4):
        filled = t > tw + i * 0.35
        q = prog(t, t0 + i * 0.1, 0.4)
        cell = week_cell(i + 1, filled)
        pop = 1 + 0.08 * math.exp(-max(0, t - tw - i * 0.35) * 8) * filled
        paste(fr, cell, 165 + i * 250, 860, scale=pop, alpha=ease(q))
    q = prog(t, wt("open", 27) - 0.1, 0.4)
    paste(fr, badge("OPEN", (30, 160, 90), 54), W / 2 - 170, 1170, scale=back(q), alpha=clamp(q * 3))
    q2 = prog(t, wt("active", 27.5) - 0.1, 0.4)
    paste(fr, badge("ACTIVE", BLUE, 54), W / 2 + 160, 1170, scale=back(q2), alpha=clamp(q2 * 3))


def scene7(fr, t):
    t0 = S[6]
    p = ease(prog(t, t0, 0.7))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste(fr, FINAL_LOGO, W / 2, 700 + (1 - p) * 60, scale=0.85 + 0.15 * p, alpha=p)
    paste(fr, text_img("MOTION", 92, WHITE, 800, 18), W / 2, 930, alpha=ease(prog(t, t0 + 0.2, 0.5)))
    paste(fr, text_img("DIGITAL STUDIO", 44, CYAN, 600, 14), W / 2, 1020, alpha=ease(prog(t, t0 + 0.3, 0.5)))
    q = prog(t, wt("follow", 29) - 0.05, 0.4)
    paste(fr, badge("Follow for more tips", BLUE, 50), W / 2, 1180, scale=back(q), alpha=clamp(q * 3))
    paste(fr, text_img("@motiondigital.studio", 40, GREY, 600), W / 2, 1290, alpha=ease(prog(t, t0 + 0.9, 0.5)))


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7]


# ------------------------------------------------------------------ sous-titres (2 à 3 mots)
def chunks():
    out, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w)
        nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        if len(cur) >= 3 or w["w"][-1] in ".,?!" or not nxt or nxt["s"] - w["e"] > 0.3:
            out.append(cur); cur = []
    return out
CHUNKS = chunks()


def captions(fr, t):
    for i, c in enumerate(CHUNKS):
        end = CHUNKS[i + 1][0]["s"] if i + 1 < len(CHUNKS) else DUR
        end = min(end, c[-1]["e"] + 0.6)
        if c[0]["s"] - 0.05 <= t < end:
            words = [w["w"].upper().strip(",") for w in c]
            sprs = [text_img(w, 64, CYAN if (w_["s"] <= t < (c[j + 1]["s"] if j + 1 < len(c) else end)) else WHITE, 900)
                    for j, (w, w_) in enumerate(zip(words, c))]
            total = sum(s.width for s in sprs) + 18 * (len(sprs) - 1)
            x = W / 2 - total / 2
            p = back(prog(t, c[0]["s"] - 0.05, 0.18))
            y = 1490
            bgw, bgh = total + 60, 112
            bgs = sprite(bgw, bgh, lambda d, s: d.rounded_rectangle([0, 0, bgw * s - 1, bgh * s - 1], 30 * s, fill=(0, 0, 0, 150)))
            paste(fr, bgs, W / 2, y, scale=0.9 + 0.1 * p)
            for s_ in sprs:
                paste(fr, s_, x + s_.width / 2, y, scale=0.9 + 0.1 * p)
                x += s_.width + 18
            return


# ------------------------------------------------------------------ rendu
def frame(t):
    fr = BG.copy()
    header(fr)
    k = max(i for i in range(7) if t >= S[i] - 0.001)
    # transition : la scène précédente glisse vers la gauche pendant 0,25 s
    tr = prog(t, S[k], 0.25)
    if k > 0 and tr < 1:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        SCENES[k - 1](layer, S[k] - 0.01)
        paste(fr, layer, W / 2 - ease(tr) * 300, H / 2, alpha=1 - tr)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    SCENES[k](layer, t)
    fr.alpha_composite(layer)
    captions(fr, t)
    return fr.convert("RGB")


def build_audio(path):
    n = int(DUR * fx.SR)
    bars = int(DUR / fx.BAR) + 2
    moods = ["calm"] * 2 + ["build"] * (bars - 4) + ["calm"] * 2
    pad, bass, kick, hat, arp = fx.build_music(moods, n + fx.SR * 4)
    mus = sum(l[:n] * fx.mix_curve(moods, n, i) for i, l in enumerate((pad, bass, kick, hat, arp)))
    mus = mus / (np.abs(mus).max() + 1e-9) * 0.13
    fade = np.ones(n); fl = int(1.5 * fx.SR); fade[-fl:] = np.linspace(1, 0, fl)
    mus *= fade
    sfx = np.zeros(n)
    def add(t, sig):
        i = int(max(0, t) * fx.SR); j = min(n, i + len(sig)); sfx[i:j] += sig[:j - i]
    for s in S[1:7]:
        add(s - 0.25, fx.whoosh(0.7))
    add(wt("forty") + 0.8, fx.impact(0.5))
    add(S[2] + 0.8, fx.pop(1))
    for w in ("door", "products", "team"):
        add(wt(w, 18.5) - 0.35, fx.pop(1))
    for i in range(4):
        add(wt("every", 25) - 0.3 + i * 0.35, fx.pop(0.8))
    add(wt("follow", 29), fx.pop(1))
    with wave.open(path, "w") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(fx.SR)
        wv.writeframes((np.clip(mus + sfx, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for t in map(float, sys.argv[2:]):
            frame(t).save(f"/home/claude/mds/prev_{t:05.1f}.png")
        sys.exit()
    build_audio("/home/claude/mds/bed.wav")
    nfr = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", VOICE + ".mp3", "-i", "/home/claude/mds/bed.wav",
                          "-filter_complex", "[1:a]volume=1.0[v];[2:a]volume=1.0[b];[v][b]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]",
                          "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart",
                          "/home/claude/mds/google-maps-photos.mp4"], stdin=subprocess.PIPE)
    for i in range(nfr):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0:
            print(i, "/", nfr, flush=True)
    p.stdin.close(); p.wait()
    print("ok")
