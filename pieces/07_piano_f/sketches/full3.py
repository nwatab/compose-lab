"""全体の通し：A＋A′（a32_dev、32小節）→ B（compose-lab 07b_chorale_sketch、16小節、♩=86）→ 最後のA（afinal、10小節、♩=96）。"""
import sys, copy; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import converter, stream, layout, metadata, bar, instrument, tempo
from lib.render import render

SECTIONS = ["out/sketch07_a32_v3.musicxml",
            "/home/claude/compose-lab/pieces/07b_chorale_sketch/out/07b_chorale_sketch.musicxml",
            "out/sketch07_afinal.musicxml"]
parts = [stream.Part(), stream.Part()]
for p in parts: p.insert(0, instrument.Piano())
num = 0
for si, path in enumerate(SECTIONS):
    sc = converter.parse(path)
    ms0 = list(sc.parts[0].getElementsByClass(stream.Measure)); ms1 = list(sc.parts[1].getElementsByClass(stream.Measure))
    assert len(ms0) == len(ms1)
    for j, (a, b) in enumerate(zip(ms0, ms1)):
        num += 1
        for p, m in ((parts[0], a), (parts[1], b)):
            mm = copy.deepcopy(m); mm.number = num
            if j == len(ms0) - 1 and si < len(SECTIONS) - 1:
                mm.rightBarline = bar.Barline("light-light")   # 部分の区切りは複縦線
            p.append(mm)
s = stream.Score(parts); s.insert(0, layout.StaffGroup(parts, symbol="brace"))
s.metadata = metadata.Metadata(title="07（仮題）A–A′–B–A 通し", composer="")
print(render(s, Path("out"), "sketch07_full3"))
print("小節数", num)
