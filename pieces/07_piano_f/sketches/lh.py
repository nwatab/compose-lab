"""左手の道のりを、2小節に1回だけ動かして決めていく。いまは1〜4小節目だけ。
1〜2小節目：A♭ G F（本人の型、主音F）。3〜4小節目：旋律と逆向き（下）へ2度か3度。
型は へ短調の音階で「低い音・2つ上・3つ上」＝3・2・1・2・1・2…"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
MEL = k.MEL_F2
CELL = [0, 1, 2, 1, 2, 1, 2, 1] * 2
F = ["A-3", "G3", "F3"]
OPTS = {
    "a": ("3〜4小節目 2度下（E♭）", [F, F, ["G3", "F3", "E-3"], ["G3", "F3", "E-3"]]),
    "b": ("3〜4小節目 3度下（D♭）", [F, F, ["F3", "E-3", "D-3"], ["F3", "E-3", "D-3"]]),
}
for tag, (title, lhbars) in OPTS.items():
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, three in enumerate(lhbars):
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
    s.metadata = metadata.Metadata(title=f"左手の道のり：{title}", composer="")
    print(render(s, Path("out"), f"sketch07_lh34_{tag}"))
