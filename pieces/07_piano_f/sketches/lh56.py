"""左手の道のり 2回目：5〜6小節目。1〜4小節目は本人の決定（1〜2：A♭ G F、3〜4：G F E♭＝案a）。
旋律の5〜6小節目は B B♭ A｜A A♭ と半音で下がるので、左手に B系・A系の音があると必ずどこかでぶつかる。
半小節ごとに型を指定できるようにする（1小節＝前半8音＋後半8音）。"""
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
DECIDED = [(F, F), (F, F), (Eb, Eb), (Eb, Eb)]   # 1〜4小節目（本人が決定）
OPTS = {
    "a": ("5〜6小節目 とどまる（E♭）", [(Eb, Eb), (Eb, Eb)]),
    "b": ("5〜6小節目 2度上（F）、上の音は旋律に合わせて A→A♭", [(["A3", "G3", "F3"],) * 2, (["A3", "G3", "F3"], F)]),
    "c": ("5〜6小節目 6度上（C）", [(["E-4", "D-4", "C4"],) * 2, (["E-4", "D-4", "C4"],) * 2]),
}
for tag, (title, more) in OPTS.items():
    bars6 = DECIDED + more
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, halves in enumerate(bars6):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=96); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
        for nm, ql in MEL[i]:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        for three in halves:
            for j in HALF:
                n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52; ml.append(n)
        rh.append(mr); lh.append(ml)
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=f"左手の道のり：{title}", composer="")
    print(render(s, Path("out"), f"sketch07_lh56_{tag}"))
