"""通し 第4版（本人「自然に入っていく感じ」「予告しつつコントラストを、別の曲が始まったようには聞かせたくない」）。
つなぎは Claude の案：
  A′→B：32小節目は左手のうねりを8分音符に落として rit.。そのあと2小節のつなぎ（33〜34）を足す。
        33：左手は同じうねりを4分音符でさらにゆっくり、右手はコラールの頭（A♭ A♭ B♭）を単音で予告（♩=80、mp）
        34：バスを F→E♭ に下げるだけで、へ短調の i が変イ長調の和音（A♭/E♭）に変わる。右手は A♭ をのばす（♩=72、p）
        → B（♩=66）
  B→A：Bの最後の2小節で accel.（15小節目 ♩=74、16小節目 ♩=84）。16小節目の後半、左手はAのうねうね（A♭ G F G）を8分音符で先に始める
        → 最後のA（♩=96）"""
import sys, copy; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import converter, stream, layout, metadata, bar, instrument, tempo, note, chord, dynamics, expressions
from lib.render import render

def mm(n):
    m = tempo.MetronomeMark(number=n); m.placement = "above"; return m

A = converter.parse("out/sketch07_a32_v4.musicxml")
B = converter.parse("/home/claude/compose-lab/pieces/07b_chorale_sketch/out/07b_chorale_sketch.musicxml")
F = converter.parse("out/sketch07_afinal.musicxml")

def bridge():
    r1, l1, r2, l2 = (stream.Measure() for _ in range(4))
    r1.insert(0, mm(80)); d = dynamics.Dynamic("mp"); d.placement = "below"; r1.insert(0, d)
    for nm, ql in (("A-4", 2), ("A-4", 1), ("B-4", 1)):
        n = note.Note(nm, quarterLength=ql); n.volume.velocity = 52; r1.append(n)
    for nm in ("F2", "E2", "F2", "C3"):
        n = note.Note(nm, quarterLength=1); n.volume.velocity = 40; l1.append(n)
    l1.notes[0].lyric = "i"
    r2.insert(0, mm(72)); d = dynamics.Dynamic("p"); d.placement = "below"; r2.insert(0, d)
    n = note.Note("A-4", quarterLength=4); n.volume.velocity = 44; r2.append(n)
    c = chord.Chord(["E-2", "A-2", "C3"], quarterLength=4); c.volume.velocity = 36; c.lyric = "I₆⁴（変イ長調）"; l2.append(c)
    return [(r1, l1), (r2, l2)]

def measures(sc):
    return list(zip(sc.parts[0].getElementsByClass(stream.Measure), sc.parts[1].getElementsByClass(stream.Measure)))

seq = []
seq += [(copy.deepcopy(a), copy.deepcopy(b), "A") for a, b in measures(A)]
seq += [(a, b, "bridge") for a, b in bridge()]
bm = [(copy.deepcopy(a), copy.deepcopy(b), "B") for a, b in measures(B)]
# Bの最後の2小節で accel.
bm[14][0].insert(0, mm(74)); t = expressions.TextExpression("accel."); t.placement = "above"; bm[14][0].insert(0, t)
bm[15][0].insert(0, mm(84))
# 16小節目の後半：下段の音（vi6）を、Aのうねうね（A♭ G F G）の8分音符に置き換える
lo16 = bm[15][1]
for v in lo16.voices:
    for n in list(v.notes):
        if n.offset >= 2:
            v.remove(n)
    if v is lo16.voices[-1]:
        for j, nm in enumerate(("A-3", "G3", "F3", "G3")):
            x = note.Note(nm, quarterLength=0.5); x.volume.velocity = 34; v.insert(2 + j * 0.5, x)
seq += bm
seq += [(copy.deepcopy(a), copy.deepcopy(b), "Afin") for a, b in measures(F)]

parts = [stream.Part(), stream.Part()]
for p in parts: p.insert(0, instrument.Piano())
prev = None
for num, (a, b, sec) in enumerate(seq, start=1):
    a.number = b.number = num
    if prev is not None and prev != sec and sec != "bridge":
        parts[0].getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("light-light")
        parts[1].getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("light-light")
    parts[0].append(a); parts[1].append(b); prev = sec
s = stream.Score(parts); s.insert(0, layout.StaffGroup(parts, symbol="brace"))
s.metadata = metadata.Metadata(title="07（仮題）A–A′–（つなぎ）–B–A 通し 第4版", composer="")
print(render(s, Path("out"), "sketch07_full4"))
print("小節数", len(seq))
