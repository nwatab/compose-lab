"""A（16小節）の通し：1〜8は決定済み（cad64_b7 と同じ）。9〜14は旋律を1〜6小節目のままくり返し、
左手は段3（和音の音）で同じ和音の流れ（i i VII VII VII VII）。15＝V、16＝i（本人の決定：ゆっくり着く、Fで終わる）。
15〜16小節目の旋律だけ3案（Claudeの案、段階2）。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
MEL8 = k.MEL_F2
HALF1, HALF3 = [0, 1, 2, 1, 2, 1, 2, 1], [0, 1, 2, 1, 2, 1, 2, 1]
F1, Eb1 = ["A-3", "G3", "F3"], ["G3", "F3", "E-3"]            # 段1（隣の音）
i3, VII3, V3, i64 = ["A-3", "F3", "C3"], ["B-3", "G3", "E-3"], ["G3", "E3", "C3"], ["A-3", "F3", "C3"]   # 段3（和音の音）
v3, VI3 = ["G3", "E-3", "C3"], ["A-3", "F3", "D-3"]
def lh_with(b13, b14):
    return ([(F1, F1)] * 2 + [(Eb1, Eb1)] * 5 + [(i64, V3)] +                      # 1〜8
            [(i3, i3)] * 2 + [(VII3, VII3)] * 2 + [(b13, b13), (b14, b14)] + [(V3, V3), (i3, i3)])  # 9〜16
CH = {0: "i", 2: "VII", 7: "i₆⁴ / V", 8: "i", 10: "VII", 14: "V", 15: "i"}
END_A = [[("G4", 2), ("G4", 1.5), ("E4", 0.5)], [("F4", 4)]]   # 本人が案aに決定（G G E｜F）
# 13〜14小節目の左手：段3の VII（B♭ G E♭）だと旋律 B♮ と対斜になる。3案（Claudeの案、段階2）
# 本人の決定：13〜14は案x（v）。全小節に和音名を書く版を main として出す
CH_ALL = {0: "i", 1: "i", 2: "VII", 3: "VII", 4: "VII", 5: "VII", 6: "VII", 7: "i₆⁴",
          8: "i", 9: "i", 10: "VII", 11: "VII", 12: "v", 13: "v", 14: "V", 15: "i"}
ENDS = {
    "main": ("A（16小節）", (v3, v3), "ALL"),
    "x": ("13〜14 v（C E♭ G）のまま15のVへ", (v3, v3), {12: "v", 14: "V"}),
    "y": ("13 VI（D♭ F A♭、旋律Bと増6度）→14 v →15 V", (VI3, v3), {12: "VI", 13: "v", 14: "V"}),
    "z": ("13〜14 段1（G F E♭）のまま＝5〜6小節目と同じ", (Eb1, Eb1), {12: "VII", 14: "V"}),
}
for tag, (title, (b13, b14), extra) in ENDS.items():
    mel = MEL8 + MEL8[:6] + END_A
    LH = lh_with(b13, b14)
    if extra == "ALL":
        CHT = dict(CH_ALL)
    else:
        CHT = {k2: v2 for k2, v2 in CH.items() if k2 not in (10, 14)}; CHT.update({10: "VII"}); CHT.update(extra)
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i, halves in enumerate(LH):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=96); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
        for nm, ql in mel[i]:
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
        for h, three in enumerate(halves):
            for jj, j in enumerate(HALF1):
                n = note.Note(three[j], quarterLength=0.25); n.volume.velocity = 52
                if jj == 0 and h == 0 and i in CHT: n.lyric = CHT[i]
                if jj == 0 and h == 1 and i == 7 and extra == "ALL": n.lyric = "V"
                ml.append(n)
        if i == 6:   # 本人の案：7小節目の最後 E♭–F → E♭–G
            ml.notes[-1].pitch.nameWithOctave = "G3"
        if i == 15:  # 最後の小節：型を途中でやめて F を伸ばす（終わりの形、仮）
            ml.remove(list(ml.notes)[8:])
            last = note.Note("F2", quarterLength=2); last.volume.velocity = 52; ml.append(last)
        rh.append(mr); lh.append(ml)
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=(title if tag == "main" else f"A（16小節）13〜14小節目の左手 案{tag}：{title}"), composer="")
    print(render(s, Path("out"), f"sketch07_a16_{tag}"))
