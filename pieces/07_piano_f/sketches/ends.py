"""8小節目（前楽節の終わり）の左手の到着点を聴き比べる。
1〜7小節目は今の仮の左手（A♭ G F の型、一点にとどまる）のまま。8小節目だけ型の位置を変える。
旋律は本人の確定版（keys.MEL_F2）。型は本人の「3・2・1・2・1・2…」の16分音符。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)   # 旋律だけ借りる（書き出しはしない）
MEL = k.MEL_F2
CELL = [0, 1, 2, 1, 2, 1, 2, 1] * 2
BASE = ["A-3", "G3", "F3"]
ENDS = {
    "v":    ("8小節目 C・E♮（V＝半終止）", ["E3", "D3", "C3"]),
    "vmin": ("8小節目 C・E♭（短調のままの v）", ["E-3", "D3", "C3"]),
    "bvii": ("8小節目 E♭・G（♭VII＝変イ長調の側へ開く）", ["G3", "F3", "E-3"]),
}
for tag, (title, last) in ENDS.items():
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, bb in enumerate(MEL):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=96); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
        for nm, ql in bb:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        three = last if i == 7 else BASE
        for j in CELL:
            n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52; ml.append(n)
        rh.append(mr); lh.append(ml)
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=f"到着点の聴き比べ：{title}", composer="")
    print(render(s, Path("out"), f"sketch07_end_{tag}"))
