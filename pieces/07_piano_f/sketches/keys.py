"""調の聴き比べ：本人の旋律（版c）の下に、本人の左手の型「EDCDCDCD EDCDCDCD」を
主音の上の短調（3・2・1・2…）に直して、8小節ずっと同じ位置で鳴らす（＝一点にとどまる）。
  f  : へ短調。旋律は元の高さ（主音Fから始まる）
  c  : ハ短調。旋律は元の高さ（4度Fから始まり、属音Gで終わる）
  cs : 嬰ハ短調。旋律を長3度下げる（主音C#から始まる＝へ短調と同じ関係で低く暗く）
"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render

MEL_FLAT = [  # 版c の旋律。G#→A♭、A#→B♭ と短調の綴りにする
    [("F4", 2), ("F4", 1.5), ("G4", 0.5)], [("A-4", 4)],
    [("G4", 2), ("G4", 1.5), ("A4", 0.5)], [("B-4", 4)],
    [("C5", 2), ("B4", 1.5), ("B-4", 0.5)], [("B-4", 2), ("A-4", 2)],
    [("B4", 2), ("B-4", 1.5), ("A-4", 0.5)], [("A-4", 2), ("G4", 2)],
]
# 本人の修正（へ短調に決定）：6小節目後半 A♭→A、7〜8小節目は B♭ から半音階で下がる（B♭ A A♭｜A♭ G）。
# 7小節目の最後と8小節目の頭は同じ A♭（打ち直し）
MEL_F2 = MEL_FLAT[:4] + [
    [("B4", 2), ("B-4", 1.5), ("A4", 0.5)], [("A4", 2), ("A-4", 2)],   # 本人の修正：5小節目も B から半音階で下がる
    [("B-4", 2), ("A4", 1.5), ("A-4", 0.5)], [("A-4", 2), ("G4", 2)],
]
MEL_CS = [  # 同じ旋律を長3度下（F→C#）
    [("C#4", 2), ("C#4", 1.5), ("D#4", 0.5)], [("E4", 4)],
    [("D#4", 2), ("D#4", 1.5), ("E#4", 0.5)], [("F#4", 4)],
    [("G#4", 2), ("G4", 1.5), ("F#4", 0.5)], [("F#4", 2), ("E4", 2)],
    [("G4", 2), ("F#4", 1.5), ("E4", 0.5)], [("E4", 2), ("D#4", 2)],
]
# 本人の型 E D C D C D C D を短調に（第3音・第2音・主音）
CELL = [0, 1, 2, 1, 2, 1, 2, 1] * 2
VERSIONS = {
    "f2": ("へ短調（6〜8小節を修正）", key.Key("f"), MEL_F2, ["A-3", "G3", "F3"]),
    "f":  ("へ短調",   key.Key("f"),  MEL_FLAT, ["A-3", "G3", "F3"]),
    "c":  ("ハ短調",   key.Key("c"),  MEL_FLAT, ["E-3", "D3", "C3"]),
    "cs": ("嬰ハ短調", key.Key("c#"), MEL_CS,   ["E3", "D#3", "C#3"]),
}
BPM = 96

ONLY = sys.argv[1:]
for tag, (title, k, mel, three) in VERSIONS.items():
    if ONLY and tag not in ONLY: continue
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, bb in enumerate(mel):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=BPM); mm.placement = "above"
            mr.append([clef.TrebleClef(), k, meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key(k.tonic, k.mode), meter.TimeSignature("4/4")])
        for nm, ql in bb:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        for j in CELL:
            n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52; ml.append(n)
        rh.append(mr); lh.append(ml)
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh])
    s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=f"調の聴き比べ：{title}", composer="")
    print(render(s, Path("out"), f"sketch07_key_{tag}"))
