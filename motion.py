"""
Moteur de montage anime (version 2).

Chaque plan est dessine image par image (30 images/seconde) :
photos qui bougent, chiffres qui defilent, barres qui montent, cartes du monde,
textes qui apparaissent au moment ou la voix les dit, transitions, grain.
Musique et bruitages sont fabriques par le programme lui-meme (aucun droit d'auteur).

Usage : python motion.py <nom> [--offline] [--only 0-20] [--preview]
  --offline : sans internet (photos et carte remplacees), pour tester
  --only    : ne fabriquer que certains plans (ex. 0-20)
  --preview : petite resolution, pour tester vite
"""

import functools
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import urllib.parse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import audio_fx
import modern
import render as R

ROOT = Path(__file__).parent
VERT = "--vertical" in sys.argv          # Shorts fabriques directement en 9:16
W, H, FPS = (1080, 1920, 30) if VERT else (1920, 1080, 30)
# en vertical : on garde le haut (titre du Short) et le bas (sous-titres) libres
TOP_Y = 480 if VERT else 90
NAVY = np.array([11, 15, 26], np.float32) / 255
RED = (232, 36, 66)
YELLOW = (255, 204, 41)
WHITE = (255, 255, 255)
GREY = (196, 204, 220)
GLOWS = [(0.27, 0.07, 0.16), (0.08, 0.12, 0.27), (0.20, 0.06, 0.10)]
MAP_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
           "geojson/ne_50m_admin_0_countries.geojson")


# ================================================================ courbes d'animation

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def ease_out_expo(x):
    x = clamp(x)
    return 1.0 if x >= 0.985 else (1 - 2 ** (-10 * x)) / (1 - 2 ** -10)


def back_out(x, s=1.70158):
    x = clamp(x)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def prog(t, start, dur):
    return clamp((t - start) / max(dur, 1e-6))


# ================================================================ texte -> image

@functools.lru_cache(maxsize=256)
def text_sprite(text, font_path, size, color=WHITE, max_w=1600, align="center",
                line_gap=1.06, shadow=True):
    """Dessine un texte (plusieurs lignes possibles) et renvoie une image RGBA (numpy)."""
    f = ImageFont.truetype(font_path, size)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if max_w < 2500:
        max_w = min(max_w, W - 120)
    lines = []
    for para in text.split("\n"):
        lines += R.wrap(probe, para, f, max_w) or [""]
    boxes = [probe.textbbox((0, 0), ln, font=f) for ln in lines]
    lh = int(size * line_gap)
    wmax = max(b[2] - b[0] for b in boxes) if boxes else 1
    pad = 24
    img = Image.new("RGBA", (wmax + pad * 2, lh * len(lines) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (ln, b) in enumerate(zip(lines, boxes)):
        w = b[2] - b[0]
        x = pad + ((wmax - w) / 2 if align == "center" else 0) - b[0]
        y = pad + i * lh - b[1] + (lh - size) * 0.3
        if shadow:
            d.text((x + 3, y + 5), ln, font=f, fill=(0, 0, 0, 150))
        d.text((x, y), ln, font=f, fill=tuple(color) + (255,))
    return np.array(img)


def rich_color(text):
    """'*mot*' = mot en jaune. Renvoie la couleur de la ligne."""
    if text.startswith("*") and text.endswith("*"):
        return text.strip("*"), YELLOW
    if text.startswith("!") and text.endswith("!"):
        return text.strip("!"), RED
    return text, WHITE


# ================================================================ collage d'images

def blit(frame, sprite, cx, cy, scale=1.0, alpha=1.0):
    """Colle une image RGBA (numpy uint8) centree en (cx, cy) sur l'image en cours (float 0-1)."""
    if alpha <= 0.002 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.002:
        h, w = sprite.shape[:2]
        sprite = cv2.resize(sprite, (max(1, int(w * scale)), max(1, int(h * scale))),
                            interpolation=cv2.INTER_LINEAR)
    h, w = sprite.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(frame.shape[1], x0 + w), min(frame.shape[0], y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    sp = sprite[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0].astype(np.float32) / 255
    a = sp[..., 3:4] * alpha
    roi = frame[fy0:fy1, fx0:fx1]
    roi *= (1 - a)
    roi += sp[..., :3] * a


def rect(frame, x0, y0, x1, y1, color, alpha=1.0):
    x0, y0 = int(max(0, x0)), int(max(0, y0))
    x1, y1 = int(min(frame.shape[1], x1)), int(min(frame.shape[0], y1))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    c = np.array(color, np.float32)[:3] / 255
    roi = frame[y0:y1, x0:x1]
    roi *= (1 - alpha)
    roi += c * alpha


# ================================================================ fonds

@functools.lru_cache(maxsize=4)
def _bg_base(seed):
    rnd = random.Random(seed)
    big = np.zeros((int(H * 1.3), int(W * 1.3), 3), np.float32)
    big[:] = NAVY
    glow = np.zeros_like(big)
    for _ in range(3):
        cx, cy = rnd.uniform(0.1, 0.9) * big.shape[1], rnd.uniform(0.1, 0.9) * big.shape[0]
        col = rnd.choice(GLOWS)
        cv2.circle(glow, (int(cx), int(cy)), rnd.randint(380, 620), col, -1)
    small = cv2.resize(glow, (glow.shape[1] // 8, glow.shape[0] // 8), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 21), (glow.shape[1], glow.shape[0]))
    return np.clip(big + glow, 0, 1)


def dark_bg(t, seed=0):
    base = _bg_base(seed % 4)
    dx = 0.15 * W * (0.5 + 0.5 * math.sin(t * 0.25 + seed))
    dy = 0.15 * H * (0.5 + 0.5 * math.cos(t * 0.2 + seed))
    M = np.float32([[1, 0, -dx], [0, 1, -dy]])
    frame = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR)
    # poussieres qui flottent
    rnd = random.Random(seed * 31 + 7)
    for _ in range(26):
        x = (rnd.uniform(0, W) + t * rnd.uniform(-12, 12)) % W
        y = (rnd.uniform(0, H) - t * rnd.uniform(6, 22)) % H
        r = rnd.choice([1, 1, 2, 2, 3])
        a = rnd.uniform(0.08, 0.25)
        cv2.circle(frame, (int(x), int(y)), r, (a, a, a + 0.03), -1, cv2.LINE_AA)
    return frame


@functools.lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = 1 - 0.38 * np.clip(d - 0.45, 0, 1) ** 1.4
    return v[..., None]


@functools.lru_cache(maxsize=1)
def grain_frames():
    rnd = np.random.default_rng(3)
    return [rnd.normal(0, 0.012, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]


def tint(frame, col, amount=0.16):
    """Teinte de chapitre : une couleur par partie de l'histoire."""
    if not col:
        return frame
    c = np.array(col, np.float32)[:3] / 255
    lum = frame.mean(axis=2, keepdims=True)
    frame *= (1 - amount)
    frame += (c * (0.35 + lum)) * amount
    return frame


@functools.lru_cache(maxsize=1)
def watermark():
    """Logo de la chaine (lettres seules, fond transparent), pret a poser en bas a droite."""
    path = Path(__file__).parent / "assets" / "logo.png"
    if not path.exists():
        return None
    lg = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if lg is None or lg.shape[2] != 4:
        return None
    h = 118
    lg = cv2.resize(lg, (int(lg.shape[1] * h / lg.shape[0]), h), interpolation=cv2.INTER_AREA)
    rgb = lg[..., 2::-1].astype(np.float32) / 255
    a = lg[..., 3:4].astype(np.float32) / 255 * 0.82
    shadow = cv2.GaussianBlur(a, (0, 0), 4)[..., None] * 0.55
    return rgb, a, shadow


def finish(frame, i):
    # (pas de grain : il rend les fichiers video enormes)
    frame *= vignette()
    wm = watermark()
    if wm is not None:
        rgb, a, shadow = wm
        h, w = a.shape[:2]
        x, y = (W - w - 40, H - h - 44) if not VERT else (44, 1250)
        zone = frame[y + 3:y + 3 + h, x + 3:x + 3 + w]
        zone *= 1 - shadow
        zone = frame[y:y + h, x:x + w]
        zone[:] = zone * (1 - a) + rgb * a
    return np.clip(frame, 0, 1)


# ================================================================ photos

class Photo:
    """Une photo prete a bouger (zoom / panoramique doux)."""

    def __init__(self, path, blur=False):
        if path and Path(path).exists():
            img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        else:
            img = None
        if img is None:
            img = (np.ones((1350, 2400, 3), np.uint8) * np.array([60, 45, 40], np.uint8))
        img = img[..., ::-1]  # BGR -> RGB
        img = np.array(R.cover(Image.fromarray(img), 2400, 1350)).astype(np.float32) / 255
        # petite mise en couleur "documentaire"
        img = np.clip((img - 0.5) * 1.08 + 0.5, 0, 1)
        gray = img.mean(axis=2, keepdims=True)
        img = np.clip(gray + (img - gray) * 0.92, 0, 1)
        if blur:
            img = cv2.GaussianBlur(cv2.resize(img, (960, 540)), (0, 0), 14)
            img = cv2.resize(img, (2400, 1350)) * 0.45
        self.img = img

    def view(self, zoom, fx, fy, out_w=None, out_h=None, arr=None):
        """zoom >= 1 ; fx, fy = centre du cadrage (0-1) dans la photo."""
        out_w, out_h = out_w or W, out_h or H
        src = self.img if arr is None else arr
        sh, sw = self.img.shape[:2]
        scale = max(out_w / sw, out_h / sh) * zoom
        vw, vh = out_w / scale, out_h / scale
        cx = clamp(fx * sw, vw / 2, sw - vw / 2)
        cy = clamp(fy * sh, vh / 2, sh - vh / 2)
        M = np.float32([[scale, 0, out_w / 2 - scale * cx], [0, scale, out_h / 2 - scale * cy]])
        return cv2.warpAffine(src, M, (out_w, out_h), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REFLECT)


MOVES = {
    "in": ((1.0, 0.5, 0.5), (1.16, 0.5, 0.5)),
    "out": ((1.18, 0.5, 0.5), (1.0, 0.5, 0.5)),
    "left": ((1.14, 0.7, 0.5), (1.14, 0.3, 0.5)),
    "right": ((1.14, 0.3, 0.5), (1.14, 0.7, 0.5)),
    "up": ((1.14, 0.5, 0.7), (1.14, 0.5, 0.3)),
    "down": ((1.14, 0.5, 0.3), (1.14, 0.5, 0.7)),
    "push": ((1.0, 0.5, 0.5), (1.3, 0.5, 0.45)),
}


def kenburns(photo, move, p):
    (z0, x0, y0), (z1, x1, y1) = MOVES.get(move, MOVES["in"])
    e = ease_in_out(p) * 0.85 + p * 0.15
    return photo.view(z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e)


# ================================================================ elements reutilisables

def draw_label(frame, text, t, start=0.15):
    p = ease_out(prog(t, start, 0.35))
    if p <= 0:
        return
    spr = text_sprite(text.upper(), R.FONT_BOLD, 52, WHITE, shadow=False)
    h, w = spr.shape[:2]
    if VERT and w > W - 60:
        spr = text_sprite(text.upper(), R.FONT_BOLD, 40, WHITE, shadow=False)
        h, w = spr.shape[:2]
    x = -w + (90 + w) * p
    rect(frame, x - 6, TOP_Y, x + w - 18, TOP_Y + h - 10, RED, 1.0)
    blit(frame, spr, x + w / 2 - 12, TOP_Y + h / 2 - 5)


def draw_big(frame, big, sub, t, start, color=None, style="band"):
    p = prog(t, start, 0.45)
    if p <= 0:
        return
    text, col = rich_color(big)
    col = color or (YELLOW if R.number_like(text) else col)
    if VERT and style != "stamp":
        style = "band"
    if style == "side":     # panneau sombre a gauche, texte aligne a gauche
        rect(frame, 0, 0, W * 0.5 * ease_out(p) + 1, H, (5, 8, 16), 0.72)
        spr = text_sprite(text, R.FONT_ANTON, 150 if len(text) < 14 else 112, col, max_w=820, align="left")
        y = H / 2 - (40 if sub else 0)
        blit(frame, spr, 110 + spr.shape[1] / 2 - 60 * (1 - ease_out(p)), y, alpha=ease_out(p * 1.4))
        rect(frame, 110 - 24, y - spr.shape[0] / 2 + 30, 110 - 14, y + spr.shape[0] / 2 - 30, RED, ease_out(p))
        if sub:
            ps = ease_out(prog(t, start + 0.25, 0.4))
            ss = text_sprite(sub, R.FONT_SEMI, 50, (230, 234, 242), max_w=760, align="left")
            blit(frame, ss, 110 + ss.shape[1] / 2, y + spr.shape[0] / 2 + ss.shape[0] / 2 - 20, alpha=ps)
        return
    if style == "lower":    # bandeau en bas, facon reportage
        spr = text_sprite(text, R.FONT_ANTON, 120 if len(text) < 18 else 92, col, max_w=1500, align="left")
        y = H - 120 - spr.shape[0] / 2 - (40 if sub else 0)
        x1 = 90 + spr.shape[1] + 20
        rect(frame, 0, y - spr.shape[0] / 2 + 6, x1 * ease_out(p), y + spr.shape[0] / 2 - 6 + (64 if sub else 0),
             (5, 8, 16), 0.8)
        rect(frame, 0, y - spr.shape[0] / 2 + 6, 14, y + spr.shape[0] / 2 - 6 + (64 if sub else 0), RED, ease_out(p))
        blit(frame, spr, 90 + spr.shape[1] / 2, y + 30 * (1 - ease_out(p)), alpha=ease_out(p * 1.5))
        if sub:
            ps = ease_out(prog(t, start + 0.2, 0.35))
            ss = text_sprite(sub, R.FONT_SEMI, 44, (230, 234, 242), max_w=1400, align="left")
            blit(frame, ss, 96 + ss.shape[1] / 2, y + spr.shape[0] / 2 + 10, alpha=ps)
        return
    if style == "stamp":    # tampon rouge penche
        spr = text_sprite(text.upper(), R.FONT_ANTON, 150 if VERT else 240, RED, shadow=False, max_w=1700)
        pad = 40
        card = np.zeros((spr.shape[0] + pad, spr.shape[1] + pad * 2, 4), np.uint8)
        cv2.rectangle(card, (8, 8), (card.shape[1] - 9, card.shape[0] - 9), (232, 36, 66, 255), 12)
        card[pad // 2:pad // 2 + spr.shape[0], pad:pad + spr.shape[1]] = np.maximum(
            card[pad // 2:pad // 2 + spr.shape[0], pad:pad + spr.shape[1]], spr)
        M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), 8, 1.0)
        card = cv2.warpAffine(card, M, (card.shape[1], card.shape[0]))
        pb = prog(t, start, 0.22)
        blit(frame, card, W / 2, H / 2, scale=1.8 - 0.8 * ease_out(pb), alpha=min(1, pb * 2) * 0.95)
        return
    if VERT:
        spr = text_sprite(text, R.FONT_ANTON, 130 if len(text) < 12 else 104, col, max_w=W - 120)
    else:
        spr = text_sprite(text, R.FONT_ANTON, 190 if len(text) < 16 else 140, col, max_w=1600)
    sh = spr.shape[0]
    sub_spr = text_sprite(sub, R.FONT_SEMI, 54, (230, 234, 242), max_w=1400) if sub else None
    total = sh + (sub_spr.shape[0] if sub_spr is not None else 0)
    top = (H - total) / 2
    rect(frame, 0, top - 40, W, top + total + 40, (5, 8, 16), 0.62 * ease_out(p))
    blit(frame, spr, W / 2, top + sh / 2, scale=0.75 + 0.25 * back_out(p), alpha=ease_out(p * 1.6))
    if sub_spr is not None:
        ps = prog(t, start + 0.25, 0.4)
        blit(frame, sub_spr, W / 2, top + sh + sub_spr.shape[0] / 2 - 10 + 20 * (1 - ease_out(ps)),
             alpha=ease_out(ps))


def big_style(spec):
    """Style du texte sur image : choisi dans la scene, sinon on alterne pour ne jamais se repeter."""
    if spec.get("style"):
        return spec["style"]
    return ["band", "side", "lower", "side", "lower"][spec.get("_i", 0) % 5]


def draw_source(frame, src, t):
    if not src:
        return
    s = text_sprite("Source: " + src, R.FONT_SEMI, 30, (200, 206, 220), shadow=True)
    blit(frame, s, 90 + s.shape[1] / 2, (1330 if VERT else H - 80), alpha=0.85 * ease_out(prog(t, 0.3, 0.4)))


def punch(frame, t, strength=1.0):
    """Petit flash + zoom au debut d'un plan (donne de l'energie aux coupes)."""
    if t > 0.2 or strength <= 0:
        return frame
    p = ease_out(t / 0.2)
    z = 1 + 0.07 * (1 - p) * strength
    if z > 1.001:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        frame = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    frame += 0.18 * (1 - p) * strength
    return frame


# ================================================================ les modeles de plans

class Shot:
    def __init__(self, spec, dur, cues, assets):
        self.s, self.dur, self.cues, self.assets = spec, dur, cues, assets
        self.seed = spec.get("_i", 0)
        self.setup()

    def cue(self, name, default=0.0):
        return self.cues.get(name, default)

    def setup(self):
        pass

    def bg(self, t):
        src = self.assets.get("bg") or (None if self.s.get("dark") else self.assets.get("ctx"))
        if src:
            if not hasattr(self, "_bgp"):
                self._bgp = Photo(src, blur=True)
            f = kenburns(self._bgp, ["in", "left", "right", "out"][self.seed % 4], t / max(self.dur, 0.1))
        else:
            f = dark_bg(t + self.seed * 3.1, self.seed)
        return tint(f, self.s.get("_tint"))


def load_depth(path):
    """Carte de profondeur (0 = loin, 1 = pres) calculee par depth.py, alignee sur Photo (2400x1350)."""
    try:
        d = np.load(path).astype(np.float32)
        if d.shape != (1350, 2400):
            d = cv2.resize(d, (2400, 1350))
        return cv2.GaussianBlur(d, (0, 0), 3)
    except Exception:
        return None


class ImgShot(Shot):
    def setup(self):
        self.photo = Photo(self.assets.get("img"))
        self.move = self.s.get("move") or ["in", "left", "out", "right", "up", "push"][self.seed % 6]
        self.depth = load_depth(self.assets["depth"]) if self.assets.get("depth") else None
        self._grid = None

    def parallax(self, p):
        """Effet 3D : le premier plan glisse plus que le fond, comme une vraie camera qui bouge."""
        (z0, x0, y0), (z1, x1, y1) = MOVES.get(self.move, MOVES["in"])
        e = ease_in_out(p) * 0.85 + p * 0.15
        z, fx, fy = z0 + (z1 - z0) * e, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
        img = self.photo.view(z * 1.04, fx, fy)
        dep = self.photo.view(z * 1.04, fx, fy, arr=self.depth)
        if self._grid is None:
            self._grid = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        gx, gy = self._grid
        amp = 0.022 * W
        # deplacement lateral (ou vertical) selon le mouvement, plus un leger "travelling avant" sur le premier plan
        dirx = {"left": -1, "right": 1}.get(self.move, 0.6)
        diry = {"up": -1, "down": 1}.get(self.move, 0.0)
        k = (e - 0.5) * 2
        d = dep - 0.45
        mx = gx - d * amp * dirx * k
        my = gy - d * amp * 0.6 * (diry * k - 0.3 * e)
        zoom = 1 + d * 0.035 * e   # le premier plan grossit un peu plus que le fond
        mx = W / 2 + (mx - W / 2) / zoom
        my = H / 2 + (my - H / 2) / zoom
        return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def frame(self, t):
        if self.depth is not None:
            f = self.parallax(t / max(self.dur, 0.1))
        else:
            f = kenburns(self.photo, self.move, t / max(self.dur, 0.1))
        if self.s.get("dim"):
            f *= 1 - self.s["dim"]
        if self.s.get("label"):
            draw_label(f, self.s["label"], t, self.cue("label", 0.15))
        if self.s.get("tag"):
            draw_tag(f, self.s["tag"], t, self.cue("tag", 0.35))
        if self.s.get("big"):
            draw_big(f, self.s["big"], self.s.get("sub"), t, self.cue("big", 0.25), style=big_style(self.s))
        if self.s.get("x"):
            px = back_out(prog(t, self.cue("x", 0.3), 0.3))
            if px > 0:
                spr = text_sprite("✕", R.FONT_BOLD, 420, RED, shadow=True)
                blit(f, spr, W / 2, H / 2, scale=0.6 + 0.4 * px, alpha=min(1, px * 1.5) * 0.9)
        return f


class SplitShot(Shot):
    def setup(self):
        self.photos = [Photo(self.assets.get("img0")), Photo(self.assets.get("img1"))]

    def frame(self, t):
        if VERT:
            return self.frame_v(t)
        f = self.photos[0].view(1.1, 0.5, 0.5) * 0.35
        half = W // 2
        for k, ph in enumerate(self.photos):
            p = ease_out(prog(t, 0.0 + 0.06 * k, 0.28))
            view = ph.view(1.08 + 0.08 * t / max(self.dur, 0.1), 0.5, 0.5, half, H)
            off = int((1 - p) * half * (-1 if k == 0 else 1))
            x0 = k * half + off
            xs0, xs1 = max(0, x0), min(W, x0 + half)
            if xs1 > xs0:
                f[:, xs0:xs1] = view[:, xs0 - x0:xs1 - x0]
            lab = (self.s.get("labels") or [None, None])[k]
            if lab:
                pl = ease_out(prog(t, 0.35 + 0.15 * k, 0.3))
                spr = text_sprite(lab.upper(), R.FONT_ANTON, 96, WHITE)
                blit(f, spr, k * half + half / 2, H - 170 + 40 * (1 - pl), alpha=pl)
        rect(f, half - 4, 0, half + 4, H, (255, 255, 255), 0.9)
        return f

    def frame_v(self, t):
        f = np.zeros((H, W, 3), np.float32)
        half = H // 2
        for k, ph in enumerate(self.photos):
            p = ease_out(prog(t, 0.06 * k, 0.28))
            view = ph.view(1.08 + 0.08 * t / max(self.dur, 0.1), 0.5, 0.5, W, half)
            off = int((1 - p) * W * (-1 if k == 0 else 1))
            xs0, xs1 = max(0, off), min(W, off + W)
            if xs1 > xs0:
                f[k * half:(k + 1) * half, xs0:xs1] = view[:, xs0 - off:xs1 - off]
            lab = (self.s.get("labels") or [None, None])[k]
            if lab:
                pl = ease_out(prog(t, 0.35 + 0.15 * k, 0.3))
                spr = text_sprite(lab.upper(), R.FONT_ANTON, 96, WHITE)
                blit(f, spr, W / 2, k * half + half / 2 + 40 * (1 - pl), alpha=pl)
        rect(f, 0, half - 4, W, half + 4, (255, 255, 255), 0.9)
        return f


def fmt_number(v, spec):
    pre, suf = spec.get("prefix", ""), spec.get("suffix", "")
    dec = spec.get("dec", 0)
    if spec.get("short"):
        return f"{pre}{v:,.{dec}f}{suf}"
    return f"{pre}{v:,.{dec}f}{suf}"


class CountShot(Shot):
    def frame(self, t):
        f = self.bg(t)
        c = self.s["count"]
        land = self.cue("count", 0.2) + 0.35                 # le chiffre final tombe quand la voix le dit
        start = min(0.1, land)                                # mais il defile des la premiere image
        length = min(max(c.get("time", 1.8), land - start), max(0.3, self.dur * 0.85 - start))
        p = ease_out_expo(prog(t, start, length))
        v = c.get("from", 0) + (c["to"] - c.get("from", 0)) * p
        txt = fmt_number(v, c)
        col = tuple(c.get("color", YELLOW if c["to"] >= c.get("from", 0) else RED))
        size = c.get("size", 200 if len(txt) < 10 else 150 if len(txt) < 15 else 120)
        spr = text_sprite.__wrapped__(txt, R.FONT_ANTON, size, col, max_w=1800)  # chiffre qui change : pas de cache
        bump = 1 + 0.06 * math.exp(-max(0, t - start - length) * 9) if t > start + length else 1
        appear = ease_out(prog(t, 0.0, 0.15))
        blit(f, spr, W / 2, H / 2 - 10, scale=bump, alpha=appear)
        if self.s.get("kicker"):
            pk = ease_out(prog(t, 0.05, 0.3))
            k = text_sprite(self.s["kicker"].upper(), R.FONT_BOLD, 62, WHITE, shadow=False)
            rect(f, W / 2 - k.shape[1] / 2 + 6, H / 2 - size * 0.75 - 70 - 10 * (1 - pk),
                 W / 2 + k.shape[1] / 2 - 6, H / 2 - size * 0.75 - 70 + k.shape[0] - 24 - 10 * (1 - pk), RED, pk)
            blit(f, k, W / 2, H / 2 - size * 0.75 - 70 + k.shape[0] / 2 - 12 - 10 * (1 - pk), alpha=pk)
        if self.s.get("sub"):
            ps = ease_out(prog(t, start + length * 0.6, 0.4))
            s = text_sprite(self.s["sub"], R.FONT_SEMI, 56, GREY, max_w=1400)
            blit(f, s, W / 2, H / 2 + size * 0.62 + 30 + 20 * (1 - ps), alpha=ps)
        draw_source(f, self.s.get("source"), t)
        return f


class TitleShot(Shot):
    """Carte de chapitre : bande de couleur qui balaie, grand numero, titre qui tombe mot par mot."""

    def frame(self, t):
        f = self.bg(t)
        f *= 0.8
        title = self.s["title"]
        col = tuple(self.s.get("_tint") or RED)
        kicker = self.s.get("kicker") or ""
        m = re.match(r"chapter\s*(\d+)", kicker.lower())
        # 1) bande qui traverse l'ecran
        pw = ease_in_out(prog(t, 0.0, 0.45))
        pw2 = ease_in_out(prog(t, 0.18, 0.45))
        x0, x1 = W * pw2, W * pw
        rect(f, x0, 0, x1, H, col, 0.95)
        size = self.s.get("size", 190)
        words = title.split()
        if VERT:
            size = min(size, 150)
        sprites = [text_sprite(w, R.FONT_ANTON, size, WHITE, shadow=True) for w in words]
        gap = int(size * 0.2)
        total = sum(sp.shape[1] for sp in sprites) + gap * (len(sprites) - 1)
        if VERT:   # le titre passe sur plusieurs lignes au lieu de rapetisser
            rows, cur, cw = [], [], 0
            for k, sp in enumerate(sprites):
                if cur and cw + gap + sp.shape[1] > W - 140:
                    rows.append(cur)
                    cur, cw = [], 0
                cur.append(k)
                cw += (gap if len(cur) > 1 else 0) + sp.shape[1]
            rows.append(cur)
            widest = max(sum(sprites[k].shape[1] for k in r) + gap * (len(r) - 1) for r in rows)
            if widest > W - 100:
                sc = (W - 100) / widest
                sprites = [text_sprite(w, R.FONT_ANTON, int(size * sc), WHITE, shadow=True) for w in words]
        else:
            if total > W - 220:
                sc = (W - 220) / total
                sprites = [text_sprite(w, R.FONT_ANTON, int(size * sc), WHITE, shadow=True) for w in words]
                total = sum(sp.shape[1] for sp in sprites) + gap * (len(sprites) - 1)
            rows = [list(range(len(sprites)))]
        th = sprites[0].shape[0]
        lh = th - int(size * 0.25)
        cy = H / 2 + (40 if kicker else 0) - lh * (len(rows) - 1) / 2
        # 2) petit texte au-dessus (numero de chapitre ou annee), bien separe du titre
        if kicker:
            pk = ease_out(prog(t, 0.3, 0.4))
            label = f"CHAPTER {int(m.group(1)):02d}" if m else kicker.upper()
            k = text_sprite(label, R.FONT_BOLD, 58, WHITE, shadow=False)
            ky = cy - th / 2 - k.shape[0] / 2 - 18
            rect(f, W / 2 - k.shape[1] / 2 + 4, ky - k.shape[0] / 2 + 18, W / 2 + k.shape[1] / 2 - 4,
                 ky + k.shape[0] / 2 - 14, col, pk)
            blit(f, k, W / 2, ky + 14 * (1 - pk), alpha=pk)
        # 3) le titre tombe mot par mot avec un rebond
        for r, row in enumerate(rows):
            total = sum(sprites[k].shape[1] for k in row) + gap * (len(row) - 1)
            x = W / 2 - total / 2
            for k in row:
                sp = sprites[k]
                p = prog(t, 0.38 + 0.1 * k, 0.4)
                blit(f, sp, x + sp.shape[1] / 2, cy + r * lh - 90 * (1 - ease_out(p)),
                     scale=1.25 - 0.25 * back_out(p), alpha=ease_out(p * 1.6))
                x += sp.shape[1] + gap
        cy += lh * (len(rows) - 1)
        if self.s.get("glow"):
            pg = prog(t, 0.6, 0.9)
            if 0 < pg < 1:
                g = cv2.GaussianBlur(f, (0, 0), 18)
                f += g * 0.6 * math.sin(math.pi * pg)
        pl = ease_in_out(prog(t, 0.7, 0.5))
        rect(f, W / 2 - total / 2 * pl, cy + th / 2 - 6, W / 2 + total / 2 * pl, cy + th / 2 + 4, col, 1)
        z = 1 + 0.05 * t / max(self.dur, 0.1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        return np.clip(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), 0, 1)


class WordsShot(Shot):
    """Le texte apparait mot par mot, au moment exact ou la voix le dit. Le mot cle tape en jaune."""

    def word_times(self, tokens, st):
        voice = self.cues.get("_w") or []
        out, j, prev = [], 0, st
        while j < len(voice) and voice[j][1] < st - 0.2:
            j += 1
        for tok in tokens:
            n = norm(tok)
            hit = None
            for jj in range(j, min(len(voice), j + 6)):
                if n and voice[jj][0] == n and voice[jj][1] < st + 6:
                    hit = jj
                    break
            if hit is not None:
                prev = max(prev, voice[hit][1] - 0.04)
                j = hit + 1
            else:
                prev = prev + (0.0 if not out else 0.12)
            out.append(prev)
        return out

    def frame(self, t):
        f = self.bg(t)
        lines = self.s["words"]
        size = self.s.get("size", 120)
        rows = []
        for k, ln in enumerate(lines):
            text, col = rich_color(ln["text"] if isinstance(ln, dict) else ln)
            toks = text.split()
            sz = size
            while True:
                sps = [text_sprite(w, R.FONT_ANTON, sz, col, max_w=3000) for w in toks]
                gap = int(sz * 0.22) - 48
                wid = sum(sp.shape[1] for sp in sps) + gap * (len(sps) - 1)
                if wid <= (W - 200 if VERT else 1720) or sz < 60:
                    break
                sz = int(sz * 0.9)
            st = self.cue(f"w{k}", 0.15 + 0.5 * k)
            rows.append((sps, gap, wid, col, self.word_times(toks, st)))
        lh = [r[0][0].shape[0] - 30 for r in rows]
        total = sum(lh)
        y = H / 2 - total / 2
        ghost = rows and rows[0][4][0] > 0.45   # premier mot dit tard : la ligne attend en transparence
        alt = self.s.get("_alt")
        if alt:
            rect(f, 0, 0, W, H, (5, 8, 16), 0.25)
            rect(f, 150 - 90 * VERT, y - 10, 162 - 90 * VERT, y + total + 10, RED, ease_out(prog(t, 0, 0.3)))
        for r, ((sps, gap, wid, col, times), h) in enumerate(zip(rows, lh)):
            x = (190 - 90 * VERT) if alt else W / 2 - wid / 2
            key = col != WHITE
            for sp, tw in zip(sps, times):
                p = prog(t, tw, 0.2 if not key else 0.26)
                if p <= 0 and ghost and r == 0:
                    blit(f, sp, x + sp.shape[1] / 2, y + h / 2, alpha=0.28 * ease_out(prog(t, 0, 0.25)))
                if p > 0:
                    sc = (1.0 + 0.35 * (1 - back_out(p))) if key else (0.92 + 0.08 * ease_out(p))
                    blit(f, sp, x + sp.shape[1] / 2, y + h / 2 + (0 if key else 26 * (1 - ease_out(p))),
                         scale=sc, alpha=ease_out(min(1, p * 1.8)))
                x += sp.shape[1] + gap
            y += h
        return f


class BarsShot(Shot):
    def frame_v(self, t):
        """Vertical : le nom au-dessus de chaque barre, la barre sur toute la largeur."""
        f = self.bg(t)
        f *= 0.8
        bars = self.s["bars"]
        n = len(bars)
        row = 230
        top = H / 2 - row * n / 2 + 40
        pt = ease_out(prog(t, 0.05, 0.4))
        title = text_sprite(self.s.get("title", "").upper(), R.FONT_BOLD, 54, WHITE, max_w=W - 160)
        blit(f, title, W / 2, top - 130, alpha=pt)
        if self.s.get("note"):
            nt = text_sprite(self.s["note"], R.FONT_SEMI, 34, (160, 170, 190), shadow=False)
            blit(f, nt, W / 2, top - 70, alpha=pt)
        vmax = max(b["value"] for b in bars)
        vals = [text_sprite(b.get("text", str(b["value"])), R.FONT_ANTON, 86, WHITE) for b in bars]
        vw = max(v.shape[1] for v in vals)
        left, right = 80, W - 80 - vw - 10
        y = top
        for k, b in enumerate(bars):
            st = self.cue(f"b{k}", 0.35 + 0.35 * k)
            p = ease_out(prog(t, st, 0.8))
            lab = text_sprite(b["label"], R.FONT_SEMI, 50, GREY, max_w=W - 160, align="left")
            blit(f, lab, left + lab.shape[1] / 2 - 20, y + 30, alpha=ease_out(prog(t, st - 0.1, 0.3)))
            bw = max(10, (right - left) * b["value"] / vmax) * p
            col = RED if b.get("highlight") else (96, 108, 138)
            rect(f, left, y + 80, left + bw, y + 175, col, 1)
            if p > 0.05:
                txt, cnum = b.get("text", str(b["value"])), b.get("count")
                if cnum is not None:
                    txt = re.sub(r"[\d,.]+", lambda m: f"{cnum * p:,.0f}", txt, count=1)
                v = text_sprite.__wrapped__(txt, R.FONT_ANTON, 86, YELLOW if b.get("highlight") else WHITE)
                blit(f, v, left + bw + 20 + v.shape[1] / 2, y + 125, alpha=clamp(p * 2))
            y += row
        return f

    def frame(self, t):
        if VERT:
            return self.frame_v(t)
        f = self.bg(t)
        bars = self.s["bars"]
        title = text_sprite(self.s.get("title", "").upper(), R.FONT_BOLD, 58, WHITE, align="left", max_w=1600)
        pt = ease_out(prog(t, 0.05, 0.4))
        blit(f, title, 160 + title.shape[1] / 2, 170, alpha=pt)
        if self.s.get("note"):
            n = text_sprite(self.s["note"], R.FONT_SEMI, 34, (140, 150, 170), shadow=False)
            blit(f, n, 160 + n.shape[1] / 2, 240, alpha=pt)
        fl, fv = 52, 92
        labels = [text_sprite(b["label"], R.FONT_SEMI, fl, GREY, shadow=False) for b in bars]
        lw = max(l.shape[1] for l in labels)
        vmax = max(b["value"] for b in bars)
        vals = [text_sprite(b.get("text", str(b["value"])), R.FONT_ANTON, fv, WHITE) for b in bars]
        vw = max(v.shape[1] for v in vals)
        left, right = 160 + lw + 20, W - 160 - vw
        row = min(190, 600 / len(bars))
        y = 330 + (600 - row * len(bars)) / 2
        for k, b in enumerate(bars):
            st = self.cue(f"b{k}", 0.35 + 0.35 * k)
            p = ease_out(prog(t, st, 0.8))
            blit(f, labels[k], left - 24 - labels[k].shape[1] / 2, y + row / 2, alpha=ease_out(prog(t, st - 0.1, 0.3)))
            bw = max(10, (right - left) * b["value"] / vmax) * p
            col = RED if b.get("highlight") else (96, 108, 138)
            rect(f, left, y + 22, left + bw, y + row - 30, col, 1)
            if p > 0.05:
                txt, cnum = b.get("text", str(b["value"])), b.get("count")
                if cnum is not None:  # le chiffre defile avec la barre
                    txt = re.sub(r"[\d,.]+", lambda m: f"{cnum * p:,.0f}", txt, count=1)
                v = text_sprite.__wrapped__(txt, R.FONT_ANTON, fv, YELLOW if b.get("highlight") else WHITE)
                blit(f, v, left + bw + 24 + v.shape[1] / 2, y + row / 2 - 6, alpha=clamp(p * 2))
            y += row
        return f


class ColsShot(Shot):
    def frame_v(self, t):
        """Vertical : les colonnes deviennent des lignes empilees."""
        f = self.bg(t)
        f *= 0.85
        cols = self.s["cols"]
        n = len(cols)
        rh = min(330, 900 / n)
        top = H / 2 - rh * n / 2 + 30
        if self.s.get("title"):
            tt = text_sprite(self.s["title"].upper(), R.FONT_BOLD, 50, GREY, max_w=W - 160)
            blit(f, tt, W / 2, top - 70, alpha=ease_out(prog(t, 0.05, 0.3)))
        for k, c in enumerate(cols):
            st = self.cue(f"c{k}", 0.2 + 0.35 * k)
            p = prog(t, st, 0.45)
            cy = top + rh * k + rh / 2
            col = RED if c.get("highlight") else (YELLOW if R.number_like(c["big"]) else WHITE)
            big = text_sprite(c["big"], R.FONT_ANTON, min(c.get("size", 170), 150), col, max_w=W - 140)
            sub = text_sprite(c.get("sub", ""), R.FONT_SEMI, 46, GREY, max_w=W - 160)
            blk = big.shape[0] + sub.shape[0] - 40
            blit(f, big, W / 2, cy - blk / 2 + big.shape[0] / 2, scale=0.7 + 0.3 * back_out(p), alpha=ease_out(p * 1.5))
            ps = ease_out(prog(t, st + 0.2, 0.35))
            blit(f, sub, W / 2, cy + blk / 2 - sub.shape[0] / 2 + 20 * (1 - ps), alpha=ps)
            if k:
                pl = ease_out(prog(t, st, 0.4))
                rect(f, W / 2 - 200 * pl, top + rh * k - 2, W / 2 + 200 * pl, top + rh * k + 2, (80, 90, 115), 1)
        if self.s.get("note"):
            nt = text_sprite(self.s["note"], R.FONT_SEMI, 32, (150, 160, 180), shadow=False)
            blit(f, nt, W / 2, top + rh * n + 30, alpha=ease_out(prog(t, 0.6, 0.4)))
        draw_source(f, self.s.get("source"), t)
        return f

    def frame(self, t):
        if VERT:
            return self.frame_v(t)
        f = self.bg(t)
        cols = self.s["cols"]
        if self.s.get("title"):
            tt = text_sprite(self.s["title"].upper(), R.FONT_BOLD, 54, GREY)
            blit(f, tt, W / 2, 160, alpha=ease_out(prog(t, 0.05, 0.3)))
        cw = W / len(cols)
        for k, c in enumerate(cols):
            st = self.cue(f"c{k}", 0.2 + 0.35 * k)
            p = prog(t, st, 0.45)
            cx = cw * k + cw / 2
            col = RED if c.get("highlight") else (YELLOW if R.number_like(c["big"]) else WHITE)
            big = text_sprite(c["big"], R.FONT_ANTON, c.get("size", 170), col, max_w=int(cw - 80))
            blit(f, big, cx, H / 2 - 40, scale=0.7 + 0.3 * back_out(p), alpha=ease_out(p * 1.5))
            sub = text_sprite(c.get("sub", ""), R.FONT_SEMI, 48, GREY, max_w=int(cw - 120))
            ps = ease_out(prog(t, st + 0.2, 0.35))
            blit(f, sub, cx, H / 2 + big.shape[0] / 2 + 10 + 20 * (1 - ps), alpha=ps)
            if k:
                pl = ease_out(prog(t, st, 0.4))
                rect(f, cw * k - 2, H / 2 - 190 * pl, cw * k + 2, H / 2 + 190 * pl, (80, 90, 115), 1)
        if self.s.get("note"):
            n = text_sprite(self.s["note"], R.FONT_SEMI, 32, (140, 150, 170), shadow=False)
            blit(f, n, W / 2, H - 120, alpha=ease_out(prog(t, 0.6, 0.4)))
        return f


# ---------------------------------------------------------------- carte du monde

@functools.lru_cache(maxsize=1)
def world_polys():
    path = ROOT / "work" / "ne_50m_countries.geojson"
    if not path.exists():
        R.download(MAP_URL, path)
    out = []
    if not path.exists():
        return out
    data = json.loads(path.read_text(encoding="utf-8"))
    for feat in data["features"]:
        props = feat["properties"]
        names = {props.get(k) for k in ("NAME", "NAME_EN", "ADMIN", "NAME_LONG", "SOVEREIGNT") if props.get(k)}
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ring = np.array(poly[0], np.float64)
            if len(ring) < 3:
                continue
            out.append((names, ring, ring[:, 0].min(), ring[:, 0].max(), ring[:, 1].min(), ring[:, 1].max()))
    return out


def merc_y(lat):
    lat = np.clip(lat, -85, 85)
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


class MapShot(Shot):
    """Carte : la camera se deplace, des points et des fleches apparaissent."""

    def view_at(self, t):
        m = self.s["map"]
        a = m.get("from", m.get("view", [-170, -55, 190, 75]))
        b = m.get("to", a)
        p = ease_in_out(prog(t, self.cue("move", 0.0), m.get("move_time", max(0.5, self.dur * 0.7))))
        v = [a[i] + (b[i] - a[i]) * p for i in range(4)]
        # cadre 16/9 en projection Mercator
        x0, x1 = v[0], v[2]
        y0, y1 = merc_y(v[1]), merc_y(v[3])
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        if w / h > W / H:
            h = w * H / W
        else:
            w = h * W / H
        return cx - w / 2, cy - h / 2, w, h

    def frame(self, t):
        m = self.s["map"]
        f = np.zeros((H, W, 3), np.float32)
        f[:] = np.array([8, 13, 24], np.float32) / 255
        vx, vy, vw, vh = self.view_at(t)
        sx, sy = W / vw, H / vh
        hi = set(m.get("highlight", []))
        lon_min, lon_max = vx, vx + vw
        fills, hfills = [], []
        for names, ring, a, b, c, d in world_polys():
            if b < lon_min or a > lon_max:
                continue
            ys = merc_y(ring[:, 1])
            if ys.max() < vy or ys.min() > vy + vh:
                continue
            pts = np.stack([(ring[:, 0] - vx) * sx, H - (ys - vy) * sy], axis=1).astype(np.int32)
            (hfills if names & hi else fills).append(pts)
        if fills:
            cv2.fillPoly(f, fills, (0.17, 0.2, 0.27), cv2.LINE_AA)
            cv2.polylines(f, fills, True, (0.3, 0.34, 0.43), 1, cv2.LINE_AA)
        if hfills:
            ph = ease_out(prog(t, self.cue("highlight", 0.2), 0.6))
            acc = np.array(RED, np.float32) / 255
            col = tuple(np.array([0.17, 0.2, 0.27]) * (1 - ph) + acc * 0.6 * ph)
            cv2.fillPoly(f, hfills, col, cv2.LINE_AA)
            cv2.polylines(f, hfills, True, tuple(float(c) for c in np.minimum(1, acc * 1.3)), 2, cv2.LINE_AA)

        def to_px(lon, lat):
            return (lon - vx) * sx, H - (merc_y(lat) - vy) * sy

        for k, arc in enumerate(m.get("arcs", [])):
            st = self.cue(f"a{k}", 0.4 + 0.3 * k)
            p = prog(t, st, arc.get("time", 1.2))
            if p <= 0:
                continue
            (x0, y0), (x1, y1) = to_px(*arc["from"]), to_px(*arc["to"])
            mx, my = (x0 + x1) / 2, min(y0, y1) - abs(x1 - x0) * 0.25
            ts = np.linspace(0, ease_out(p), 80)
            xs = (1 - ts) ** 2 * x0 + 2 * (1 - ts) * ts * mx + ts ** 2 * x1
            ys = (1 - ts) ** 2 * y0 + 2 * (1 - ts) * ts * my + ts ** 2 * y1
            pts = np.stack([xs, ys], 1).astype(np.int32)
            cv2.polylines(f, [pts], False, (1.0, 0.8, 0.16), 4, cv2.LINE_AA)
            if arc.get("dots"):  # petits colis qui voyagent sur la fleche
                for j in range(arc["dots"]):
                    u = ((t - st) * 0.5 + j / arc["dots"]) % 1.0
                    if u > ease_out(p):
                        continue
                    px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1
                    py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1
                    cv2.rectangle(f, (int(px) - 7, int(py) - 6), (int(px) + 7, int(py) + 6),
                                  (0.78, 0.6, 0.38), -1, cv2.LINE_AA)
        for k, pin in enumerate(m.get("pins", [])):
            st = self.cue(f"p{k}", 0.3 + 0.4 * k)
            p = prog(t, st, 0.4)
            if p <= 0:
                continue
            x, y = to_px(pin["lon"], pin["lat"])
            ring = ((t - st) % 1.4) / 1.4
            cv2.circle(f, (int(x), int(y)), int(12 + 50 * ring), (0.9, 0.15, 0.26), 2, cv2.LINE_AA)
            cv2.circle(f, (int(x), int(y)), int(13 * back_out(p)), (1, 1, 1), -1, cv2.LINE_AA)
            cv2.circle(f, (int(x), int(y)), int(8 * back_out(p)), (0.91, 0.14, 0.26), -1, cv2.LINE_AA)
            lab = text_sprite(pin["name"].upper(), R.FONT_ANTON, pin.get("size", 64), WHITE)
            side = pin.get("side", "right")
            lx = x + (30 + lab.shape[1] / 2) * (1 if side == "right" else -1)
            blit(f, lab, lx, y - 4, alpha=ease_out(p))
        if self.s.get("label"):
            draw_label(f, self.s["label"], t, self.cue("label", 0.15))
        if self.s.get("big"):
            draw_big(f, self.s["big"], self.s.get("sub"), t, self.cue("big", 0.4))
        return f


# ---------------------------------------------------------------- telephone qui defile

@functools.lru_cache(maxsize=1)
def product_tiles():
    rnd = random.Random(5)
    tiles = []
    palettes = [(242, 200, 210), (190, 220, 240), (250, 230, 180), (210, 240, 210), (230, 210, 250),
                (250, 210, 190), (220, 220, 225), (40, 40, 48), (200, 60, 80), (90, 120, 200)]
    for i in range(40):
        img = Image.new("RGB", (300, 400), (248, 248, 250))
        d = ImageDraw.Draw(img)
        col = rnd.choice(palettes)
        d.rectangle((0, 0, 300, 320), fill=tuple(min(255, c + 8) for c in col[:3]) if col[0] > 100 else (235, 235, 240))
        kind = rnd.choice(["dress", "tee", "top"])
        c2 = col if col[0] < 100 else tuple(max(0, c - 70) for c in col)
        if kind == "dress":
            d.polygon([(120, 50), (180, 50), (190, 120), (240, 300), (60, 300), (110, 120)], fill=c2)
        elif kind == "tee":
            d.polygon([(90, 60), (210, 60), (260, 110), (230, 140), (215, 125), (215, 290), (85, 290),
                       (85, 125), (70, 140), (40, 110)], fill=c2)
        else:
            d.polygon([(100, 70), (200, 70), (220, 130), (210, 270), (90, 270), (80, 130)], fill=c2)
        price = rnd.choice(["$3.99", "$4.49", "$5.99", "$2.79", "$6.49", "$4.99", "$7.29"])
        f = ImageFont.truetype(R.FONT_BOLD, 34)
        d.text((16, 335), price, font=f, fill=(232, 36, 66))
        d.rectangle((16, 378, 16 + rnd.randint(120, 230), 386), fill=(210, 210, 216))
        tiles.append(np.array(img).astype(np.float32) / 255)
    return tiles


class PhoneShot(Shot):
    def frame(self, t):
        f = self.bg(t)
        pw, ph = (520, 880) if VERT else (560, 1000)
        px, py = W / 2 - pw / 2 + self.s.get("offset", 0) * (not VERT), (H - ph) / 2 - 70 * VERT + 30 * (1 - ease_out(prog(t, 0, 0.5)))
        screen = np.ones((ph - 60, pw - 40, 3), np.float32) * 0.97
        tiles = product_tiles()
        tw, th = (pw - 40 - 30) // 2, int(((pw - 40 - 30) // 2) * 4 / 3)
        speed = self.s.get("speed", 900)
        scroll = speed * t * (0.6 + 0.4 * ease_in_out(prog(t, 0, 2.0)))
        rows = int(screen.shape[0] / (th + 10)) + 3
        first = int(scroll // (th + 10))
        for r in range(first, first + rows):
            for c in range(2):
                tile = cv2.resize(tiles[(r * 2 + c) % len(tiles)], (tw, th))
                y = int(r * (th + 10) - scroll) + 70
                x = 10 + c * (tw + 10)
                y0, y1 = max(0, y), min(screen.shape[0], y + th)
                if y1 > y0:
                    screen[y0:y1, x:x + tw] = tile[y0 - y:y1 - y]
        rect(screen, 0, 0, screen.shape[1], 64, (255, 255, 255), 1)
        tabs = text_sprite("New in    Sale    Trending", R.FONT_BOLD, 30, (30, 30, 36), shadow=False)
        blit(screen, tabs, 20 + tabs.shape[1] / 2 - 24, 34)
        # cadre du telephone
        x0, y0 = int(px), int(py)
        cv2.rectangle(f, (x0 - 6, y0 - 6), (x0 + pw + 6, y0 + ph + 6), (0.02, 0.02, 0.03), -1, cv2.LINE_AA)
        cv2.rectangle(f, (x0, y0), (x0 + pw, y0 + ph), (0.08, 0.08, 0.1), -1, cv2.LINE_AA)
        sy0, sx0 = y0 + 30, x0 + 20
        hh, ww = screen.shape[:2]
        ys0, ys1 = max(0, sy0), min(H, sy0 + hh)
        f[ys0:ys1, sx0:sx0 + ww] = screen[ys0 - sy0:ys1 - sy0]
        cv2.rectangle(f, (x0 + pw // 2 - 70, y0 + 10), (x0 + pw // 2 + 70, y0 + 26), (0.02, 0.02, 0.03), -1)
        for k, bub in enumerate(self.s.get("bubbles", [])):
            st = self.cue(f"u{k}", 0.6 + 0.5 * k)
            p = prog(t, st, 0.4)
            if p <= 0:
                continue
            spr = text_sprite(bub, R.FONT_ANTON, 80, YELLOW if R.number_like(bub) else WHITE)
            side = -1 if k % 2 == 0 else 1
            if VERT:   # bulles sur le bord du telephone, sur un fond sombre
                bx = W / 2 + side * (pw / 2 - 40)
                bx = min(max(bx, spr.shape[1] / 2 + 30), W - spr.shape[1] / 2 - 30)
                by = py + 200 + 170 * k + 30 * (1 - ease_out(p))
                rect(f, bx - spr.shape[1] / 2 + 6, by - spr.shape[0] / 2 + 16, bx + spr.shape[1] / 2 - 6,
                     by + spr.shape[0] / 2 - 16, (12, 14, 22), 0.85 * ease_out(p))
                blit(f, spr, bx, by, scale=0.8 + 0.2 * back_out(p), alpha=ease_out(p))
                continue
            blit(f, spr, W / 2 + side * (pw / 2 + 120 + spr.shape[1] / 2) + self.s.get("offset", 0),
                 300 + 170 * (k // 2) + 30 * (1 - ease_out(p)), scale=0.8 + 0.2 * back_out(p), alpha=ease_out(p))
        return f


# ---------------------------------------------------------------- pluie de colis

class BoxesShot(Shot):
    def setup(self):
        rnd = random.Random(self.seed)
        self.boxes = []
        n = self.s.get("n", 140)
        for k in range(n):
            spawn = (k / n) ** 0.7 * self.dur * 0.85
            self.boxes.append((spawn, rnd.uniform(60, W - 60), rnd.uniform(40, 90), rnd.uniform(-25, 25),
                               rnd.uniform(H - 140, H + 60)))

    def frame(self, t):
        f = self.bg(t)
        for spawn, x, size, rot, floor in self.boxes:
            if t < spawn:
                continue
            dt = t - spawn
            y = min(-100 + 0.5 * 2600 * dt * dt, floor - (spawn % 3) * 20)
            pts = cv2.boxPoints(((x, y), (size * 1.3, size), rot)).astype(np.int32)
            cv2.fillPoly(f, [pts], (0.72, 0.53, 0.33), cv2.LINE_AA)
            cv2.polylines(f, [pts], True, (0.45, 0.3, 0.18), 2, cv2.LINE_AA)
            mid = pts.mean(0)
            cv2.line(f, tuple(((pts[0] + pts[1]) / 2).astype(int)), tuple(((pts[2] + pts[3]) / 2).astype(int)),
                     (0.85, 0.75, 0.55), 4, cv2.LINE_AA)
        if self.s.get("count"):
            c = self.s["count"]
            p = ease_out_expo(prog(t, self.cue("count", 0.2), c.get("time", self.dur * 0.7)))
            spr = text_sprite.__wrapped__(fmt_number(c["to"] * p, c), R.FONT_ANTON, 180, YELLOW)
            rect(f, 0, 170, W, 170 + spr.shape[0] + (80 if self.s.get("sub") else 0), (5, 8, 16), 0.55)
            blit(f, spr, W / 2, 170 + spr.shape[0] / 2)
            if self.s.get("sub"):
                s = text_sprite(self.s["sub"], R.FONT_SEMI, 52, GREY)
                blit(f, s, W / 2, 170 + spr.shape[0] + 20)
        return f


# ---------------------------------------------------------------- frise des annees

class TimelineShot(Shot):
    def frame(self, t):
        f = self.bg(t)
        tl = self.s["timeline"]
        years = tl["years"]
        y0 = H / 2 + 40
        span = 330
        a, b = tl.get("from", years[0]), tl.get("focus", years[-1])
        p = ease_in_out(prog(t, self.cue("move", 0.2), tl.get("time", self.dur * 0.6)))
        cur = a + (b - a) * p
        ia, ib = years.index(a), years.index(b)
        cur_i = ia + (ib - ia) * p
        rect(f, 0, y0 - 3, W, y0 + 3, (90, 100, 125), 1)
        for k, yr in enumerate(years):
            x = W / 2 + (k - cur_i) * span
            focus = abs(k - cur_i) < 0.5
            r = 18 if focus else 10
            cv2.circle(f, (int(x), int(y0)), r, tuple(c / 255 for c in RED) if focus else (0.6, 0.65, 0.75), -1, cv2.LINE_AA)
            spr = text_sprite(str(yr), R.FONT_ANTON, 120 if focus else 70, YELLOW if focus else GREY)
            blit(f, spr, x, y0 - 110, alpha=1 if focus else 0.6)
        if tl.get("caption"):
            pc = ease_out(prog(t, self.cue("move", 0.2) + tl.get("time", self.dur * 0.6) * 0.8, 0.4))
            s = text_sprite(tl["caption"], R.FONT_SEMI, 56, WHITE, max_w=1300)
            blit(f, s, W / 2, y0 + 110 + 20 * (1 - pc), alpha=pc)
        return f



class ClipShot(Shot):
    """Vraie video (libre de droits), ralentie si elle est trop courte, avec un leger zoom."""

    def setup(self):
        self.cap = None
        src = self.assets.get("clip")
        if not src or not Path(src).exists():
            return
        avail = max(0.5, float(self.s.get("_clipdur", 10)) - self.s.get("start", 0))
        need = self.dur + 0.3
        speed = min(float(self.s.get("speed", 1.0)), avail / need)   # accelere si demande, ralenti si trop courte
        tmp = Path(src).with_name(f"seg_{self.seed:04d}.mp4")
        vf = (f"setpts=PTS/{speed:.4f},scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},fps={FPS},eq=contrast=1.06:saturation=0.95")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{self.s.get('start', 0):.2f}", "-i", src,
                        "-t", f"{need / speed + 0.2:.2f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "ultrafast",
                        "-crf", "14", str(tmp)], check=False)
        if tmp.exists():
            self.cap = cv2.VideoCapture(str(tmp))
            self.tmp = tmp
        self.last = None

    def frame(self, t):
        f = None
        if self.cap is not None:
            ok, bgr = self.cap.read()
            if ok:
                f = bgr[..., ::-1].astype(np.float32) / 255
                self.last = f
            elif self.last is not None:
                f = self.last.copy()
        if f is None:
            f = dark_bg(t, self.seed)
        z = 1.0 + 0.05 * t / max(self.dur, 0.1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        f = cv2.warpAffine(np.ascontiguousarray(f), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.s.get("dim"):
            f *= 1 - self.s["dim"]
        if self.s.get("label"):
            draw_label(f, self.s["label"], t, self.cue("label", 0.15))
        if self.s.get("big"):
            draw_big(f, self.s["big"], self.s.get("sub"), t, self.cue("big", 0.25), style=big_style(self.s))
        return f


class HFShot(Shot):
    """Animation "motion design" faite en HTML (dossier hf/), rendue image par image (render_hf.py)."""

    def setup(self):
        self.cap, self.last = None, None
        out = self.assets.get("hf_out")
        if not out:
            return
        data = dict(self.s.get("data", {}))
        if self.assets.get("img"):
            data["img"] = str(Path(self.assets["img"]).resolve())
        theme = self.s.get("_theme") or {}
        try:
            import render_hf
            render_hf.render(self.s["hf"], out, self.dur + 0.1, W, H, data, self.cues,
                             {"accent": theme.get("accent", list(RED)), "gold": theme.get("gold", list(YELLOW))})
            self.cap = cv2.VideoCapture(str(out))
        except Exception as err:
            print("animation HTML impossible :", self.s["hf"], err)

    def frame(self, t):
        f = None
        if self.cap is not None:
            ok, bgr = self.cap.read()
            if ok:
                f = bgr[..., ::-1].astype(np.float32) / 255
                if f.shape[0] != H or f.shape[1] != W:
                    f = cv2.resize(f, (W, H))
                self.last = f
            elif self.last is not None:
                f = self.last.copy()
        if f is None:
            f = dark_bg(t, self.seed)
            if self.s.get("fallback"):
                draw_big(f, self.s["fallback"], None, t, 0.2, style="band")
        return f


class LineShot(Shot):
    """Courbe qui se dessine point par point, puis s'ecroule en rouge (avec secousse)."""

    def frame(self, t):
        f = self.bg(t)
        f *= 0.75
        pts = self.s["line"]
        crash = self.s.get("crash", len(pts))
        if self.s.get("title"):
            tt = text_sprite(self.s["title"].upper(), R.FONT_BOLD, 60, WHITE, align="left")
            blit(f, tt, (90 if VERT else 170) + tt.shape[1] / 2, 560 if VERT else 150,
                 alpha=ease_out(prog(t, 0.0, 0.3)))
        vmax = max(p["value"] for p in pts) * 1.12
        x0, x1, y0, y1 = (170, W - 170, 720, 1240) if VERT else (240, W - 300, 260, H - 200)
        xy = [(x0 + (x1 - x0) * k / max(1, len(pts) - 1), y1 - (y1 - y0) * p["value"] / vmax)
              for k, p in enumerate(pts)]
        rect(f, x0, y1, x1, y1 + 3, (120, 130, 150), 0.8)
        times = [self.cue(f"p{k}", 0.25 + k * 0.6) for k in range(len(pts))]
        shake = 0
        for k, p in enumerate(pts):
            if t < times[k]:
                break
            if k:
                q = ease_in_out(prog(t, times[k - 1] + 0.05, max(0.25, times[k] - times[k - 1])))
                (ax, ay), (bx, by) = xy[k - 1], xy[k]
                ex, ey = ax + (bx - ax) * q, ay + (by - ay) * q
                col = (0.91, 0.14, 0.26) if k >= crash else (1.0, 0.8, 0.16)
                poly = np.array([[ax, y1], [ax, ay], [ex, ey], [ex, y1]], np.int32)
                over = f.copy()
                cv2.fillPoly(over, [poly], col)
                f[:] = f * 0.86 + over * 0.14
                cv2.line(f, (int(ax), int(ay)), (int(ex), int(ey)), col, 9, cv2.LINE_AA)
                if k >= crash and 0 < t - times[k] < 0.4:
                    shake = 1 - (t - times[k]) / 0.4
            pp = back_out(prog(t, times[k], 0.3))
            cx, cy = xy[k]
            cv2.circle(f, (int(cx), int(cy)), int(14 * pp), (1, 1, 1), -1, cv2.LINE_AA)
            col = RED if k >= crash else YELLOW
            v = text_sprite(p.get("text", str(p["value"])), R.FONT_ANTON, 84, col)
            blit(f, v, cx, cy - 70, scale=0.6 + 0.4 * pp, alpha=clamp(pp))
            lab = text_sprite(p.get("label", ""), R.FONT_SEMI, 44, GREY, shadow=False)
            blit(f, lab, cx, y1 + 50, alpha=clamp(pp))
        draw_source(f, self.s.get("source"), t)
        if shake > 0:
            dx = 22 * shake * math.sin(t * 90)
            M = np.float32([[1, 0, dx], [0, 1, dx * 0.4]])
            f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            f += 0.12 * shake * np.array([0.9, 0.1, 0.15], np.float32)
        return f


@functools.lru_cache(maxsize=16)
def news_card(source, headline, mark, date):
    """Une 'coupure de journal' generique (aucun logo de vrai journal)."""
    cw, chh = 1340, 620
    img = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = ImageFont.truetype(R.FONT_BOLD, 34)
    fh = ImageFont.truetype(R.FONT_BOLD, 78)
    d.text((70, 60), source.upper(), font=fs, fill=(150, 30, 40, 255))
    if date:
        d.text((cw - 70 - d.textlength(date, font=fs), 60), date, font=fs, fill=(120, 120, 120, 255))
    d.line((70, 118, cw - 70, 118), fill=(30, 30, 30, 255), width=3)
    words, lines, cur = headline.split(), [], []
    for w in words:
        test = " ".join(cur + [w])
        if d.textlength(test, font=fh) > cw - 140 and cur:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    marks = set(norm(x) for x in (mark or "").split())
    boxes, y = [], 160
    for ln in lines:
        x = 70
        for w in ln:
            wl = d.textlength(w, font=fh)
            if norm(w) in marks:
                boxes.append((x - 6, y + 8, x + wl + 6, y + 92))
            d.text((x, y), w, font=fh, fill=(18, 18, 22, 255))
            x += wl + d.textlength(" ", font=fh)
        y += 100
    for k in range(3):  # fausses lignes de texte
        d.rectangle((70, y + 40 + k * 34, cw - 70 - k * 180, y + 54 + k * 34), fill=(205, 205, 205, 255))
    return np.array(img), boxes, min(chh, y + 160)


class NewsShot(Shot):
    def frame(self, t):
        f = self.bg(t)
        f *= 0.7
        n = self.s["news"]
        txt, boxes, ch = news_card(n.get("source", "Breaking news"), n["headline"], n.get("mark", ""), n.get("date", ""))
        card = np.zeros((ch, txt.shape[1], 4), np.uint8)
        card[..., :3] = (246, 243, 236)
        card[..., 3] = 255
        ph = ease_out(prog(t, self.cue("mark", 0.6), 0.5))
        total = sum(b[2] - b[0] for b in boxes) or 1
        done = ph * total
        for b in boxes:
            wpart = min(b[2] - b[0], max(0, done))
            done -= b[2] - b[0]
            if wpart > 0:
                card[int(b[1]):int(b[3]), int(b[0]):int(b[0] + wpart), :3] = (255, 214, 64)
        layer = txt[:ch]
        a = layer[..., 3:4].astype(np.float32) / 255
        card[..., :3] = (card[..., :3] * (1 - a) + layer[..., :3] * a).astype(np.uint8)
        p = prog(t, 0.0, 0.45)
        ang = -2.0 + 2 * (1 - ease_out(p))
        M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), ang, 1.0)
        pad = 60
        big = np.zeros((card.shape[0] + pad * 2, card.shape[1] + pad * 2, 4), np.uint8)
        big[pad:-pad, pad:-pad] = card
        M[0, 2] += 0
        big = cv2.warpAffine(big, cv2.getRotationMatrix2D((big.shape[1] / 2, big.shape[0] / 2), ang, 1.0),
                             (big.shape[1], big.shape[0]))
        shadow = big.copy()
        shadow[..., :3] = 0
        shadow[..., 3] = (shadow[..., 3] * 0.45).astype(np.uint8)
        y = H / 2 + 160 * (1 - ease_out(p))
        sc = (1.0 + 0.03 * t / max(self.dur, 0.1)) * min(1.0, (W - 40) / big.shape[1])
        blit(f, shadow, W / 2 + 14, y + 20, scale=sc, alpha=ease_out(p))
        blit(f, big, W / 2, y, scale=sc, alpha=ease_out(p * 1.5))
        return f


def perspective(img, tilt_y=0.0, tilt_x=0.0):
    """Petite rotation 3D d'une image RGBA (carte qui pivote)."""
    h, w = img.shape[:2]
    dx, dy = w * 0.5 * math.sin(math.radians(tilt_y)) * 0.35, h * 0.5 * math.sin(math.radians(tilt_x)) * 0.35
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32([[0 + dx, 0 - dy * 0.3 + abs(dx) * 0.08], [w - dx, 0 + dy * 0.3 - abs(dx) * 0.08],
                      [w - dx, h - dy * 0.3 + abs(dx) * 0.08], [0 + dx, h + dy * 0.3 - abs(dx) * 0.08]])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(img, M, (w, h))


def rgba_card(rgb, border=14, radius=0):
    """Photo float -> carte RGBA 8 bits avec bord blanc."""
    h, w = rgb.shape[:2]
    card = np.zeros((h + border * 2, w + border * 2, 4), np.uint8)
    card[..., :3] = 245
    card[..., 3] = 255
    card[border:border + h, border:border + w, :3] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    return card


def drop_shadow(f, card, x, y, scale, alpha):
    sh = card.copy()
    sh[..., :3] = 0
    sh[..., 3] = (sh[..., 3] * 0.5).astype(np.uint8)
    blit(f, sh, x + 22, y + 30, scale=scale, alpha=alpha)


class CardShot(Shot):
    """La photo devient une carte qui flotte et pivote en 3D, sur sa propre version floue.
    Option 'circle': [x, y, r] (0-1) -> cercle rouge qui se dessine autour d'un detail + texte."""

    def setup(self):
        self.photo = Photo(self.assets.get("img"))
        self.blur = Photo(self.assets.get("img"), blur=True)

    def frame(self, t):
        u = t / max(self.dur, 0.1)
        f = kenburns(self.blur, "in", u)
        side = 1 if self.seed % 2 else -1
        view = self.photo.view(1.0 + 0.06 * u, 0.5, 0.5, 1400, 788)
        circ = self.s.get("circle")
        if circ:
            pc = ease_in_out(prog(t, self.cue("circle", 0.6), 0.6))
            if pc > 0:
                cx, cy, r = circ[0] * 1400, circ[1] * 788, circ[2] * 788
                pts = []
                for a in np.linspace(-1.6, -1.6 + 2 * math.pi * 1.08 * pc, 80):
                    pts.append((cx + r * math.cos(a) * (1 + 0.04 * math.sin(a * 3)), cy + r * math.sin(a)))
                cv2.polylines(view, [np.array(pts, np.int32)], False, (0.91, 0.14, 0.26), 9, cv2.LINE_AA)
        card = rgba_card(view)
        p = ease_out(prog(t, 0.0, min(0.5, self.dur * 0.3)))
        card = perspective(card, tilt_y=side * (14 * (1 - p) + 5 * math.sin(u * math.pi)), tilt_x=3 * (1 - u))
        sc = (0.98 + 0.04 * u) * min(1.0, (W - 60) / card.shape[1])
        x = W / 2 + side * 40 * (1 - u)
        y = H / 2 + 60 * (1 - p)
        drop_shadow(f, card, x, y, sc, p)
        blit(f, card, x, y, scale=sc, alpha=min(1, p * 1.6))
        if circ and self.s.get("note"):
            pn = ease_out(prog(t, self.cue("circle", 0.6) + 0.4, 0.4))
            n = text_sprite(self.s["note"], R.FONT_ANTON, 84, YELLOW)
            nx = x - 700 * sc + circ[0] * 1400 * sc
            ny = y - 394 * sc + (circ[1] * 788 - circ[2] * 788) * sc - 70
            blit(f, n, clamp(nx, n.shape[1] / 2 + 40, W - n.shape[1] / 2 - 40), max(80, ny), alpha=pn)
        if self.s.get("label"):
            draw_label(f, self.s["label"], t, self.cue("label", 0.2))
        if self.s.get("big"):
            draw_big(f, self.s["big"], self.s.get("sub"), t, self.cue("big", 0.3), style="lower")
        return f


class CollageShot(Shot):
    """2 ou 3 photos qui tombent l'une apres l'autre, facon polaroid."""

    def setup(self):
        self.photos = [Photo(self.assets.get(f"img{k}")) for k in range(len(self.s["collage"]))]
        self.blur = Photo(self.assets.get("img0"), blur=True)

    def frame(self, t):
        f = kenburns(self.blur, "in", t / max(self.dur, 0.1))
        n = len(self.photos)
        xs = [W * (k + 1) / (n + 1) for k in range(n)]
        ys = [H / 2 + 30] * n
        if VERT:
            xs = [W / 2 + (60 if k % 2 else -60) for k in range(n)]
            ys = [440 + (900) * (k + 0.5) / n + 60 for k in range(n)]
        angs = [-7, 4, -3][:n]
        for k, ph in enumerate(self.photos):
            tk = self.cue(f"c{k}", 0.05 + 0.35 * k)
            p = prog(t, tk, 0.35)
            if p <= 0:
                continue
            card = rgba_card(ph.view(1.05, 0.5, 0.5, 760, 560), border=18)
            M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), angs[k] * (1 + 0.6 * (1 - p)), 1.0)
            big = cv2.warpAffine(np.pad(card, ((60, 60), (60, 60), (0, 0))), M,
                                 (card.shape[1] + 120, card.shape[0] + 120))
            sc = (0.78 if n == 3 else 0.95) * (1.35 - 0.35 * back_out(p))
            if VERT:
                sc *= min(1.0, (900 / n + 60) / big.shape[0], (W - 60) / big.shape[1])
            drop_shadow(f, big, xs[k], ys[k], sc, min(1, p * 2))
            blit(f, big, xs[k], ys[k], scale=sc, alpha=min(1, p * 2.2))
            labs = self.s.get("labels") or []
            if k < len(labs) and labs[k]:
                l = text_sprite(labs[k].upper(), R.FONT_ANTON, 64, WHITE)
                blit(f, l, xs[k], ys[k] + 300 * sc, alpha=ease_out(prog(t, tk + 0.2, 0.3)))
        return f


class ScreenShot(Shot):
    """Une vraie page (article, site officiel) dans une fenetre de navigateur :
    la camera part de la page entiere, plonge vers le titre puis surligne la phrase cle."""

    def setup(self):
        meta = self.s.get("_screen") or {}
        img = cv2.imread(str(self.assets.get("screen", "")), cv2.IMREAD_COLOR)
        if img is None:
            img = np.full((2400, 2160, 3), 235, np.uint8)
        self.page = img[..., ::-1].astype(np.float32) / 255
        self.k = self.page.shape[1] / 1440.0
        self.meta = meta
        for x0, y0, x1, y1 in self.s.get("whiteout", []):   # masque un lecteur video ou une pub
            self.page[int(y0 * self.k):int(y1 * self.k), int(x0 * self.k):int(x1 * self.k)] = 0.97

    def frame(self, t):
        f = self.bg(t)
        f *= 0.55
        u = t / max(self.dur, 0.1)
        ww, wh, bar = (W - 70, 860, 54) if VERT else (1640, 960, 54)
        iw, ih = ww, wh - bar
        ph, pw = self.page.shape[:2]
        # cadrage de depart : le haut de la page ; d'arrivee : le titre et la phrase
        boxes = [self.s["focus"]] if self.s.get("focus") else \
            [b for b in ([self.meta.get("h1")] + list(self.meta.get("mark") or [])[:2]) if b]
        start = (0, 0, pw, pw * ih / iw)
        if boxes:
            x0 = min(b[0] for b in boxes) * self.k - 60 * self.k
            y0 = min(b[1] for b in boxes) * self.k - 80 * self.k
            x1 = max(b[2] for b in boxes) * self.k + 60 * self.k
            y1 = max(b[3] for b in boxes) * self.k + 80 * self.k
            bw = max(x1 - x0, (y1 - y0) * iw / ih, pw * 0.55)
            bh = bw * ih / iw
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            end = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
        else:
            end = (pw * 0.1, 0, pw * 0.9, pw * 0.8 * ih / iw)
        if self.s.get("tight"):   # cadrage serre des le debut (page avec un lecteur video noir, par ex.)
            cx, cy = (end[0] + end[2]) / 2, (end[1] + end[3]) / 2
            hw, hh = (end[2] - end[0]) * 0.65, (end[3] - end[1]) * 0.65
            start = (cx - hw, cy - hh, cx + hw, cy + hh)
        q = ease_in_out(prog(t, 0.25, min(1.4, max(0.6, self.dur * 0.45))))
        r = [a + (b - a) * q for a, b in zip(start, end)]
        r[0], r[2] = max(0, r[0]), min(pw, r[2])
        sx = iw / (r[2] - r[0])
        M = np.float32([[sx, 0, -r[0] * sx], [0, sx, -r[1] * sx]])
        inner = cv2.warpAffine(self.page, M, (iw, ih), flags=cv2.INTER_AREA, borderValue=(1, 1, 1))
        # surligneur jaune sur la phrase cle
        marks = self.meta.get("mark") or []
        pm = ease_out(prog(t, self.cue("mark", min(1.9, self.dur * 0.6)), 0.5))
        if marks and pm > 0:
            tot = sum(b[2] - b[0] for b in marks)
            done = pm * tot
            for b in marks:
                wpart = min(b[2] - b[0], max(0, done))
                done -= b[2] - b[0]
                if wpart <= 0:
                    continue
                ax = int((b[0] * self.k - r[0]) * sx)
                ay = int((b[1] * self.k - r[1]) * sx)
                bx = int(((b[0] + wpart) * self.k - r[0]) * sx)
                by = int((b[3] * self.k - r[1]) * sx)
                ax, bx = max(0, ax), min(iw, bx)
                ay, by = max(0, ay), min(ih, by)
                if bx > ax and by > ay:
                    inner[ay:by, ax:bx] *= np.array([1.0, 0.86, 0.3], np.float32)
        win = np.zeros((wh, ww, 4), np.uint8)
        win[..., 3] = 255
        win[:bar, :, :3] = (38, 40, 46)
        for k, c in enumerate([(237, 106, 94), (245, 191, 79), (97, 197, 84)]):
            cv2.circle(win, (30 + k * 26, bar // 2), 8, c + (255,), -1, cv2.LINE_AA)
        cv2.rectangle(win, (130, 12), (ww - 130, bar - 12), (62, 64, 72, 255), -1)
        dom = text_sprite(self.meta.get("domain", ""), R.FONT_SEMI, 26, (220, 222, 228), shadow=False)
        dy0 = bar // 2 - dom.shape[0] // 2
        dx0 = ww // 2 - dom.shape[1] // 2
        sub = win[max(0, dy0):dy0 + dom.shape[0], dx0:dx0 + dom.shape[1]]
        a = dom[:sub.shape[0], :sub.shape[1], 3:4].astype(np.float32) / 255
        sub[..., :3] = (sub[..., :3] * (1 - a) + dom[:sub.shape[0], :sub.shape[1], :3] * a).astype(np.uint8)
        win[bar:, :, :3] = (np.clip(inner, 0, 1) * 255).astype(np.uint8)
        p = ease_out(prog(t, 0.0, min(0.5, self.dur * 0.3)))
        side = 1 if self.seed % 2 else -1
        win = perspective(win, tilt_y=side * 16 * (1 - p), tilt_x=6 * (1 - p))
        sc = 0.92 + 0.05 * u
        y = H / 2 + 20 + 120 * (1 - p) - 70 * VERT
        drop_shadow(f, win, W / 2, y, sc, p)
        blit(f, win, W / 2, y, scale=sc, alpha=min(1, p * 1.6))
        return f


class EndShot(Shot):
    """Ecran de fin : place pour les elements YouTube (video suivante + s'abonner)."""

    def frame(self, t):
        f = dark_bg(t, 2)
        p = ease_out(prog(t, 0.1, 0.6))
        x0, y0, w, h = 170, 300, 960, 540
        rect(f, x0 - 6, y0 - 6 + 40 * (1 - p), x0 + w + 6, y0 + h + 6 + 40 * (1 - p), RED, 0.9 * p)
        rect(f, x0, y0 + 40 * (1 - p), x0 + w, y0 + h + 40 * (1 - p), (10, 14, 24), 1 * p)
        t1 = text_sprite("WATCH NEXT", R.FONT_ANTON, 96, WHITE)
        blit(f, t1, x0 + t1.shape[1] / 2 - 20, 210, alpha=p)
        cx, cy = 1520, y0 + h / 2
        cv2.circle(f, (cx, int(cy)), int(170 * back_out(prog(t, 0.4, 0.5))), tuple(c / 255 for c in RED), -1, cv2.LINE_AA)
        sub = text_sprite("SUBSCRIBE", R.FONT_ANTON, 64, WHITE)
        blit(f, sub, cx, cy + 250, alpha=ease_out(prog(t, 0.6, 0.4)))
        if self.s.get("channel"):
            ch = text_sprite(self.s["channel"].upper(), R.FONT_BOLD, 40, GREY)
            blit(f, ch, cx, cy + 320, alpha=ease_out(prog(t, 0.8, 0.4)))
        return f

# ordre important : un plan "boxes" peut aussi avoir un "count", un plan "bars" un "title"...
KINDS = [("endscreen", EndShot), ("clip", ClipShot), ("boxes", BoxesShot), ("bars", BarsShot), ("cols", ColsShot), ("map", MapShot),
         ("phone", PhoneShot), ("line", LineShot), ("news", NewsShot), ("screen", ScreenShot),
         ("collage", CollageShot), ("card", CardShot), ("timeline", TimelineShot), ("split", SplitShot), ("words", WordsShot),
         ("count", CountShot), ("title", TitleShot), ("img", ImgShot)]


KINDS[:0] = modern.install(sys.modules[__name__])
KINDS.insert(0, ("hf", HFShot))


def apply_theme(theme):
    """Couleurs propres a une video (ex. Rolex : vert et or). Sans theme : rouge et jaune."""
    global RED, YELLOW, NAVY, GLOWS
    if not theme:
        return
    if theme.get("accent"):
        RED = tuple(theme["accent"])
    if theme.get("gold"):
        YELLOW = tuple(theme["gold"])
    if theme.get("bg"):
        NAVY = np.array(theme["bg"], np.float32) / 255
    if theme.get("glows"):
        GLOWS = [tuple(c / 255 for c in g) for g in theme["glows"]]
    _bg_base.cache_clear()


def kind_of(spec):
    for k, cls in KINDS:
        if k in spec:
            return k, cls
    raise ValueError(f"plan inconnu : {spec}")


# ================================================================ plan -> fichier video

def render_shot(job):
    spec, dur, cues, assets, out, scale = job
    apply_theme(spec.get("_theme"))
    kind, cls = kind_of(spec)
    shot = cls(spec, dur, cues, assets)
    n = max(1, round(dur * FPS))
    ow, oh = int(W * scale), int(H * scale)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-frames:v", str(n),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE)
    strength = spec.get("punch", 1.0 if kind in ("img", "split", "map", "stat") else 0.6)
    for i in range(n):
        t = i / FPS
        frame = shot.frame(t)
        frame = punch(frame, t, strength)
        frame = finish(frame, i + spec.get("_i", 0) * 7)
        if scale != 1:
            frame = cv2.resize(frame, (ow, oh), interpolation=cv2.INTER_AREA)
        proc.stdin.write((frame * 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    return str(out)


# ================================================================ calage sur la voix

def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())


def find_cue(words, phrase, after):
    target = [norm(x) for x in phrase.split() if norm(x)]
    toks = [norm(w["w"]) for w in words]
    for i in range(len(words)):
        if words[i]["s"] < after - 0.01:
            continue
        if toks[i:i + len(target)] == target:
            return words[i]["s"]
    return None


def vary(shots):
    """Regle du modele : deux plans de suite ne doivent jamais se ressembler.
    Photo apres photo -> la 2e devient une carte 3D ; texte apres texte -> la 2e change de mise en page."""
    prev = None
    for sh in shots:
        s = sh["spec"]
        kind = kind_of(s)[0]
        if kind == "img" and not s.get("card") and not s.get("big") and prev == ("img", False):
            s["card"] = True
        if kind == "words" and prev and prev[0] == "words" and not prev[1]:
            s["_alt"] = True
        cur_alt = bool(s.get("_alt")) if kind == "words" else bool(s.get("card"))
        prev = (kind if not s.get("card") else "card", cur_alt)


def plan_shots(scenes, timing):
    paras = {p["index"]: p for p in timing["paragraphs"]}
    words = timing["words"]
    shots, missing = [], []
    covered = set()
    for sc in scenes["scenes"]:
        ps = sc["p"] if isinstance(sc["p"], list) else [sc["p"]]
        covered.update(ps)
        p_start, p_end = paras[ps[0]]["start"], paras[ps[-1]]["end"]
        pw = [w for w in words if p_start - 0.05 <= w["s"] < p_end]
        specs = sc["shots"]
        starts = [None] * len(specs)
        after = p_start
        for k, s in enumerate(specs):
            if s.get("at"):
                tt = find_cue(pw, s["at"], after)
                if tt is None:
                    missing.append(f"p{ps[0]} '{s['at']}'")
                else:
                    starts[k] = max(tt - 0.08, after)
                    after = starts[k]
        if starts[0] is None:
            starts[0] = p_start
        # les plans sans repere se partagent le temps entre deux reperes
        k = 0
        while k < len(specs):
            if starts[k] is None:
                j = k
                while j < len(specs) and starts[j] is None:
                    j += 1
                a = starts[k - 1]
                b = starts[j] if j < len(specs) else p_end
                for m in range(k, j):
                    starts[m] = a + (b - a) * (m - k + 1) / (j - k + 1)
                k = j
            k += 1
        for k, s in enumerate(specs):
            t0 = starts[k]
            t1 = starts[k + 1] if k + 1 < len(specs) else p_end
            cues = {}
            for name, phrase in (s.get("cues") or {}).items():
                tt = find_cue(pw, phrase, t0 - 0.3)
                if tt is None:
                    missing.append(f"p{ps[0]} '{phrase}'")
                else:
                    cues[name] = max(0.0, tt - t0 - 0.05)
            cues["_w"] = [[norm(w["w"]), round(w["s"] - t0, 3)] for w in pw if t0 - 0.4 <= w["s"] < t1 + 0.2]
            shots.append({"spec": s, "t0": t0, "t1": t1, "p": ps[0], "key": f"{ps[0]}.{k}", "cues": cues})
    unknown = sorted(set(paras) - covered)
    if unknown:
        sys.exit(f"Paragraphes sans plans : {unknown}")
    shots.sort(key=lambda x: x["t0"])
    shots[0]["t0"] = 0.0
    for a, b in zip(shots, shots[1:]):  # duree minimum : 1,6 s pour un chapitre, 0,8 s sinon
        mini = a["spec"].get("min", 2.4 if "title" in a["spec"] and not ("bars" in a["spec"] or "line" in a["spec"]) else 0.8)
        if b["t0"] < a["t0"] + mini:
            b["t0"] = a["t0"] + mini
    for a, b in zip(shots, shots[1:]):
        a["t1"] = b["t0"]
    shots[-1]["t1"] = timing["duration"]
    # ouverture choc sans voix : plans a duree fixe avant la premiere phrase
    intro = scenes.get("intro") or []
    if intro and shots:
        end = min(p["start"] for p in timing["paragraphs"])
        shots[0]["t0"] = end
        tot = sum(x.get("dur", 0.6) for x in intro)
        t, scale = 0.0, end / max(tot, 0.01)
        pre = []
        for k, spec in enumerate(intro):
            d = spec.get("dur", 0.6) * scale
            cues = {kk: float(v) for kk, v in (spec.get("cues") or {}).items()}
            pre.append({"spec": spec, "t0": t, "t1": t + d, "p": 1, "key": f"0.{k}", "cues": dict(cues, _w=[])})
            t += d
        pre[-1]["t1"] = end
        shots[:0] = pre
    vary(shots)
    return shots, missing


# ================================================================ photos choisies

def load_pools(vdir):
    pools = {}
    cdir = vdir / "candidates"
    for f in cdir.glob("*.json"):
        pools[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return pools


def resolve(pools, ref):
    """'pool1:12.0:2' -> la photo n°2 proposee pour le plan 12.0 dans la reserve pool1."""
    pool, key, idx = ref.split(":")
    lst = pools.get(pool, {}).get(key) or []
    return lst[int(idx)] if int(idx) < len(lst) else None


# ================================================================ programme principal

def main():
    name = sys.argv[1]
    offline = "--offline" in sys.argv
    preview = "--preview" in sys.argv
    only = None
    if "--only" in sys.argv:
        a, b = sys.argv[sys.argv.index("--only") + 1].split("-")
        only = range(int(a), int(b) + 1)
    vdir = ROOT / "videos" / name
    work = ROOT / "work" / name
    (work / "shots2").mkdir(parents=True, exist_ok=True)
    (work / "shots_v").mkdir(parents=True, exist_ok=True)
    scenes = json.loads((vdir / "scenes.json").read_text(encoding="utf-8"))
    exf = vdir / "shorts_extra.json"   # reglages de Shorts ajoutes apres coup (from/to...)
    if exf.exists():
        ex = json.loads(exf.read_text(encoding="utf-8"))
        for x in scenes.get("shorts", []):
            x.update({k: v for k, v in ex.get(x["key"], {}).items() if k in ("from", "to", "cover")})
    timing = json.loads((ROOT / "audio" / f"{name}.json").read_text(encoding="utf-8"))
    shots, missing = plan_shots(scenes, timing)
    outro = scenes.get("outro", 0)
    if outro:  # ecran de fin apres la voix (pour les elements "video suivante" de YouTube)
        end = timing["duration"]
        shots.append({"spec": {"endscreen": True, "channel": scenes.get("channel", "")}, "t0": end,
                      "t1": end + outro, "p": shots[-1]["p"], "key": "end", "cues": {}})
        timing["duration"] = end + outro
    if missing:
        print("ATTENTION, reperes introuvables :", "; ".join(missing))
    pools = load_pools(vdir)
    finder = R.ImageFinder(work / "cache", offline)
    if not offline:
        world_polys()

    credits, jobs, report, prepared = {}, [], [], []
    for i, sh in enumerate(shots):
        spec = dict(sh["spec"])
        spec["_i"] = i
        assets = {}
        for field, key in (("pick", "img"), ("bg", "bg"), ("pick0", "img0"), ("pick1", "img1")):
            ref = spec.get(field)
            if not ref or not isinstance(ref, str):
                continue
            cand = resolve(pools, ref)
            pic = finder.fetch(cand) if cand else None
            if not pic and cand:  # nouvel essai apres une pause (Wikimedia limite les telechargements)
                import time
                time.sleep(6)
                pic = finder.fetch(cand)
            if pic:
                assets[key] = pic["file"]
                credits[cand["id"]] = cand
            else:
                print(f"   photo manquante pour le plan {i} ({ref})")
        if isinstance(spec.get("clip"), str):
            cand = resolve(pools, spec["clip"])
            if cand:
                f = work / "clips" / (hashlib.md5(cand["url"].encode()).hexdigest()
                                      + Path(urllib.parse.urlparse(cand["url"]).path).suffix)
                f.parent.mkdir(parents=True, exist_ok=True)
                if f.exists() or R.download(cand["url"], f):
                    assets["clip"] = str(f)
                    spec["_clipdur"] = cand.get("duration", 10)
                    credits[cand["id"]] = cand
            if "clip" not in assets:
                print(f"   video manquante pour le plan {i} ({spec['clip']})")
        if isinstance(spec.get("collage"), list):
            for k, ref in enumerate(spec["collage"]):
                cand = resolve(pools, ref)
                pic = finder.fetch(cand) if cand else None
                if pic:
                    assets[f"img{k}"] = pic["file"]
                    credits[cand["id"]] = cand
                else:
                    print(f"   photo manquante pour le plan {i} ({ref})")
        if isinstance(spec.get("screen"), str):
            sidx = vdir / "screens" / "index.json"
            meta = json.loads(sidx.read_text()).get(spec["screen"]) if sidx.exists() else None
            if meta:
                assets["screen"] = str(vdir / "screens" / meta["file"])
                spec["_screen"] = meta
                credits["screen:" + spec["screen"]] = {"id": "screen:" + spec["screen"], "title": meta["domain"],
                                                      "author": meta["domain"], "license": "screenshot (commentary)",
                                                      "page": meta["url"], "url": meta["url"], "source": "Screenshot"}
            else:
                print(f"   capture manquante pour le plan {i} ({spec['screen']})")
        if "split" in spec:
            spec.setdefault("pick0", spec["split"][0])
            spec.setdefault("pick1", spec["split"][1])
            for k in (0, 1):
                cand = resolve(pools, spec["split"][k])
                pic = finder.fetch(cand) if cand else None
                if pic:
                    assets[f"img{k}"] = pic["file"]
                    credits[cand["id"]] = cand
        dur = sh["t1"] - sh["t0"]
        out = work / "shots2" / f"{i:04d}.mp4"
        report.append({"i": i, "key": sh["key"], "kind": kind_of(spec)[0], "t0": round(sh["t0"], 2),
                       "dur": round(dur, 2), "cues": {k: v for k, v in sh["cues"].items() if k != "_w"}})
        prepared.append((i, spec, dur, sh, assets, out))

    # fond des cartes de texte : la photo ou la video la plus proche, floutee (plus de fond vide)
    stills = {}
    for i, spec, dur, sh, assets, out in prepared:
        if assets.get("img"):
            stills[i] = assets["img"]
        elif assets.get("clip"):
            jpg = work / "clips" / f"still_{i:04d}.jpg"
            if not jpg.exists():
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{spec.get('start', 0) + 1:.2f}",
                                "-i", assets["clip"], "-frames:v", "1", str(jpg)], check=False)
            if jpg.exists():
                stills[i] = str(jpg)
    # cartes de profondeur des vraies photos (effet 3D)
    if scenes.get("parallax", False) and not preview:
        try:
            import depth as DEPTH
            pics = [a["img"] for i, spec, dur, sh, a, out in prepared
                    if a.get("img") and kind_of(spec)[0] == "img" and not spec.get("flat")]
            dmap = DEPTH.compute(pics)
            for i, spec, dur, sh, a, out in prepared:
                if a.get("img") and str(a["img"]) in dmap and kind_of(spec)[0] == "img" and not spec.get("flat"):
                    a["depth"] = dmap[str(a["img"])]
            print(f"profondeur : {len(dmap)} photos")
        except Exception as err:
            print("profondeur impossible :", err)
    palette = sorted(scenes.get("palette", []), key=lambda x: x[0])
    for i, spec, dur, sh, assets, out in prepared:
        near = sorted(stills, key=lambda j: (abs(j - i), j > i))
        if near:
            assets["ctx"] = stills[near[0]]
        if scenes.get("theme"):
            spec["_theme"] = scenes["theme"]
        for start_p, col in palette:
            if sh["p"] >= start_p:
                spec["_tint"] = col
        if "hf" in spec:
            (work / "hf").mkdir(exist_ok=True)
            assets["hf_out"] = str((work / "hf" / f"{i:04d}_{W}x{H}.mp4").resolve())
        if VERT:
            if sh["key"] != "end" and any(x["from"] <= sh["p"] <= x["to"] for x in scenes.get("shorts", [])) \
                    and (only is None or i in only):
                jobs.append((spec, dur, sh["cues"], assets, work / "shots_v" / f"{i:04d}.mp4",
                             0.5 if preview else 1.0))
        elif only is None or i in only:
            jobs.append((spec, dur, sh["cues"], assets, out, 0.5 if preview else 1.0))

    print(f"{len(shots)} plans, duree moyenne {timing['duration'] / len(shots):.1f} s")
    workers = max(1, (os.cpu_count() or 2))
    with ProcessPoolExecutor(workers) as ex:
        for k, done in enumerate(ex.map(render_shot, jobs)):
            if k % 10 == 0:
                print(f"  plan {k + 1}/{len(jobs)} fait")
    if only is not None:
        return
    if VERT:   # un fichier muet par Short, cale sur les memes plans que la video longue
        for x in scenes.get("shorts", []):
            idx = [i for i, sh in enumerate(shots) if sh["key"] != "end" and x["from"] <= sh["p"] <= x["to"]]
            lst = work / f"list_v_{x['key']}.txt"
            lst.write_text("".join(f"file '{(work / 'shots_v' / f'{i:04d}.mp4').resolve()}'\n" for i in idx))
            R.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                   str(work / f"vshort_{x['key']}.mp4")])
            # photo de la miniature du Short : celle choisie, sinon la 1re vraie photo du passage
            ref = x.get("cover") or next((shots[i]["spec"].get("pick") for i in idx
                                          if str(shots[i]["spec"].get("pick", "")).startswith("real:")), None)
            cover = None
            if ref:
                cand = resolve(pools, ref)
                if ref.startswith("clips:") and cand:
                    f = work / "clips" / (hashlib.md5(cand["url"].encode()).hexdigest()
                                          + Path(urllib.parse.urlparse(cand["url"]).path).suffix)
                    f.parent.mkdir(parents=True, exist_ok=True)
                    pic = {"file": str(f)} if (f.exists() or R.download(cand["url"], f)) else None
                else:
                    pic = finder.fetch(cand) if cand else None
                cover = str(Path(pic["file"]).resolve()) if pic else None
                if cover and Path(cover).suffix.lower() in (".mp4", ".mov", ".webm", ".mkv"):
                    still = work / f"cover_still_{x['key']}.jpg"
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", cover, "-frames:v", "1",
                                    "-q:v", "2", str(still)], check=False)
                    cover = str(still.resolve()) if still.exists() else None
            (work / f"vshort_{x['key']}.json").write_text(json.dumps({"t0": shots[idx[0]]["t0"], "cover": cover}))
            print(f"Short vertical {x['key']} : {len(idx)} plans")
        return

    # assemblage
    lst = work / "list2.txt"
    lst.write_text("".join(f"file '{(work / 'shots2' / f'{i:04d}.mp4').resolve()}'\n" for i in range(len(shots))))
    silent = work / "silent2.mp4"
    R.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
           str(silent)])

    # musique + bruitages
    bed = work / "bed.wav"
    audio_fx.build_bed(scenes, shots, timing["duration"], bed)
    voice = ROOT / "audio" / f"{name}.mp3"
    final = work / f"{name}.mp4"
    mix = ("[0:a]apad,asplit=2[v1][v2];"
           "[1:a]aformat=channel_layouts=stereo,volume=1.0[m];"
           "[m][v1]sidechaincompress=threshold=0.025:ratio=5:attack=25:release=450[md];"
           "[v2]aformat=channel_layouts=stereo[vs];"
           "[vs][md]amix=inputs=2:normalize=0[mx];"
           "[mx]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    R.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(bed), "-i", str(silent),
           "-filter_complex", mix, "-map", "2:v", "-map", "[a]", "-t", f"{timing['duration']:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(scenes.get("crf", 22)), "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(final)])

    # sous-titres a importer dans YouTube (pas incrustes)
    srt = vdir / f"{name}.srt"
    write_srt(timing["words"], srt)
    lines = ["# Credits images", "", "Images sous licence libre (domaine public, CC0 ou CC BY).", "",
             "Carte : Natural Earth (domaine public). Musique et bruitages : crees pour cette video.", ""]
    for c in credits.values():
        lines.append(f"- \"{c['title']}\" by {c['author']} ({c['license']}), {c['source']}: {c['page']}")
    (vdir / "credits.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (vdir / "shots.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    if scenes.get("thumbnail"):
        spec = scenes["thumbnail"]
        cand = resolve(pools, spec["pick"]) if spec.get("pick") else None
        pic = finder.fetch(cand) if cand else None
        R.make_thumbnail(spec, finder, vdir / "thumbnail.png", pic=pic)
    for k, spec in enumerate(scenes.get("thumbnails", []), 1):
        cand = resolve(pools, spec["pick"]) if spec.get("pick") else None
        pic = finder.fetch(cand) if cand else None
        make_thumb(spec, pic["file"] if pic else None, vdir / f"thumbnail_{k}.png")
    write_youtube_text(scenes, shots, vdir)
    print(f"Video prete : {final}")


def make_thumb(spec, photo, out):
    """Miniatures 1280x720 : "crash" (fleche qui chute) ou "photo" (photo + gros texte)."""
    tw, th = 1280, 720
    img = Image.new("RGB", (tw, th), (11, 15, 26))
    d = ImageDraw.Draw(img)
    if photo:
        p = R.cover(Image.open(photo).convert("RGB"), tw, th)
        p = Image.blend(p, Image.new("RGB", p.size, (0, 0, 0)), spec.get("dark", 0.35))
        img.paste(p, (0, 0))
        d = ImageDraw.Draw(img)
    if spec.get("style") == "crash":
        pts = [tuple(p) for p in spec.get("path", [(470, 270), (640, 300), (790, 250), (980, 470), (1130, 590)])]
        d.line(pts, fill=(232, 36, 66), width=30, joint="curve")
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ang = math.atan2(yb - ya, xb - xa)
        tip = (xb + 40 * math.cos(ang), yb + 40 * math.sin(ang))
        left = (xb + 50 * math.cos(ang + 2.4), yb + 50 * math.sin(ang + 2.4))
        right = (xb + 50 * math.cos(ang - 2.4), yb + 50 * math.sin(ang - 2.4))
        d.polygon([tip, left, right], fill=(232, 36, 66))
    big = ImageFont.truetype(R.FONT_ANTON, spec.get("size", 170))
    for line in spec.get("lines", []):
        txt, col = rich_color(line["text"])
        x, y = line.get("x", 60), line.get("y", 60)
        f = ImageFont.truetype(R.FONT_ANTON, line.get("size", spec.get("size", 170)))
        d.text((x + 6, y + 8), txt, font=f, fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=tuple(line.get("color", col)), stroke_width=line.get("stroke", 0),
               stroke_fill=(0, 0, 0))
    img.save(out)


def write_youtube_text(scenes, shots, vdir):
    """Chapitres YouTube + description complete, a copier-coller."""
    def stamp(x):
        x = int(x)
        return f"{x // 60:02d}:{x % 60:02d}"

    chapters = [(0.0, "Intro")]
    for sh in shots:
        s = sh["spec"]
        name = s.get("chapter") or (s.get("title") if "chapter" in str(s.get("kicker", "")).lower() else None)
        if name and "bars" not in s and sh["t0"] - chapters[-1][0] >= 10:
            chapters.append((sh["t0"], name))
    lines = ["# Pour YouTube", "", "## Titres possibles", ""]
    lines += [f"- {t}" for t in scenes.get("titles", [scenes.get("title", "")])]
    lines += ["", "## Description (a copier-coller)", "", scenes.get("description", "").strip(), "",
              "Chapters:"]
    lines += [f"{stamp(t)} {n}" for t, n in chapters]
    src = vdir / "description.md"
    if src.exists():
        txt = src.read_text(encoding="utf-8")
        if "Sources:" in txt:
            part = txt.split("Sources:", 1)[1].split("\n## ", 1)[0].strip()
            lines += ["", "Sources:", part]
    cred = vdir / "credits.md"
    authors = []
    if cred.exists():  # version courte des credits (la description YouTube est limitee a 5000 caracteres)
        for l in cred.read_text(encoding="utf-8").splitlines():
            m = re.match(r'- ".*" by (.*) \((.*?)\), ', l)
            if m:
                a = re.sub(r"\s+", " ", m.group(1)).strip()[:40]
                if a and a.lower() not in ("unknown", "") and a not in authors:
                    authors.append(a)
    lines += ["", "Photos and footage (CC BY, CC0, public domain) via Wikimedia Commons and Flickr, by: "
              + ", ".join(authors) + ". Map: Natural Earth."]
    lines += ["", "Narration: AI voice (Kokoro). Music and sound effects: original.", "",
              "## Tags", "", ", ".join(scenes.get("tags", []))]
    (vdir / "youtube.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_srt(words, out):
    def ts(x):
        h, m = int(x // 3600), int(x % 3600 // 60)
        s = x % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}"

    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["w"] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if (w["w"].endswith((".", "?", "!")) or len(text) > 60 or not nxt
                or (nxt and nxt["s"] - w["e"] > 0.5)):
            lines.append(cur)
            cur = []
    out.write_text("".join(
        f"{k + 1}\n{ts(l[0]['s'])} --> {ts(l[-1]['e'] + 0.1)}\n{' '.join(x['w'] for x in l)}\n\n"
        for k, l in enumerate(lines)), encoding="utf-8")


if __name__ == "__main__":
    main()
