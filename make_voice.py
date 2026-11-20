"""
Transforme chaque script texte de scripts/ en fichier audio MP3 dans audio/,
avec la voix Kokoro (open source, licence Apache 2.0).

- Un script deja transforme (son MP3 existe deja) est ignore.
- Pour refaire un audio : supprimer son MP3 dans audio/, ou lancer l'action
  a la main en donnant le nom du script.
- Une ligne vide entre deux paragraphes = une petite pause dans la voix.
"""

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
    return [
        p for p in sorted(SCRIPTS.glob("*.txt"))
        if not (AUDIO / f"{p.stem}.mp3").exists()
    ]


def make_audio(pipeline: KPipeline, script: Path) -> Path:
    text = script.read_text(encoding="utf-8").strip()
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    pause = np.zeros(int(SAMPLE_RATE * PAUSE_SECONDS), dtype=np.float32)

    pieces = []
    for i, paragraph in enumerate(paragraphs, 1):
        print(f"  paragraphe {i}/{len(paragraphs)}")
        plain = paragraph.replace("\n", " ")
        # Kokoro decoupe lui-meme les paragraphes trop longs.
        try:
            chunks = [np.asarray(a, dtype=np.float32)
                      for _, _, a in pipeline(apply_pronunciations(plain), voice=VOICE, speed=SPEED)]
        except Exception as err:  # prononciation refusee : on relit le texte tel quel
            print(f"    prononciation ignoree ({err})")
            chunks = [np.asarray(a, dtype=np.float32)
                      for _, _, a in pipeline(plain, voice=VOICE, speed=SPEED)]
        pieces.extend(chunks)
        pieces.append(pause)

    wav_path = AUDIO / f"{script.stem}.wav"
    mp3_path = AUDIO / f"{script.stem}.mp3"
    sf.write(wav_path, np.concatenate(pieces), SAMPLE_RATE)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
         "-codec:a", "libmp3lame", "-b:a", "192k", str(mp3_path)],
        check=True,
    )
    wav_path.unlink()
    seconds = sum(len(p) for p in pieces) / SAMPLE_RATE
    print(f"  -> {mp3_path.name} ({seconds / 60:.1f} min)")
    return mp3_path


def main() -> None:
    forced = (sys.argv[1] if len(sys.argv) > 1 else "").strip() or None
    todo = scripts_to_do(forced)
    if not todo:
        print("Rien a faire : tous les scripts ont deja leur audio.")
        return
    AUDIO.mkdir(exist_ok=True)
    pipeline = KPipeline(lang_code="a")  # "a" = anglais americain
    for script in todo:
        print(f"Voix pour {script.name} (voix {VOICE})")
        make_audio(pipeline, script)


if __name__ == "__main__":
    main()
