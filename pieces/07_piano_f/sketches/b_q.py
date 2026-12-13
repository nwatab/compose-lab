"""B（変イ長調）旋律2案目に、案q（4度の平行和音）を付ける。本人が選択（2026-12-12）。
旋律の各音の下に、変イ長調の音階で4度下・さらに4度下の音を積み、旋律と同じ形のまま平行に動かす。
左手はいちばん下の音を1オクターブ下で重ねる。連続5度・4度は様式として意図的（芸大和声の禁則は外す）。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, chord, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("bm", "b_mel.py"); bm = importlib.util.module_from_spec(spec)
# b_mel.py は読み込むと書き出しもするので、旋律の並びだけ自前で作る
TOKENS = ("Ab Ab Bb C Db C Db Bb - - - - Db C Db Bb C Db Db C Db Bb - - "
          "F Eb F Db Eb F F Eb F Db - - - - -").split()
TOKENS += ["-"] * (-len(TOKENS) % 4)
notes = []
for t in TOKENS:
    if t == "-": notes[-1][1] += 1
    else: notes.append([t.replace("b", "-") if len(t) > 1 else t, 1])
octave = lambda nm: nm + ("4" if nm in ("A-", "B-") else "5")
SCALE = ["A-", "B-", "C", "D-", "E-", "F", "G"]
def diatonic_below(p, steps):
    i = SCALE.index(p.name); q = pitch.Pitch(p.nameWithOctave)
    for _ in range(steps):
        i -= 1; cand = pitch.Pitch(SCALE[i % 7] + str(q.octave))
        if cand.midi >= q.midi: cand.octave -= 1
        q = cand
    return q
rh_f, lh_f, t0 = stream.Part(), stream.Part(), 0
for nm, ql in notes:
    m = pitch.Pitch(octave(nm)); a = diatonic_below(m, 3); b = diatonic_below(a, 3)
    c = chord.Chord([b, a, m], quarterLength=ql); c.volume.velocity = 56; rh_f.insert(t0, c)
    lo = pitch.Pitch(b.nameWithOctave); lo.octave -= 1
    n = note.Note(lo, quarterLength=ql); n.volume.velocity = 44; lh_f.insert(t0, n)
    t0 += ql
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
s.metadata = metadata.Metadata(title="B 旋律2案目＋4度の平行和音", composer="")
print(render(s, Path("out"), "sketch07_bq2"))
print([[p.nameWithOctave for p in c.pitches] for c in parts[0].recurse().notes][:8])
