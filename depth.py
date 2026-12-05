"""Cartes de profondeur des photos (pour l'effet 3D / parallaxe), avec Depth Anything V2 (libre, Apache 2.0).

Chaque photo recoit un fichier <photo>.depth.npy (2400x1350, 0 = loin, 1 = pres),
cadre exactement comme dans motion.Photo.
"""
from pathlib import Path

import numpy as np
from PIL import Image

import render as R

MODEL = "depth-anything/Depth-Anything-V2-Small-hf"
_pipe = None


def depth_path(photo):
    return Path(str(photo) + ".depth.npy")


def compute(photos):
    """Calcule les cartes manquantes. Renvoie {photo: chemin .npy} pour celles qui existent."""
    global _pipe
    out = {}
    todo = []
    for p in dict.fromkeys(str(x) for x in photos if x):
        if not Path(p).exists():
            continue
        dp = depth_path(p)
        if dp.exists():
            out[p] = str(dp)
        else:
            todo.append(p)
    if not todo:
        return out
    try:
        if _pipe is None:
            from transformers import pipeline
            _pipe = pipeline("depth-estimation", model=MODEL, device=-1)
    except Exception as err:
        print("profondeur indisponible :", err)
        return out
    for k, p in enumerate(todo):
        try:
            im = R.cover(Image.open(p).convert("RGB"), 2400, 1350)
            res = _pipe(im.resize((1036, 583)))
            d = np.array(res["predicted_depth"]).astype(np.float32).squeeze()
            d = np.array(Image.fromarray(d).resize((2400, 1350), Image.BICUBIC))
            lo, hi = np.percentile(d, 2), np.percentile(d, 98)
            d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)
            np.save(depth_path(p), d.astype(np.float16))
            out[p] = str(depth_path(p))
        except Exception as err:
            print("  profondeur ratee pour", Path(p).name, err)
        if k % 10 == 0:
            print(f"  profondeur {k + 1}/{len(todo)}")
    return out
