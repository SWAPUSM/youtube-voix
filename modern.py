"""
Graphiques "modernes" pour le moteur motion.py (panneaux en verre, fiches, organigramme,
jauge de profondeur, citations, dossier secret, etiquettes de nom).

Chaque classe recoit le module motion (M) pour reutiliser ses outils (texte, collage, fonds).
Les nouveaux plans s'utilisent dans scenes.json :
  {"profile": {...}, "img": true, "pick": "real:x:0"}   fiche personne (photo + nom + faits)
  {"org": {...}}                                         qui possede quoi (boites reliees)
  {"depth": {...}}                                       descente dans l'ocean, compteur de metres
  {"quote": "...", "by": "..."}                          citation qui s'ecrit mot par mot
  {"file": {...}}                                        dossier secret tape a la machine + tampon
  {"img": true, "tag": {"name", "role"}}                 etiquette de nom sur une photo
  {"stat": {...}}                                        gros chiffre dans un panneau en verre + photo
"""

import functools
import math
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).parent
FONT_SERIF = str(ROOT / "fonts" / "CrimsonText-SemiBold.ttf")
FONT_ITAL = str(ROOT / "fonts" / "CrimsonText-Italic.ttf")
FONT_MONO = str(ROOT / "fonts" / "AnonymousPro-Bold.ttf")
FONT_UI = str(ROOT / "fonts" / "Inter-Medium.otf")
FONT_UIB = str(ROOT / "fonts" / "Inter-Bold.otf")


# ================================================================ outils de dessin

@functools.lru_cache(maxsize=64)
def rr_mask(w, h, r):
    """Masque de rectangle a coins arrondis (float 0-1)."""
    w, h, r = int(w), int(h), int(max(1, min(r, w // 2, h // 2)))
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255


def panel(frame, x0, y0, x1, y1, alpha=1.0, tint=(8, 12, 20), dark=0.55, radius=26, border=None, bw=3,
          blur=22):
    """Panneau "verre depoli" : le fond est floute et assombri sous un rectangle arrondi."""
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    if alpha <= 0.002 or x1 - x0 < 4 or y1 - y0 < 4:
        return
    w, h = x1 - x0, y1 - y0
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    m = rr_mask(w, h, radius)[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0][..., None] * alpha
    roi = frame[fy0:fy1, fx0:fx1]
    small = cv2.resize(roi, (max(1, roi.shape[1] // 4), max(1, roi.shape[0] // 4)), interpolation=cv2.INTER_AREA)
    glass = cv2.resize(cv2.GaussianBlur(small, (0, 0), blur / 4), (roi.shape[1], roi.shape[0]))
    c = np.array(tint, np.float32) / 255
    glass = glass * (1 - dark) + c * dark
    # leger reflet en haut du panneau
    grad = np.linspace(0.06, 0.0, roi.shape[0], dtype=np.float32)[:, None, None]
    glass = glass + grad
    roi[:] = roi * (1 - m) + glass * m
    if border:
        inner = np.zeros((h, w), np.float32)
        inner[bw:h - bw, bw:w - bw] = rr_mask(w - 2 * bw, h - 2 * bw, max(1, radius - bw))
        ring = (rr_mask(w, h, radius) - inner)[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0][..., None] * alpha
        col = np.array(border, np.float32)[:3] / 255
        roi[:] = roi * (1 - ring) + col * ring


def line(frame, x0, y0, x1, y1, col, width=3, alpha=1.0):
    if alpha <= 0:
        return
    c = tuple(float(v) / 255 for v in col[:3])
    if alpha >= 0.99:
        cv2.line(frame, (int(x0), int(y0)), (int(x1), int(y1)), c, int(width), cv2.LINE_AA)
        return
    H, W = frame.shape[:2]
    pad = int(width) + 2
    xa, xb = max(0, int(min(x0, x1)) - pad), min(W, int(max(x0, x1)) + pad)
    ya, yb = max(0, int(min(y0, y1)) - pad), min(H, int(max(y0, y1)) + pad)
    if xb <= xa or yb <= ya:
        return
    roi = frame[ya:yb, xa:xb]
    over = roi.copy()
    cv2.line(over, (int(x0) - xa, int(y0) - ya), (int(x1) - xa, int(y1) - ya), c, int(width), cv2.LINE_AA)
    roi[:] = roi * (1 - alpha) + over * alpha


@functools.lru_cache(maxsize=32)
def _halo(r):
    n = int(r * 16) | 1
    m = np.zeros((n, n), np.float32)
    cv2.circle(m, (n // 2, n // 2), int(r * 3), 1.0, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), r * 1.5)


def glow_dot(frame, x, y, r, col, alpha=1.0):
    """Point lumineux : le halo est calcule une fois puis colle (rapide)."""
    H, W = frame.shape[:2]
    c = np.array(col[:3], np.float32) / 255
    h = _halo(int(r))
    n = h.shape[0]
    x0, y0 = int(x) - n // 2, int(y) - n // 2
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    if fx1 > fx0 and fy1 > fy0:
        frame[fy0:fy1, fx0:fx1] += h[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0, None] * c * 0.6 * alpha
    cv2.circle(frame, (int(x), int(y)), int(r), tuple(float(v) for v in c), -1, cv2.LINE_AA)


def photo_card(photo, w, h, zoom, fx=0.5, fy=0.5):
    """Recadre une Photo du moteur en vignette w x h (float RGB), sans deformation ni effet miroir."""
    w, h = int(w), int(h)
    sh, sw = photo.img.shape[:2]
    scale = max(w / sw, h / sh) * zoom
    vw, vh = w / scale, h / scale
    cx = min(max(fx * sw, vw / 2), sw - vw / 2)
    cy = min(max(fy * sh, vh / 2), sh - vh / 2)
    Mt = np.float32([[scale, 0, w / 2 - scale * cx], [0, scale, h / 2 - scale * cy]])
    return cv2.warpAffine(photo.img, Mt, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


@functools.lru_cache(maxsize=512)
def word_sprite(text, font_path, size, color=(255, 255, 255), shadow=True):
    """Un mot sur une ligne de base fixe (tous les mots d'une ligne restent alignes)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(font_path, size)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(probe.textlength(text, font=f)) + 24
    h = int(size * 1.45)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = int(size * 1.08)
    if shadow:
        d.text((14, base + 4), text, font=f, fill=(0, 0, 0, 150), anchor="ls")
    d.text((12, base), text, font=f, fill=tuple(color) + (255,), anchor="ls")
    return np.array(img)


def paste(frame, img, x0, y0, alpha=1.0, radius=0):
    H, W = frame.shape[:2]
    h, w = img.shape[:2]
    x0, y0 = int(x0), int(y0)
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0 or alpha <= 0:
        return
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    if radius:
        m = rr_mask(w, h, radius)[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0][..., None] * alpha
    else:
        m = alpha
    roi = frame[fy0:fy1, fx0:fx1]
    roi[:] = roi * (1 - m) + sub * m


@functools.lru_cache(maxsize=32)
def _shadow_mask(w, h, radius, spread):
    pad = spread * 2
    m = np.zeros((h + pad * 2, w + pad * 2), np.float32)
    m[pad:pad + h, pad:pad + w] = rr_mask(w, h, radius)
    return cv2.GaussianBlur(m, (0, 0), spread / 2)


def soft_shadow(frame, x0, y0, x1, y1, radius=26, strength=0.55, spread=30):
    H, W = frame.shape[:2]
    if strength <= 0.002:
        return
    pad = spread * 2
    m = _shadow_mask(int(x1 - x0), int(y1 - y0), radius, spread) * strength
    h, w = m.shape
    X0, Y0 = int(x0 - pad), int(y0 - pad + spread * 0.4)
    fx0, fy0, fx1, fy1 = max(0, X0), max(0, Y0), min(W, X0 + w), min(H, Y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    frame[fy0:fy1, fx0:fx1] *= 1 - m[fy0 - Y0:fy1 - Y0, fx0 - X0:fx1 - X0][..., None]


def install(M):
    """Ajoute les nouveaux plans au moteur M (module motion)."""
    W, H = M.W, M.H
    V = M.VERT
    ease_out, prog, back_out, ease_in_out = M.ease_out, M.prog, M.back_out, M.ease_in_out
    text_sprite, blit, rect = M.text_sprite, M.blit, M.rect

    def accent():
        return tuple(M.RED)

    def gold():
        return tuple(M.YELLOW)

    def kicker_text(f, text, x, y, t, start, col=None, align="left"):
        p = ease_out(prog(t, start, 0.4))
        if p <= 0:
            return 0
        k = text_sprite(text.upper(), FONT_UIB, 34, col or gold(), shadow=False)
        # espacement des lettres : on etire un peu
        k = cv2.resize(k, (int(k.shape[1] * 1.12), k.shape[0]), interpolation=cv2.INTER_AREA)
        cx = x + k.shape[1] / 2 if align == "left" else x
        blit(f, k, cx - 30 * (1 - p), y, alpha=p)
        return k.shape[1]

    # ------------------------------------------------------------ etiquette de nom sur photo
    def draw_tag(f, tag, t, start=0.35):
        p = ease_out(prog(t, start, 0.5))
        if p <= 0:
            return
        name = text_sprite(tag["name"], FONT_SERIF, 76, (255, 255, 255), shadow=False, align="left", max_w=1100)
        role = text_sprite(tag.get("role", ""), FONT_UI, 36, (215, 220, 230), shadow=False, align="left",
                           max_w=1100) if tag.get("role") else None
        w = max(name.shape[1], role.shape[1] if role is not None else 0) + 70
        h = name.shape[0] + (role.shape[0] - 10 if role is not None else 0) + 20
        x0, y1 = (60, 1330) if V else (80, H - 120)
        y0 = y1 - h
        panel(f, x0, y0 + 20 * (1 - p), x0 + w * (0.6 + 0.4 * p), y1 + 20 * (1 - p), alpha=p, dark=0.5)
        rect(f, x0, y0 + 18 + 20 * (1 - p), x0 + 6, y1 - 18 + 20 * (1 - p), accent(), p)
        pn = ease_out(prog(t, start + 0.12, 0.4))
        blit(f, name, x0 + 34 + name.shape[1] / 2, y0 + 10 + name.shape[0] / 2 + 20 * (1 - p), alpha=pn)
        if role is not None:
            pr = ease_out(prog(t, start + 0.25, 0.4))
            blit(f, role, x0 + 36 + role.shape[1] / 2, y0 + name.shape[0] - 6 + role.shape[0] / 2 + 20 * (1 - p),
                 alpha=pr)

    M.draw_tag = draw_tag

    # ------------------------------------------------------------ fiche personne
    class ProfileShot(M.Shot):
        """Photo dans un cadre a gauche, nom en grand, faits qui arrivent quand la voix les dit."""

        def setup(self):
            self.photo = M.Photo(self.assets.get("img"))
            self.blur = M.Photo(self.assets.get("img"), blur=True)

        def frame_v(self, t, pr, u, f):
            return profile_v(self, t, pr, u, f)

        def frame(self, t):
            pr = self.s["profile"]
            u = t / max(self.dur, 0.1)
            f = M.kenburns(self.blur, "in", u)
            f *= 0.7
            if V:
                return self.frame_v(t, pr, u, f)
            # cadre photo
            pw, ph = 620, 780
            x0, y0 = 170, (H - ph) / 2
            p = ease_out(prog(t, 0.0, 0.6))
            yy = y0 + 60 * (1 - p)
            soft_shadow(f, x0, yy, x0 + pw, yy + ph, strength=0.6 * p)
            img = photo_card(self.photo, pw, ph, 1.08 + 0.08 * u, pr.get("fx", 0.5), pr.get("fy", 0.4))
            paste(f, img, x0, yy, alpha=p, radius=22)
            # bordure fine doree
            pr_ = ease_out(prog(t, 0.3, 0.5))
            if pr_ > 0:
                cv2.rectangle(f, (int(x0 - 14), int(yy - 14)), (int(x0 + pw + 14), int(yy + ph + 14)),
                              tuple(c / 255 * pr_ for c in gold()), 2, cv2.LINE_AA)
            # textes a droite
            tx = x0 + pw + 110
            kicker_text(f, pr.get("kicker", ""), tx, 300, t, 0.25) if pr.get("kicker") else None
            name = text_sprite(pr["name"], FONT_SERIF, pr.get("size", 128), (255, 255, 255), align="left",
                               max_w=W - tx - 120)
            pn = ease_out(prog(t, 0.35, 0.6))
            blit(f, name, tx + name.shape[1] / 2 - 20, 300 + 30 + name.shape[0] / 2 + 40 * (1 - pn), alpha=pn)
            ly = 300 + 30 + name.shape[0] + 10
            pl = ease_in_out(prog(t, 0.6, 0.6))
            rect(f, tx, ly, tx + 420 * pl, ly + 4, gold(), 1)
            y = ly + 50
            for k, fact in enumerate(pr.get("facts", [])):
                st = self.cue(f"f{k}", 0.9 + 0.45 * k)
                pf = ease_out(prog(t, st, 0.45))
                txt, col = M.rich_color(fact)
                col = gold() if col != M.WHITE else (225, 230, 240)
                s = text_sprite(txt, FONT_UI, 46, col, align="left", max_w=W - tx - 140)
                if pf > 0:
                    glow_dot(f, tx + 8, y + s.shape[0] / 2 - 2, 6, gold(), pf)
                    blit(f, s, tx + 40 + s.shape[1] / 2 - 20 + 30 * (1 - pf), y + s.shape[0] / 2, alpha=pf)
                y += s.shape[0] + 6
            return f

    def profile_v(self, t, pr, u, f):
        """Vertical : la photo en haut, le nom et les faits en dessous."""
        pw, ph = 440, 440
        x0, y0 = (W - pw) / 2, 450
        p = ease_out(prog(t, 0.0, 0.6))
        yy = y0 + 60 * (1 - p)
        soft_shadow(f, x0, yy, x0 + pw, yy + ph, strength=0.6 * p)
        img = photo_card(self.photo, pw, ph, 1.08 + 0.08 * u, pr.get("fx", 0.5), pr.get("fy", 0.4))
        paste(f, img, x0, yy, alpha=p, radius=22)
        pr_ = ease_out(prog(t, 0.3, 0.5))
        if pr_ > 0:
            cv2.rectangle(f, (int(x0 - 14), int(yy - 14)), (int(x0 + pw + 14), int(yy + ph + 14)),
                          tuple(c / 255 * pr_ for c in gold()), 2, cv2.LINE_AA)
        tx = 90
        y = y0 + ph + 50
        name = text_sprite(pr["name"], FONT_SERIF, min(pr.get("size", 128), 110), (255, 255, 255), max_w=W - 140)
        pn = ease_out(prog(t, 0.35, 0.6))
        blit(f, name, W / 2, y + name.shape[0] / 2 + 30 * (1 - pn), alpha=pn)
        y += name.shape[0] - 10
        pl = ease_in_out(prog(t, 0.6, 0.6))
        rect(f, W / 2 - 200 * pl, y, W / 2 + 200 * pl, y + 4, gold(), 1)
        y += 30
        for k, fact in enumerate(pr.get("facts", [])):
            st = self.cue(f"f{k}", 0.9 + 0.45 * k)
            pf = ease_out(prog(t, st, 0.45))
            txt, col = M.rich_color(fact)
            col = gold() if col != M.WHITE else (225, 230, 240)
            s = text_sprite(txt, FONT_UI, 42, col, align="left", max_w=W - tx - 120)
            if pf > 0:
                glow_dot(f, tx + 8, y + s.shape[0] / 2 - 2, 6, gold(), pf)
                blit(f, s, tx + 40 + s.shape[1] / 2 - 20 + 30 * (1 - pf), y + s.shape[0] / 2, alpha=pf)
            y += s.shape[0] + 2
        return f

    # ------------------------------------------------------------ organigramme de propriete
    class OrgShot(M.Shot):
        def frame_v(self, t):
            """Vertical : la boite du haut, puis les boites empilees reliees par une tige a gauche."""
            o = self.s["org"]
            f = self.bg(t)
            f *= 0.75
            kids = o.get("kids", [])
            n = max(1, len(kids))
            kh, kgap = 110, 24
            top_h = 170
            nos = o.get("none", [])
            total = top_h + 70 + n * kh + (n - 1) * kgap + 62 * len(nos)
            ty0 = max(560, min(H / 2 - total / 2 + 20, 1200 - total))
            if o.get("title"):
                kicker_text(f, o["title"], W / 2, ty0 - 50, t, 0.05, align="center")
            tx0, tx1 = 70, W - 70
            pt = ease_out(prog(t, self.cue("top", 0.2), 0.5))
            soft_shadow(f, tx0, ty0, tx1, ty0 + top_h, strength=0.5 * pt)
            panel(f, tx0, ty0 + 30 * (1 - pt), tx1, ty0 + top_h + 30 * (1 - pt), alpha=pt, border=gold(), dark=0.65)
            nm = text_sprite(o["top"], FONT_SERIF, 70, (255, 255, 255), max_w=tx1 - tx0 - 40)
            blit(f, nm, W / 2, ty0 + 72 + 30 * (1 - pt), alpha=pt)
            if o.get("top_sub"):
                sb = text_sprite(o["top_sub"], FONT_UI, 30, gold(), shadow=False, max_w=tx1 - tx0 - 40)
                blit(f, sb, W / 2, ty0 + 145 + 30 * (1 - pt), alpha=pt)
            spine = 110
            ky = ty0 + top_h + 70
            for k, kid in enumerate(kids):
                st = self.cue(f"k{k}", pt and (0.8 + 0.4 * k))
                pk = ease_out(prog(t, st, 0.5))
                y0 = ky + k * (kh + kgap)
                cy = y0 + kh / 2
                pl = ease_in_out(prog(t, st - 0.25, 0.4))
                if pl > 0:
                    ya = ty0 + top_h if k == 0 else cy - kh - kgap
                    line(f, spine, ya, spine, ya + (cy - ya) * pl, gold(), 3)
                    if pl >= 1:
                        line(f, spine, cy, spine + 60 * pk, cy, gold(), 3)
                        glow_dot(f, spine, cy, 6, gold(), pk)
                bx0 = spine + 60
                panel(f, bx0, y0 + 20 * (1 - pk), W - 70, y0 + kh + 20 * (1 - pk), alpha=pk,
                      border=(120, 130, 150) if not kid.get("highlight") else gold(), dark=0.6)
                lb = text_sprite(kid["label"], FONT_SERIF, 60, (255, 255, 255), max_w=W - 70 - bx0 - 40)
                blit(f, lb, (bx0 + W - 70) / 2, cy - (12 if kid.get("sub") else 0) + 20 * (1 - pk), alpha=pk)
                if kid.get("sub"):
                    sb = text_sprite(kid["sub"], FONT_UI, 28, (190, 198, 214), shadow=False, max_w=W - 70 - bx0 - 40)
                    blit(f, sb, (bx0 + W - 70) / 2, cy + 36 + 20 * (1 - pk), alpha=pk)
            y = ky + n * (kh + kgap) + 20
            for k, x in enumerate(nos):
                s_ = text_sprite(x, FONT_UIB, 42, (240, 242, 248), shadow=True)
                st = self.cue(f"n{k}", 1.6 + 0.4 * k)
                pn = ease_out(prog(t, st, 0.3))
                px = ease_in_out(prog(t, st + 0.25, 0.3))
                blit(f, s_, W / 2, y + 20 * (1 - pn), alpha=pn * (1 - 0.45 * px))
                if px > 0:
                    rect(f, W / 2 - s_.shape[1] / 2 - 10, y - 4, W / 2 - s_.shape[1] / 2 - 10 + (s_.shape[1] + 20) * px,
                         y + 5, (215, 45, 55), 1)
                y += 62
            return f

        def frame(self, t):
            if V:
                return self.frame_v(t)
            o = self.s["org"]
            f = self.bg(t)
            f *= 0.75
            if o.get("title"):
                kicker_text(f, o["title"], W / 2, 120, t, 0.05, align="center")
            # boite du haut
            top_w, top_h = 1120, 210
            tx0, ty0 = (W - top_w) / 2, 190
            pt = ease_out(prog(t, self.cue("top", 0.2), 0.5))
            soft_shadow(f, tx0, ty0, tx0 + top_w, ty0 + top_h, strength=0.5 * pt)
            panel(f, tx0, ty0 + 30 * (1 - pt), tx0 + top_w, ty0 + top_h + 30 * (1 - pt), alpha=pt, border=gold(),
                  dark=0.65)
            nm = text_sprite(o["top"], FONT_SERIF, 74, (255, 255, 255), max_w=top_w - 40)
            blit(f, nm, W / 2, ty0 + 78 + 30 * (1 - pt), alpha=pt)
            if o.get("top_sub"):
                sb = text_sprite(o["top_sub"], FONT_UI, 34, gold(), shadow=False)
                blit(f, sb, W / 2, ty0 + 160 + 30 * (1 - pt), alpha=pt)
            kids = o.get("kids", [])
            n = max(1, len(kids))
            kw, kh = 520, 150
            gap = 120
            total = n * kw + (n - 1) * gap
            ky = 540
            bus_y = ky - 70
            for k, kid in enumerate(kids):
                st = self.cue(f"k{k}", pt and (0.8 + 0.4 * k))
                pk = ease_out(prog(t, st, 0.5))
                cx = (W - total) / 2 + k * (kw + gap) + kw / 2
                # liaison qui se dessine
                pl = ease_in_out(prog(t, st - 0.25, 0.4))
                if pl > 0:
                    line(f, W / 2, ty0 + top_h, W / 2, ty0 + top_h + (bus_y - ty0 - top_h) * min(1, pl * 2),
                         gold(), 3)
                    if pl > 0.5:
                        q = (pl - 0.5) * 2
                        line(f, W / 2, bus_y, W / 2 + (cx - W / 2) * q, bus_y, gold(), 3)
                    if pl >= 1:
                        line(f, cx, bus_y, cx, bus_y + (ky - bus_y) * pk, gold(), 3)
                        glow_dot(f, cx, bus_y, 6, gold(), pk)
                panel(f, cx - kw / 2, ky + 30 * (1 - pk), cx + kw / 2, ky + kh + 30 * (1 - pk), alpha=pk,
                      border=(120, 130, 150) if not kid.get("highlight") else gold(), dark=0.6)
                lb = text_sprite(kid["label"], FONT_SERIF, 70, (255, 255, 255), max_w=kw - 40)
                blit(f, lb, cx, ky + 62 + 30 * (1 - pk), alpha=pk)
                if kid.get("sub"):
                    sb = text_sprite(kid["sub"], FONT_UI, 30, (190, 198, 214), shadow=False, max_w=kw - 40)
                    blit(f, sb, cx, ky + 118 + 30 * (1 - pk), alpha=pk)
            # ce qui n'existe pas : barre
            nos = o.get("none", [])
            if nos:
                y = 820
                total_w = 0
                sps = [text_sprite(x, FONT_UIB, 54, (240, 242, 248), shadow=True) for x in nos]
                total_w = sum(s.shape[1] for s in sps) + 90 * (len(sps) - 1)
                x = (W - total_w) / 2
                for k, s in enumerate(sps):
                    st = self.cue(f"n{k}", 1.6 + 0.4 * k)
                    pn = ease_out(prog(t, st, 0.3))
                    px = ease_in_out(prog(t, st + 0.25, 0.3))
                    blit(f, s, x + s.shape[1] / 2, y + 20 * (1 - pn), alpha=pn * (1 - 0.45 * px))
                    if px > 0:
                        rect(f, x - 10, y - 4, x - 10 + (s.shape[1] + 20) * px, y + 5, (215, 45, 55), 1)
                    x += s.shape[1] + 90
            return f

    # ------------------------------------------------------------ descente dans l'ocean
    class DepthShot(M.Shot):
        def frame(self, t):
            d = self.s["depth"]
            to = d.get("to", 10916)
            land = self.cue("count", 2.4) + 0.3
            length = max(1.0, min(land - 0.1, self.dur * 0.85))
            p = M.ease_in_out(prog(t, 0.1, length))
            depth = to * p
            # couleur de l'eau : bleu clair -> noir
            k = depth / max(to, 1)
            top = np.array([30, 120, 170], np.float32) / 255 * (1 - k) ** 1.6
            bot = np.array([2, 10, 22], np.float32) / 255 * (1 - k * 0.7)
            grad = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            f = np.broadcast_to(top * (1 - grad) + bot * grad, (H, W, 3)).copy()
            # particules qui montent (on descend)
            rnd = np.random.default_rng(5)
            pts = rnd.uniform(0, 1, (90, 3))
            for x, y, s in pts:
                yy = (y * H - depth * 0.35 * (0.5 + s)) % H
                a = 0.15 + 0.25 * s
                cv2.circle(f, (int(x * W), int(yy)), int(1 + 2 * s), (a, a * 1.1, a * 1.2), -1, cv2.LINE_AA)
            # regle graduee a droite
            rx = W - 260
            step = 1000
            px_per_m = 0.32
            for m in range(0, int(to) + 2 * step, step):
                yy = H / 2 + (m - depth) * px_per_m
                if -40 < yy < H + 40:
                    rect(f, rx, yy - 1, rx + 50, yy + 2, (200, 210, 225), 0.8)
                    lab = text_sprite(f"{m:,} m", FONT_UI, 30, (200, 210, 225), shadow=False)
                    blit(f, lab, rx + 70 + lab.shape[1] / 2, yy)
                for sm in range(1, 5):
                    y2 = yy + sm * step / 5 * px_per_m
                    if 0 < y2 < H:
                        rect(f, rx, y2 - 1, rx + 22, y2 + 1, (150, 160, 175), 0.6)
            rect(f, rx - 4, 0, rx - 1, H, (200, 210, 225), 0.5)
            # repere Everest
            ev = d.get("mark")
            if ev:
                yy = H / 2 + (ev["at"] - depth) * px_per_m
                if -40 < yy < H + 40:
                    line(f, 160, yy, rx - 20, yy, gold(), 2, 0.9)
                    lab = text_sprite(ev["label"], FONT_UIB, 38, gold(), shadow=False)
                    blit(f, lab, 170 + lab.shape[1] / 2, yy - 34)
            # le vehicule (point lumineux) au centre
            glow_dot(f, rx - 120, H / 2, 10, (255, 230, 160), 1)
            line(f, rx - 120, H / 2, rx - 4, H / 2, (255, 230, 160), 2, 0.7)
            # compteur
            txt = f"{depth:,.0f} m"
            col = gold() if p >= 0.999 else (255, 255, 255)
            spr = text_sprite.__wrapped__(txt, M.R.FONT_ANTON, 210, col, max_w=1400)
            cxd = (W - 260) / 2 if V else 640
            if V and spr.shape[1] > W - 300:
                spr = cv2.resize(spr, (int(W - 300), int(spr.shape[0] * (W - 300) / spr.shape[1])))
            blit(f, spr, cxd, H / 2 - 20)
            if d.get("kicker"):
                kicker_text(f, d["kicker"], cxd, H / 2 - 190, t, 0.1, align="center")
            if d.get("sub") and p > 0.98:
                ps = ease_out(prog(t, 0.1 + length, 0.4))
                s = text_sprite(d["sub"], FONT_UI, 46, (225, 230, 240), shadow=False, max_w=1000)
                blit(f, s, cxd, H / 2 + 140 + 20 * (1 - ps), alpha=ps)
            return f

    # ------------------------------------------------------------ citation
    class QuoteShot(M.Shot):
        def frame(self, t):
            f = self.bg(t)
            f *= 0.55
            text = self.s["quote"]
            toks = text.split()
            size = self.s.get("size", 92 if len(text) < 70 else 76)
            maxw = W - 200 if V else 1400
            # mise en lignes
            sps = [word_sprite(w, FONT_ITAL, size) for w in toks]
            gap = int(size * 0.22) - 24
            lines, cur, cw = [], [], 0
            for i, sp in enumerate(sps):
                if cur and cw + gap + sp.shape[1] > maxw:
                    lines.append(cur)
                    cur, cw = [], 0
                cur.append(i)
                cw += (gap if len(cur) > 1 else 0) + sp.shape[1]
            if cur:
                lines.append(cur)
            lh = int(size * 1.25)
            total = lh * len(lines)
            y = H / 2 - total / 2 - 20
            times = M.WordsShot.word_times(self, toks, self.cue("w0", 0.25))
            # guillemet geant
            pq = ease_out(prog(t, 0.0, 0.5))
            q = text_sprite("“", FONT_SERIF, 400, gold(), shadow=False)
            blit(f, q, (W - maxw) / 2 - 40, y - 40, alpha=0.9 * pq, scale=0.8 + 0.2 * pq)
            for ln in lines:
                x = (W - maxw) / 2 + 60
                for i in ln:
                    sp = sps[i]
                    pw = prog(t, times[i], 0.25)
                    blit(f, sp, x + sp.shape[1] / 2, y + lh / 2 + 18 * (1 - ease_out(pw)), alpha=ease_out(pw) * 0.97)
                    x += sp.shape[1] + gap
                y += lh
            if self.s.get("by"):
                pb = ease_out(prog(t, self.cue("by", min(times[-1] + 0.4, self.dur * 0.6)), 0.5))
                rect(f, (W - maxw) / 2 + 60, y + 40, (W - maxw) / 2 + 60 + 80 * pb, y + 44, gold(), 1)
                b = text_sprite(self.s["by"].upper(), FONT_UIB, 34, gold(), shadow=False)
                blit(f, b, (W - maxw) / 2 + 170 + b.shape[1] / 2, y + 42, alpha=pb)
            return f

    # ------------------------------------------------------------ dossier secret
    class FileShot(M.Shot):
        def setup(self):
            rnd = np.random.default_rng(11)
            pw, ph = (W - 80, 1000) if V else (1180, 860)
            paper = np.ones((ph, pw, 3), np.float32) * np.array([0.93, 0.89, 0.78], np.float32)
            noise = rnd.normal(0, 0.025, (ph // 4, pw // 4, 1)).astype(np.float32)
            paper += cv2.resize(noise, (pw, ph))[..., None]
            yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
            d = np.sqrt(((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2)
            paper *= (1 - 0.18 * np.clip(d - 0.5, 0, 1))[..., None]
            self.paper = np.clip(paper, 0, 1)

        def frame(self, t):
            fl = self.s["file"]
            f = self.bg(t)
            f *= 0.45
            pw, ph = self.paper.shape[1], self.paper.shape[0]
            p = ease_out(prog(t, 0.0, 0.6))
            card = self.paper.copy()
            # en-tete
            hdr = text_sprite(fl.get("header", ""), FONT_MONO, 40, (60, 50, 40), shadow=False, align="left")
            Mx = M  # noqa
            def put(img, spr, x, y, a=1.0):
                h, w = spr.shape[:2]
                x0, y0 = int(x), int(y)
                if x0 + w > img.shape[1] or y0 + h > img.shape[0]:
                    w2, h2 = min(w, img.shape[1] - x0), min(h, img.shape[0] - y0)
                    spr = spr[:h2, :w2]
                    h, w = h2, w2
                if w <= 0 or h <= 0:
                    return
                s = spr.astype(np.float32) / 255
                al = s[..., 3:4] * a
                img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - al) + s[..., :3] * al
            put(card, hdr, 60, 40)
            cv2.line(card, (70, 120), (pw - 70, 120), (0.35, 0.3, 0.25), 2, cv2.LINE_AA)
            y = 160
            for k, ln in enumerate(fl.get("lines", [])):
                st = self.cue(f"l{k}", 0.5 + 0.9 * k)
                txt, col = M.rich_color(ln)
                n = int(len(txt) * clamp01((t - st) / max(0.25, len(txt) * 0.035)))
                if n <= 0:
                    y += 80
                    continue
                spr = text_sprite.__wrapped__(txt[:n], FONT_MONO, 50, (35, 30, 28), shadow=False, align="left",
                                              max_w=pw - 140)
                if col != M.WHITE and n >= len(txt):
                    # surligneur
                    ph_ = ease_out(prog(t, st + len(txt) * 0.035, 0.35))
                    x1 = 60 + (spr.shape[1] - 30) * ph_
                    over = card.copy()
                    cv2.rectangle(over, (60, y + 22), (int(x1), y + spr.shape[0] - 18), (0.95, 0.35, 0.35), -1)
                    card = card * 0.55 + over * 0.45 if ph_ > 0 else card
                put(card, spr, 60, y)
                y += spr.shape[0] + 10
            # tampon
            if fl.get("stamp"):
                st = self.cue("stamp", self.dur * 0.6)
                ps = prog(t, st, 0.22)
                if ps > 0:
                    sp = text_sprite(fl["stamp"].upper(), M.R.FONT_ANTON, 120, (200, 30, 40), shadow=False)
                    pad = 26
                    sc = np.zeros((sp.shape[0] + pad, sp.shape[1] + pad * 2, 4), np.uint8)
                    cv2.rectangle(sc, (6, 6), (sc.shape[1] - 7, sc.shape[0] - 7), (200, 30, 40, 255), 10)
                    sc[pad // 2:pad // 2 + sp.shape[0], pad:pad + sp.shape[1]] = np.maximum(
                        sc[pad // 2:pad // 2 + sp.shape[0], pad:pad + sp.shape[1]], sp)
                    R_ = cv2.getRotationMatrix2D((sc.shape[1] / 2, sc.shape[0] / 2), -12, 1.0)
                    sc = cv2.warpAffine(sc, R_, (sc.shape[1], sc.shape[0]))
                    scale = 1.6 - 0.6 * ease_out(ps)
                    sc2 = cv2.resize(sc, (int(sc.shape[1] * scale), int(sc.shape[0] * scale)))
                    x = pw - sc2.shape[1] - 50
                    yb = ph - sc2.shape[0] - 40
                    if x > 0 and yb > 0:
                        put(card, sc2, x, yb, min(1, ps * 2) * 0.85)
            # carte posee legerement de travers
            ang = -2.5 + 1.5 * (1 - p)
            cx, cy = W / 2, H / 2 + 80 * (1 - p)
            big = np.zeros((H, W, 3), np.float32)
            mask = np.zeros((H, W), np.float32)
            Mt = cv2.getRotationMatrix2D((pw / 2, ph / 2), ang, 0.98 + 0.02 * p)
            Mt[0, 2] += cx - pw / 2
            Mt[1, 2] += cy - ph / 2
            big = cv2.warpAffine(card, Mt, (W, H), flags=cv2.INTER_LINEAR)
            mask = cv2.warpAffine(np.ones((ph, pw), np.float32), Mt, (W, H))
            small = cv2.resize(mask, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            sh = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H)) * 0.6 * p
            f *= 1 - np.roll(np.roll(sh, 18, 0), 10, 1)[..., None]
            m = (mask * p)[..., None]
            f[:] = f * (1 - m) + big * m
            return f

    def clamp01(x):
        return max(0.0, min(1.0, x))

    # ------------------------------------------------------------ chiffre dans un panneau de verre
    class StatShot(M.Shot):
        """Photo plein ecran qui bouge + panneau en verre avec un gros chiffre qui defile."""

        def setup(self):
            self.photo = M.Photo(self.assets.get("img") or self.assets.get("ctx"))

        def frame(self, t):
            st = self.s["stat"]
            u = t / max(self.dur, 0.1)
            f = M.kenburns(self.photo, self.s.get("move", "in"), u)
            f *= 0.8
            side = st.get("side", "left")
            pw, ph = (W - 100, 520) if V else (860, 520)
            x0 = 50 if V else (120 if side == "left" else W - 120 - pw)
            y0 = (H - ph) / 2
            p = ease_out(prog(t, 0.1, 0.5))
            soft_shadow(f, x0, y0, x0 + pw, y0 + ph, strength=0.5 * p)
            panel(f, x0, y0 + 30 * (1 - p), x0 + pw, y0 + ph + 30 * (1 - p), alpha=p, border=(255, 255, 255),
                  bw=2, dark=0.5)
            if st.get("kicker"):
                kicker_text(f, st["kicker"], x0 + 60, y0 + 80, t, 0.25)
            land = self.cue("count", 0.6) + 0.3
            pc = M.ease_out_expo(prog(t, 0.2, max(0.6, land - 0.2)))
            v = st.get("from", 0) + (st["to"] - st.get("from", 0)) * pc
            txt = M.fmt_number(v, st)
            spr = text_sprite.__wrapped__(txt, M.R.FONT_ANTON, st.get("size", 190), gold(), max_w=pw - 80,
                                          align="left")
            blit(f, spr, x0 + 50 + spr.shape[1] / 2, y0 + ph / 2 - 10, alpha=p)
            if st.get("sub"):
                ps = ease_out(prog(t, land, 0.4))
                s = text_sprite(st["sub"], FONT_UI, 44, (235, 238, 245), shadow=False, max_w=pw - 120,
                                align="left")
                blit(f, s, x0 + 62 + s.shape[1] / 2, y0 + ph - 110 + 15 * (1 - ps), alpha=ps)
            M.draw_source(f, self.s.get("source"), t)
            return f

    return [("profile", ProfileShot), ("org", OrgShot), ("depth", DepthShot), ("quote", QuoteShot),
            ("file", FileShot), ("stat", StatShot)]
