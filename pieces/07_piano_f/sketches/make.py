"""本人の旋律スケッチ（8小節）を、和音なしでそのまま鳴らす。「タ」の位置だけ2通り。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef
from lib.render import render

# (音, 4分音符いくつ分)。本人のメモのまま。1.5ぶ音符＝付点4分音符、8ぶ音符＝8分音符
A = [  # 版a：書いたとおり。「タ」（8分音符）は4拍目の裏 → 次の小節の頭へ食い込む
    [("F4", 2), ("F4", 1.5), ("G4", 0.5)], [("G#4", 4)],
    [("G4", 2), ("G4", 1.5), ("A4", 0.5)], [("A#4", 4)],
    [("C5", 2), ("B4", 2)], [("B-4", 1), ("B-4", 1), ("A4", 2)],
    [("B4", 2), ("A4", 2)], [("A-4", 1), ("A-4", 1), ("G4", 2)],
]
B = [  # 版b：「タ」を4拍目の頭に置く（4分音符＋4分音符）
    [("F4", 2), ("F4", 1), ("G4", 1)], [("G#4", 4)],
    [("G4", 2), ("G4", 1), ("A4", 1)], [("A#4", 4)],
] + A[4:]

# 版c：1〜4小節は版aのリズム、5〜8小節を書き直し（本人）。テンポを上げる
# 「ドーシーBb（8分で数えて）」＝ド(4分) シ(4分) B♭(2分)。6小節目の B♭ は打ち直す
C = A[:4] + [
    [("C5", 2), ("B4", 1.5), ("B-4", 0.5)], [("B-4", 2), ("A-4", 2)],   # 1〜4と同じリズム（2・1.5・0.5｜2・2）
    [("B4", 2), ("B-4", 1.5), ("A-4", 0.5)], [("A-4", 2), ("G4", 2)],
]
BPM = {"a": 72, "b": 72, "c": 96}

for name, bars in (("a", A), ("b", B), ("c", C)):
    p = stream.Part(); p.insert(0, instrument.Piano())
    for i, bb in enumerate(bars):
        m = stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=BPM[name]); mm.placement = "above"
            m.append([clef.TrebleClef(), key.Key("C"), meter.TimeSignature("4/4"), mm])
        for nm, ql in bb:
            m.append(note.Note(nm, quarterLength=ql))
        p.append(m)
    p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([p])
    s.metadata = metadata.Metadata(title=f"旋律スケッチ（版{name}）", composer="")
    print(render(s, Path("out"), f"sketch07_{name}"))
