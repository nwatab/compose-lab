"""終止の四六を試す：1〜7小節目は決定済みの左手（F・F・E♭×5）。
8小節目 前半 i₆⁴（低音C、上にF・A♭）→ 後半 V（低音C、上にE・G）。
8小節目の型は和音の音だけの分散和音（本人の例「GECECECE」の形：上・中・下・中・下・中・下・中）。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
MEL = k.MEL_F2
HALF = [0, 1, 2, 1, 2, 1, 2, 1]
F, Eb = ["A-3", "G3", "F3"], ["G3", "F3", "E-3"]
I64, V = ["A-3", "F3", "C3"], ["G3", "E3", "C3"]
LH = [(F, F), (F, F), (Eb, Eb), (Eb, Eb), (Eb, Eb), (Eb, Eb), (Eb, Eb), (I64, V)]
rh, lh = stream.Part(), stream.Part()
rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
for i, halves in enumerate(LH):
    mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
    if i == 0:
        mm = tempo.MetronomeMark(number=96); mm.placement = "above"
        mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
        ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
    for nm, ql in MEL[i]:
        n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
    for h, three in enumerate(halves):
        for j in HALF:
            n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52
            if i == 7 and j == 0:
                n.lyric = "i₆⁴" if h == 0 else "V"
            ml.append(n)
    if i == 6:   # 本人の案：7小節目の最後の音を F→G（E♭–F を E♭–G に）。8小節目頭の A♭ へ半音で入る
        ml.notes[-1].pitch.nameWithOctave = "G3"
    rh.append(mr); lh.append(ml)
for p in (rh, lh):
    p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
s.metadata = metadata.Metadata(title="終止の四六＋7小節目の最後を E♭–G に", composer="")
print(render(s, Path("out"), "sketch07_cad64_b7"))
