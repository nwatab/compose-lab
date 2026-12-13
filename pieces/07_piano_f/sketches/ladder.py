"""左手のはしご（段1〜5）の見本。旋律は本人の1〜2小節目（F F G｜A♭）を5回くり返し、
和音は i（F A♭ C）のまま。左手の型の中身だけを段1→5と変える。強さは全部同じ（型の違いだけを聴く）。
これは聴き比べ用の見本で、曲の本文ではない。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout, expressions
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
MEL = k.MEL_F2[:2]
H = lambda s: s.split()
STEPS = [  # 1小節＝16音
    ("段1 全部2度（隣の音）",          H("A-3 G3 F3 G3 F3 G3 F3 G3") * 2),
    ("段2 2度と3度が混ざる",            H("A-3 G3 F3 G3 A-3 C4 A-3 G3") * 2),
    ("段3 全部3度（和音の音）",          H("A-3 F3 C3 F3 C3 F3 C3 F3") * 2),
    ("段4 和音の音で1オクターブ以上",      H("F2 C3 F3 A-3 C4 A-3 F3 C3") * 2),
    ("段5 2オクターブを上下",            H("F1 C2 F2 A-2 C3 F3 A-3 C4 A-3 F3 C3 A-2 F2 C2 A-1 C2")),
]
rh, lh = stream.Part(), stream.Part()
rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
num = 0
for label, cell in STEPS:
    for b in range(2):
        num += 1
        mr, ml = stream.Measure(number=num), stream.Measure(number=num)
        if num == 1:
            mm = tempo.MetronomeMark(number=96); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
        if b == 0:
            t = expressions.TextExpression(label); t.placement = "above"; mr.insert(0, t)
        for nm, ql in MEL[b]:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        for nm in cell:
            n = note.Note(nm, quarterLength=0.25); n.volume.velocity = 52; ml.append(n)
        rh.append(mr); lh.append(ml)
for p in (rh, lh):
    p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
s.metadata = metadata.Metadata(title="左手のはしご 見本（段1〜5、和音は i のまま）", composer="")
print(render(s, Path("out"), "sketch07_ladder"))
