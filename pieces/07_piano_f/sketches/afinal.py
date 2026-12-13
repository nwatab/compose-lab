"""最後のA（本人「おすすめで、96で」2026-12-13）。Claude のおすすめ＝短く閉じる形：
  1〜6小節目：最初のAの1〜6小節目と同じ（旋律・和音 i i VII VII VII VII・左手 段1）
  7〜8小節目：A後半の終わり（旋律 G G E｜F、和音 V → i）。左手は段1（V は G F E、i は A♭ G F）
  9〜10小節目：短い締め。9小節目は旋律の F をのばしたまま左手の型を続け、10小節目は i の和音をのばして終わる
強弱は p のまま、7小節目からディミヌエンドして pp で終わる。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, chord, meter, key, tempo, instrument, metadata, bar, clef, layout, dynamics, expressions
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
M8 = k.MEL_F2
MEL = M8[:6] + [[("G4", 2), ("G4", 1.5), ("E4", 0.5)], [("F4", 4)], [("F4", 4)], [("F4", 4)]]
HALF = [0, 1, 2, 1, 2, 1, 2, 1]
F1, Eb1, V1 = ["A-3", "G3", "F3"], ["G3", "F3", "E-3"], ["G3", "F3", "E3"]
LH = [F1, F1, Eb1, Eb1, Eb1, Eb1, V1, F1, F1]          # 1〜9小節目（10小節目は和音）
CH = ["i", "i", "VII", "VII", "VII", "VII", "V7", "i", "", "i"]
def vel(i, off):
    x = i + off / 4
    return 46 if x < 6 else 46 - (46 - 32) * min(1, (x - 6) / 4)

def build(bpm=96):
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    for i in range(10):
        mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
        if i == 0:
            mm = tempo.MetronomeMark(number=bpm); mm.placement = "above"
            mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
            ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
            d = dynamics.Dynamic("p"); d.placement = "below"; mr.insert(0, d)
        if i == 9:
            d = dynamics.Dynamic("pp"); d.placement = "below"; mr.insert(0, d)
        o = 0.0
        for j, (nm, ql) in enumerate(MEL[i]):
            n = note.Note(nm, quarterLength=ql); n.volume.velocity = round(vel(i, o))
            if i in (8, 9) or (i == 7 and j == 0 and False): pass
            mr.append(n); o += ql
        if i < 9:
            for h in range(2):
                for jj, idx in enumerate(HALF):
                    n = note.Note(LH[i][idx], quarterLength=0.25); n.volume.velocity = round(vel(i, h * 2 + jj * 0.25) * 0.72)
                    if h == 0 and jj == 0 and CH[i]: n.lyric = CH[i]
                    ml.append(n)
        else:
            c = chord.Chord(["F2", "C3", "F3", "A-3"], quarterLength=4); c.volume.velocity = 32; c.lyric = "i"
            c.expressions.append(expressions.Fermata()); ml.append(c)
        rh.append(mr); lh.append(ml)
    # 旋律の F（8〜10小節目）はタイでのばす
    ms = rh.getElementsByClass(stream.Measure)
    from music21 import tie
    ms[7].notes[0].tie = tie.Tie("start"); ms[8].notes[0].tie = tie.Tie("continue"); ms[9].notes[0].tie = tie.Tie("stop")
    ms[9].notes[0].expressions.append(expressions.Fermata())
    # 本人（2026-12-13）「終わる時の和音、もう少し高い音があってもいい」→ 最後の小節で、のばしている F4 の上に A♭4・C5・F5 をそっと足す
    # F4 はタイのまま打ち直さず、上の3音だけを別の声部で打つ
    held = ms[9].notes[0]; ms[9].remove(held)
    v1, v2 = stream.Voice(id="1"), stream.Voice(id="2")
    v1.insert(0, held)
    c = chord.Chord(["A-4", "C5", "F5"], quarterLength=4)
    for cn in c.notes: cn.volume.velocity = 30
    c.volume.velocity = 30
    c.expressions.append(expressions.Fermata())
    v2.insert(0, c)
    ms[9].insert(0, v1); ms[9].insert(0, v2)
    rh.insert(0, dynamics.Diminuendo(ms[6].notes[0], ms[8].notes[-1]))
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title="最後のA（10小節）", composer="")
    return s

if __name__ == "__main__":
    print(render(build(), Path("out"), "sketch07_afinal"))
