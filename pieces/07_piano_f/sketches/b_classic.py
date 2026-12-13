"""B 旋律2案目を「古典っぽく」（本人の要望）：機能和声を半小節〜1小節ごと、左手はアルベルティ・バス（8分音符で 低・高・中・高）。
旋律は本人（単音のまま）。和声は Claude の案（段階2）。旋律の音のうち和音にない音は経過音・刺繍音として扱う。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch
from lib.render import render

TOKENS = ("Ab Ab Bb C Db C Db Bb - - - - Db C Db Bb C Db Db C Db Bb - - "
          "F Eb F Db Eb F F Eb F Db - - - - -").split()
TOKENS += ["-"] * (-len(TOKENS) % 4)
notes = []
for t in TOKENS:
    if t == "-": notes[-1][1] += 1
    else: notes.append([t.replace("b", "-") if len(t) > 1 else t, 1])
octave = lambda nm: nm + ("4" if nm in ("A-", "B-") else "5")

CH = {"I": ["A-", "C", "E-"], "IV": ["D-", "F", "A-"], "ii": ["B-", "D-", "F"], "V": ["E-", "G", "B-"],
      "V7": ["E-", "G", "B-", "D-"], "vi": ["F", "A-", "C"]}
# 半小節ごとの和音（10小節×2）
HARM = ["I", "I", "IV", "ii", "V", "V", "V7", "V7", "I", "IV", "ii", "V", "IV", "IV", "I", "V", "ii", "ii", "V7", "V7"]

def alberti(name):
    tones = CH[name]
    root = pitch.Pitch(tones[0] + "2")
    if root.midi < pitch.Pitch("G2").midi: root.octave = 3   # 低すぎない位置（G2〜F♯3）に置く
    if root.midi > pitch.Pitch("F#3").midi: root.octave = 2
    def above(nm, ref):
        q = pitch.Pitch(nm + str(ref.octave))
        while q.midi <= ref.midi: q.octave += 1
        return q
    third = above(tones[1], root); fifth = above(tones[2], root)
    top = tones[3] if len(tones) > 3 else None
    hi = above(top, root) if top else fifth
    return [root, fifth if not top else hi, third, fifth if not top else hi]

rh_f, lh_f, t0 = stream.Part(), stream.Part(), 0
for nm, ql in notes:
    n = note.Note(octave(nm), quarterLength=ql); n.volume.velocity = 60; rh_f.insert(t0, n); t0 += ql
for h, name in enumerate(HARM):
    pat = alberti(name)
    for j in range(4):
        n = note.Note(pat[j], quarterLength=0.5); n.volume.velocity = 40
        if j == 0 and (h == 0 or HARM[h - 1] != name): n.lyric = name
        lh_f.insert(h * 2 + j * 0.5, n)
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
s.metadata = metadata.Metadata(title="B 旋律2案目＋古典風（機能和声・アルベルティ・バス）", composer="")
print(render(s, Path("out"), "sketch07_bc2"))
print([(name, [p.nameWithOctave for p in alberti(name)]) for name in CH])
