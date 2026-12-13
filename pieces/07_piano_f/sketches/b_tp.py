"""B 旋律2案目に、案t（ペルト風）と案p（add9・7の和音を1小節に1つ）を付けて、案qと聴き比べる（Claudeの案、段階2）。
旋律は本人。和音（案p）は Claude の案。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, chord, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch
from lib.render import render

TOKENS = ("Ab Ab Bb C Db C Db Bb - - - - Db C Db Bb C Db Db C Db Bb - - "
          "F Eb F Db Eb F F Eb F Db - - - - -").split()
TOKENS += ["-"] * (-len(TOKENS) % 4)
notes = []
for t in TOKENS:
    if t == "-": notes[-1][1] += 1
    else: notes.append([t.replace("b", "-") if len(t) > 1 else t, 1])
octave = lambda nm: nm + ("4" if nm in ("A-", "B-") else "5")

def nearest_below(p, names, gap=1, exclude_same=True):
    best = None
    for nm in names:
        for octv in range(2, 7):
            q = pitch.Pitch(nm + str(octv))
            if q.midi <= p.midi - gap and (not exclude_same or q.pitchClass != p.pitchClass):
                if best is None or q.midi > best.midi: best = q
    return best

TRIAD = ["A-", "C", "E-"]
# 案p：1小節に1つ（小節番号0始まり → (和音名, 構成音)）
P = [("A♭add9", ["A-", "C", "E-", "B-"]), ("B♭m9", ["B-", "D-", "F", "A-", "C"]), ("E♭7sus4", ["E-", "A-", "B-", "D-"]),
     ("D♭maj7", ["D-", "F", "A-", "C"]), ("B♭m9", ["B-", "D-", "F", "A-", "C"]), ("G♭maj7", ["G-", "B-", "D-", "F"]),
     ("D♭maj9", ["D-", "F", "A-", "C", "E-"]), ("E♭9sus4", ["E-", "A-", "B-", "D-", "F"]), ("B♭m7", ["B-", "D-", "F", "A-"]),
     ("E♭7sus4", ["E-", "A-", "B-", "D-"])]

def build(tag, title):
    rh_f, lh_f, t0 = stream.Part(), stream.Part(), 0
    for nm, ql in notes:
        m = pitch.Pitch(octave(nm))
        if tag == "t":
            tv = nearest_below(m, TRIAD)
            if ql >= 2: tv = nearest_below(tv, TRIAD)
            ps = [tv, m]
        else:
            names = P[int(t0 // 4)][1]
            b1 = nearest_below(m, names, gap=3); b2 = nearest_below(b1, names, gap=3); ps = [b2, b1, m]
        c = chord.Chord(ps, quarterLength=ql); c.volume.velocity = 56; rh_f.insert(t0, c); t0 += ql
    if tag == "t":
        n = chord.Chord(["A-2", "E-3"], quarterLength=t0); n.volume.velocity = 42; lh_f.insert(0, n)
    else:
        for i, (lab, names) in enumerate(P):
            ch = chord.Chord([names[0] + "2", (names[2] if len(names) > 2 else names[1]) + "3"], quarterLength=4)
            ch.volume.velocity = 44; ch.lyric = lab; lh_f.insert(i * 4, ch)
    parts = []
    for f, cl in ((rh_f, clef.TrebleClef()), (lh_f, clef.BassClef())):
        f.makeMeasures(inPlace=True); f.makeTies(inPlace=True)
        p = stream.Part(); p.insert(0, instrument.Piano())
        for m_ in f.getElementsByClass(stream.Measure): p.append(m_)
        ms = p.getElementsByClass(stream.Measure)
        for x in (key.Key("A-"), meter.TimeSignature("4/4"), cl): ms[0].insert(0, x)
        ms[-1].rightBarline = bar.Barline("final"); parts.append(p)
    mm = tempo.MetronomeMark(number=86); mm.placement = "above"
    parts[0].getElementsByClass(stream.Measure)[0].insert(0, mm)
    s = stream.Score(parts); s.insert(0, layout.StaffGroup(parts, symbol="brace"))
    s.metadata = metadata.Metadata(title=f"B 旋律2案目＋{title}", composer="")
    print(render(s, Path("out"), f"sketch07_b{tag}2"))

build("t", "ペルト風（案t）")
build("p", "add9・7の和音（案p）")
