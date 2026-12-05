"""Rend un modele d'animation HTML (dossier hf/) en video MP4, image par image.

Meme principe que HyperFrames : la page expose __render(t), on avance le temps,
on fait une capture, et ffmpeg assemble les images.

python render_hf.py <modele> <sortie.mp4> <duree> <largeur> <hauteur> '<json donnees>'
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FPS = 30


def chrome_path():
    for p in (os.environ.get("CHROME_PATH"), shutil.which("google-chrome"), shutil.which("chromium"),
              shutil.which("chromium-browser")):
        if p:
            return p
    return None


def render(template, out, dur, w, h, data=None, cues=None, theme=None, fps=FPS, alpha=False):
    from playwright.sync_api import sync_playwright
    params = {"w": w, "h": h, "dur": dur, "data": data or {}, "cues": cues or {}, "theme": theme or {}}
    url = (ROOT / "hf" / f"{template}.html").as_uri() + "#" + urllib.parse.quote(json.dumps(params))
    n = max(1, int(round(dur * fps)))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if alpha:   # images PNG transparentes -> video avec canal alpha (qtrle)
        enc = ["-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-", "-c:v", "qtrle",
               "-pix_fmt", "argb", "-r", str(fps), str(out)]
    else:
        enc = ["-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264",
               "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps), str(out)]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error"] + enc, stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        kw = {"args": ["--allow-file-access-from-files", "--disable-web-security", "--font-render-hinting=none",
                       "--force-color-profile=srgb"]}
        exe = chrome_path()
        if exe:
            kw["executable_path"] = exe
        browser = pw.chromium.launch(**kw)
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        page.goto(url)
        page.wait_for_function("window.__ready === true", timeout=30000)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(150)
        for i in range(n):
            page.evaluate(f"window.__render({i / fps:.4f})")
            ff.stdin.write(page.screenshot(type="png", omit_background=True) if alpha
                           else page.screenshot(type="jpeg", quality=94))
        browser.close()
    ff.stdin.close()
    ff.wait()
    return out


if __name__ == "__main__":
    tpl, out, dur, w, h = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    data = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
    render(tpl, out, dur, w, h, data.get("data", data), data.get("cues"), data.get("theme"))
    print(out)
