"""B（変イ長調）の旋律 2案目（本人、2026-12-12）。全部4分音符、「-」は前の音をのばす。
本人の書いた並びをそのまま4拍ずつ区切り直したもの（本人「切るとこ間違えた、四分音符です」）。
最後の D♭ は、足りない1拍を補って10小節目の終わりまでのばした（Claudeの補い）。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef
from lib.render import render

TOKENS = ("Ab Ab Bb C Db C Db Bb - - - - Db C Db Bb C Db Db C Db Bb - - "
          "F Eb F Db Eb F F Eb F Db - - - - -").split()
TOKENS += ["-"] * (-len(TOKENS) % 4)        # 最後の小節を埋める
notes = []
for t in TOKENS:
    if t == "-": notes[-1][1] += 1
    else: notes.append([t.replace("b", "-") if len(t) > 1 else t, 1])
def octave(nm):  # A♭4〜G4 の範囲に置き、C・D♭・E♭・F は5
    return nm + ("4" if nm in ("A-", "B-") else "5")
p = stream.Part(); p.insert(0, instrument.Piano())
flat = stream.Part()
t0 = 0
for nm, ql in notes:
    n = note.Note(octave(nm), quarterLength=ql); n.volume.velocity = 60
    flat.insert(t0, n); t0 += ql
flat.makeMeasures(inPlace=True); flat.makeTies(inPlace=True)
for m in flat.getElementsByClass(stream.Measure): p.append(m)
ms = p.getElementsByClass(stream.Measure)
mm = tempo.MetronomeMark(number=86); mm.placement = "above"
for x in (mm, key.Key("A-"), meter.TimeSignature("4/4"), clef.TrebleClef()): ms[0].insert(0, x)
ms[-1].rightBarline = bar.Barline("final")
s = stream.Score([p]); s.metadata = metadata.Metadata(title="B 旋律 2案目（旋律だけ）", composer="")
print(render(s, Path("out"), "sketch07_bmel2"))
print(len(ms), [[(n.nameWithOctave, n.quarterLength, n.tie.type if n.tie else "") for n in m.notes] for m in ms])
