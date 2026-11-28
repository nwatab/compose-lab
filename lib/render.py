"""music21 の Score を MusicXML / MIDI / PDF / MP3 に書き出す。

PDF と MP3 は外部ツールがあれば作る（なければ飛ばす）。
- PDF: MuseScore（mscore / mscore3 / MuseScore4）
- MP3: fluidsynth + GM サウンドフォント + ffmpeg
"""
import os
import shutil
import subprocess
from pathlib import Path

SOUNDFONTS = [
    os.environ.get("SOUNDFONT", ""),
    "/usr/share/sounds/sf2/FluidR3_GM.sf2",
    "/usr/share/soundfonts/FluidR3_GM.sf2",
    "/opt/homebrew/share/soundfonts/default.sf2",
]


def _musescore():
    for name in ("mscore", "mscore3", "musescore", "musescore3", "mscore4portable"):
        if shutil.which(name):
            return shutil.which(name)
    mac = "/Applications/MuseScore 4.app/Contents/MacOS/mscore"
    return mac if os.path.exists(mac) else None


def render(score, out_dir: Path, name: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    xml = out_dir / f"{name}.musicxml"
    mid = out_dir / f"{name}.mid"
    # 譜面用：再生専用のテンポ変化（hideObjectOnPrint）を取り除く。MIDI には残す
    import copy
    from music21 import tempo
    from .realize import full_beams
    printable = full_beams(copy.deepcopy(score).makeNotation())
    for mm in list(printable.recurse().getElementsByClass(tempo.MetronomeMark)):
        if mm.style.hideObjectOnPrint:
            mm.activeSite.remove(mm)
    printable.write("musicxml", fp=str(xml))
    score.write("midi", fp=str(mid))
    made = [xml, mid]

    ms = _musescore()
    if ms:
        pdf = out_dir / f"{name}.pdf"
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
        subprocess.run([ms, "-o", str(pdf), str(xml)], env=env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if pdf.exists():
            made.append(pdf)

    sf = next((s for s in SOUNDFONTS if s and os.path.exists(s)), None)
    if sf and shutil.which("fluidsynth") and shutil.which("ffmpeg"):
        wav, mp3 = out_dir / f"{name}.wav", out_dir / f"{name}.mp3"
        subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-F", str(wav), "-r", "44100", sf, str(mid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if wav.exists():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                            "-codec:a", "libmp3lame", "-q:a", "3", str(mp3)])
            wav.unlink()
            if mp3.exists():
                made.append(mp3)
    return made

