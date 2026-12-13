"""左手の道のり 3回目：8小節目の到着点。1〜7小節目は本人の決定
（1〜2：A♭ G F、3〜6：G F E♭＝3〜4案a・5〜6案a）。7小節目も E♭ のまま（旋律 B♭ A A♭ とぶつからない）。
8小節目だけ3通り。以前の聴き比べと違い、今回は道のり込みで比べる。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
MEL = k.MEL_F2
CELL = [0, 1, 2, 1, 2, 1, 2, 1] * 2
F, Eb = ["A-3", "G3", "F3"], ["G3", "F3", "E-3"]
PATH = [F, F, Eb, Eb, Eb, Eb, Eb]
OPTS = {
    "v":    ("8小節目 C・E♮（V＝半終止）", ["E3", "D3", "C3"]),
    "vmin": ("8小節目 C・E♭（短調のままの v）", ["E-3", "D3", "C3"]),
    "stay": ("8小節目 E♭のまま（♭VII、旋律 A♭→G が sus4→3）", Eb),
}
for tag, (title, last) in OPTS.items():
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, three in enumerate(PATH + [last]):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=96); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
        for nm, ql in MEL[i]:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        for j in CELL:
            n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52; ml.append(n)
        rh.append(mr); lh.append(ml)
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=f"到着点（道のり込み）：{title}", composer="")
    print(render(s, Path("out"), f"sketch07_lh78_{tag}"))
