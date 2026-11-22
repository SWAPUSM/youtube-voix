"""Controle qualite d'un montage AVANT le rendu.

Usage : python qa.py shein        (lit scenes.json + audio/<nom>.json)
Signale :
  - deux plans de suite qui se ressemblent (meme type et meme style de texte)
  - plus de 3 cartes de texte de suite (texte sans vraie image)
  - un plan qui dure plus de 6 secondes (image figee trop longtemps)
  - une carte de texte dont le premier mot arrive tard (risque d'ecran vide)
  - la part du temps en vraies images plein ecran, et le rythme moyen
Code de sortie 1 si un probleme bloquant est trouve.
"""
import json
import sys
from pathlib import Path

import motion as M

TEXT_KINDS = {"words", "count", "title", "bars", "cols", "timeline", "boxes", "line", "phone"}
REAL_KINDS = {"img", "clip", "split", "map", "card", "collage", "screen", "news"}


def look(spec, i):
    kind = M.kind_of(spec)[0]
    if kind == "img" and spec.get("card"):
        kind = "card"
    style = M.big_style(dict(spec, _i=i)) if spec.get("big") else ("alt" if spec.get("_alt") else "")
    return kind, style


def main(name):
    vdir = Path("videos") / name
    scenes = json.loads((vdir / "scenes.json").read_text())
    timing = json.loads((Path("audio") / f"{name}.json").read_text())
    shots, missing = M.plan_shots(scenes, timing)
    problems, warnings = [], []
    if missing:
        problems.append(f"repères introuvables dans la voix : {missing[:5]}")
    prev, run, real, total = None, 0, 0.0, 0.0
    for i, sh in enumerate(shots):
        spec, dur = sh["spec"], sh["t1"] - sh["t0"]
        kind, style = look(spec, i)
        total += dur
        if kind in REAL_KINDS:
            real += dur
        cur = (kind, style)
        if cur == prev and kind not in ("clip",):
            warnings.append(f"{sh['t0']:6.1f}s plan {i}: même look que le précédent ({kind} {style})")
        prev = cur
        run = run + 1 if kind in TEXT_KINDS else 0
        if run > 3:
            problems.append(f"{sh['t0']:6.1f}s plan {i}: {run} cartes de texte de suite")
        if dur > 6 and kind not in ("clip", "endscreen", "line", "screen"):
            warnings.append(f"{sh['t0']:6.1f}s plan {i}: {dur:.1f}s sur un seul plan ({kind})")
        if kind == "words":
            obj = M.WordsShot(dict(spec, _i=i), dur, sh["cues"], {})
            first = spec["words"][0]
            text, _ = M.rich_color(first if isinstance(first, str) else first["text"])
            t0 = obj.word_times(text.split(), obj.cue("w0", 0.15))[0]
            if t0 > 1.2:
                warnings.append(f"{sh['t0']:6.1f}s plan {i}: premier mot à {t0:.1f}s (ligne en transparence)")
    print(f"{len(shots)} plans, un changement toutes les {total / max(1, len(shots)):.1f}s, "
          f"{100 * real / total:.0f}% du temps en vraies images")
    for w in warnings:
        print("  attention :", w)
    for p in problems:
        print("  PROBLEME  :", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
