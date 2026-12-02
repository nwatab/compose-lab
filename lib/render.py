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
    # MIDI 用：声部ごとに1本の線へ平らにしてから、タイでつないだ音を1つの長い音にまとめる。
    # （小節の中の Voice のままだとタイがまとまらず、タイの先で打ち直して「ダーン、ダーン」と聞こえる）
    from music21 import stream as m21stream
    playable = m21stream.Score()
    for pi, part in enumerate(score.parts):
        nvoice = max((len(m.voices) for m in part.getElementsByClass(m21stream.Measure)), default=0) or 1
        for vi in range(nvoice):
            line = m21stream.Part()
            for inst in part.recurse().getElementsByClass("Instrument")[:1]:
                line.insert(0, copy.deepcopy(inst))
            if pi == 0 and vi == 0:
                for mm in part.recurse().getElementsByClass(tempo.MetronomeMark):
                    line.insert(mm.getOffsetInHierarchy(score), copy.deepcopy(mm))
            for m in part.getElementsByClass(m21stream.Measure):
                src = m.voices[vi] if m.voices else (m if vi == 0 else None)
                if src is None or (m.voices and len(m.voices) <= vi):
                    continue
                for n in src.notesAndRests:
                    if n.isRest:
                        continue
                    line.insert(float(m.offset + n.offset), copy.deepcopy(n))
            line.stripTies(inPlace=True, matchByPitch=True)
            playable.insert(0, line)
    playable.write("midi", fp=str(mid))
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
            # 先頭に0.5秒の無音を足す：Web の再生プレイヤーは最初の瞬間を取りこぼしやすく、1音目がこもって聞こえるため
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                            "-af", "adelay=500:all=1",
                            "-codec:a", "libmp3lame", "-q:a", "3", str(mp3)])
            wav.unlink()
            if mp3.exists():
                made.append(mp3)
    return made

