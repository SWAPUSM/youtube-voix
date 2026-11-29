"""
Transforme chaque script texte de scripts/ en fichier audio MP3 dans audio/,
avec la voix Kokoro (open source, licence Apache 2.0).

- Un script deja transforme (son MP3 existe deja) est ignore.
- Pour refaire un audio : supprimer son MP3 dans audio/, ou lancer l'action
  a la main en donnant le nom du script.
- Une ligne vide entre deux paragraphes = une petite pause dans la voix.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

VOICE = os.environ.get("VOICE", "am_michael")   # voix par defaut : Michael (homme americain)
SPEED = float(os.environ.get("SPEED", "1.0"))
SAMPLE_RATE = 24000
PAUSE_SECONDS = 0.45                             # pause entre deux paragraphes

# Prononciation des noms que la voix risque de mal lire (syntaxe Kokoro : [mot](/phonemes/)).
PRONUNCIATIONS = {
    "Shein's": "ʃˈiɪnz",
    "Shein": "ʃˈiɪn",
    "Xu": "ʃˈu",
    "Guangzhou": "ɡwˈɑŋʤˈO",
    "Nanjing": "nˈænʤˈɪŋ",
    "Yangtian": "jˈɑŋtjˈɛn",
    "Gleitze": "ɡlˈItsə",
    "Heiniger": "hˈInɪɡəɹ",
    "Bienne": "bjˈɛn",
    "Kulmbach": "kˈʊlmbɑk",
}

ROOT = Path(__file__).parent


def apply_pronunciations(text: str) -> str:
    for word in sorted(PRONUNCIATIONS, key=len, reverse=True):
        text = re.sub(
            rf"(?<![\w\[]){re.escape(word)}(?![\w\]])",
            f"[{word}](/{PRONUNCIATIONS[word]}/)",
            text,
        )
    return text


SCRIPTS = ROOT / "scripts"
AUDIO = ROOT / "audio"


def scripts_to_do(forced: str | None) -> list[Path]:
    if forced:
        path = SCRIPTS / forced
        if not path.suffix:
            path = path.with_suffix(".txt")
        if not path.exists():
            sys.exit(f"Script introuvable : {path}")
        return [path]
    todo = []
    for p in sorted(SCRIPTS.glob("*.txt")):
        js = AUDIO / f"{p.stem}.json"
        if not (AUDIO / f"{p.stem}.mp3").exists() or not js.exists():
            todo.append(p)
            continue
        try:  # le script a change depuis la derniere voix : on la refait
            if json.loads(js.read_text(encoding="utf-8")).get("script_hash") != script_hash(p):
                todo.append(p)
        except Exception:
            todo.append(p)
    return todo


def script_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:12]


def read_script(script: Path):
    """Lit le script. Lignes optionnelles en tete : '#voice: af_heart' et '#speed: 1.05'."""
    voice, speed, body = VOICE, SPEED, []
    for line in script.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#\s*(voice|speed)\s*:\s*(\S+)", line.strip())
        if m and not body:
            if m.group(1) == "voice":
                voice = m.group(2)
            else:
                speed = float(m.group(2))
            continue
        body.append(line)
    return "\n".join(body).strip(), voice, speed


_PIPELINES = {}


def get_pipeline(voice: str) -> KPipeline:
    lang = "b" if voice.startswith(("bf_", "bm_")) else "a"   # b = anglais britannique
    if lang not in _PIPELINES:
        _PIPELINES[lang] = KPipeline(lang_code=lang)
    return _PIPELINES[lang]


def run_pipeline(pipeline: KPipeline, text: str, offset: float, voice: str = None, speed: float = None):
    """Lit un texte et renvoie (morceaux audio, mots avec leurs temps)."""
    chunks, words = [], []
    t = offset
    for result in pipeline(text, voice=voice or VOICE, speed=speed or SPEED):
        audio = np.asarray(getattr(result, "audio", None) if hasattr(result, "audio") else result[2],
                           dtype=np.float32).reshape(-1)
        length = len(audio) / SAMPLE_RATE
        tokens = getattr(result, "tokens", None) or []
        timed = [tk for tk in tokens
                 if getattr(tk, "start_ts", None) is not None and getattr(tk, "end_ts", None) is not None]
        if any(re.search(r"\w", tk.text or "") for tk in timed):
            first = len(words)
            for tk in timed:
                if re.search(r"\w", tk.text or ""):
                    words.append({"w": tk.text, "s": round(t + tk.start_ts, 3), "e": round(t + tk.end_ts, 3)})
                elif len(words) > first:  # ponctuation : collee au mot precedent
                    words[-1]["w"] += tk.text
        else:  # pas de temps fournis : on repartit les mots selon leur longueur
            graphemes = result.graphemes if hasattr(result, "graphemes") else result[0]
            ws = re.sub(r"\[([^\]]+)\]\(/[^)]*/\)", r"\1", graphemes or "").split()
            total = sum(len(w) + 1 for w in ws) or 1
            cur = t
            for w in ws:
                d = length * (len(w) + 1) / total
                words.append({"w": w, "s": round(cur, 3), "e": round(cur + d, 3)})
                cur += d
        chunks.append(audio)
        t += length
    return chunks, words, t


def make_audio(pipeline, script: Path) -> Path:
    text, voice, speed = read_script(script)
    pipeline = get_pipeline(voice)
    print(f"  voix {voice}, vitesse {speed}")
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    pause = np.zeros(int(SAMPLE_RATE * PAUSE_SECONDS), dtype=np.float32)

    pieces, words, timing = [], [], []
    t = 0.0
    for i, paragraph in enumerate(paragraphs, 1):
        print(f"  paragraphe {i}/{len(paragraphs)}")
        plain = paragraph.replace("\n", " ")
        # reglages par paragraphe, ex. "{speed=0.95 before=0.4 pause=0.9} Texte..."
        opts = {}
        m = re.match(r"^\{([^}]*)\}\s*", plain)
        if m:
            plain = plain[m.end():]
            for kv in m.group(1).split():
                k, _, v = kv.partition("=")
                opts[k] = float(v)
        p_speed = opts.get("speed", speed)
        if opts.get("before"):
            pieces.append(np.zeros(int(SAMPLE_RATE * opts["before"]), dtype=np.float32))
            t += opts["before"]
        start = t
        # Kokoro decoupe lui-meme les paragraphes trop longs.
        try:
            chunks, ws, t = run_pipeline(pipeline, apply_pronunciations(plain), t, voice, p_speed)
        except Exception as err:  # prononciation refusee : on relit le texte tel quel
            print(f"    prononciation ignoree ({err})")
            chunks, ws, t = run_pipeline(pipeline, plain, start, voice, p_speed)
        pieces.extend(chunks)
        words.extend(ws)
        gap = opts.get("pause", PAUSE_SECONDS)
        pieces.append(np.zeros(int(SAMPLE_RATE * gap), dtype=np.float32))
        t += gap
        timing.append({"index": i, "text": plain, "start": round(start, 3), "end": round(t, 3)})

    wav_path = AUDIO / f"{script.stem}.wav"
    mp3_path = AUDIO / f"{script.stem}.mp3"
    sf.write(wav_path, np.concatenate(pieces), SAMPLE_RATE)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
         "-codec:a", "libmp3lame", "-b:a", "192k", str(mp3_path)],
        check=True,
    )
    wav_path.unlink()
    (AUDIO / f"{script.stem}.json").write_text(
        json.dumps({"duration": round(t, 3), "script_hash": script_hash(script), "voice": voice,
                    "paragraphs": timing, "words": words},
                   ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"  -> {mp3_path.name} ({t / 60:.1f} min, {len(words)} mots dates)")
    return mp3_path


def main() -> None:
    forced = (sys.argv[1] if len(sys.argv) > 1 else "").strip() or None
    todo = scripts_to_do(forced)
    if not todo:
        print("Rien a faire : tous les scripts ont deja leur audio.")
        return
    AUDIO.mkdir(exist_ok=True)
    pipeline = None
    for script in todo:
        print(f"Voix pour {script.name} (voix {VOICE})")
        make_audio(pipeline, script)


if __name__ == "__main__":
    main()
