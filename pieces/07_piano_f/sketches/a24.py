"""A（16小節、決定版）＋ A′前半（17〜24）。A′前半は本人の決定のみを機械的に当てはめる：
旋律は1〜8と同じ（右手・強弱は未定なので、Aと同じ単音・同じ強さのまま）、
和音は1〜8と同じ流れ（i i VII×5 i₆⁴ V、Vで開いて終える）、左手は段4（和音の音で1オクターブ以上）。
段4の型：和音の音を低音から開いて並べた5音（根・5・8・10・12度）を上がって下がる。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
M8 = k.MEL_F2
END_A = [[("G4", 2), ("G4", 1.5), ("E4", 0.5)], [("F4", 4)]]
MEL = M8 + M8[:6] + END_A + M8
HALF = [0, 1, 2, 1, 2, 1, 2, 1]
F1, Eb1 = ["A-3", "G3", "F3"], ["G3", "F3", "E-3"]
i3, VII3, V3, v3 = ["A-3", "F3", "C3"], ["B-3", "G3", "E-3"], ["G3", "E3", "C3"], ["G3", "E-3", "C3"]

def step4(bass, names):
    """段4：低音から和音の音を上へ並べ、0・2・3・4・5番目（根・5・8・10・12度）を上がって下がる（8音）"""
    out, p = [], pitch.Pitch(bass)
    pcs = {pitch.Pitch(n).pitchClass for n in names}
    while len(out) < 6:
        if p.pitchClass in pcs: out.append(p.nameWithOctave)
        p = p.transpose(1)
        p = pitch.Pitch(midi=p.midi)
        # 綴りは調号（へ短調）に合わせる
        p = p.getEnharmonic() if p.name in ("G#", "C#", "D#", "A#") else p
    up = [out[0], out[2], out[3], out[4], out[5]]
    return up + [out[4], out[3], out[2]]
i4, VII4 = step4("F2", ["F", "A-", "C"]), step4("E-2", ["E-", "G", "B-"])
i64_4, V4 = step4("C2", ["C", "F", "A-"]), step4("C2", ["C", "E", "G"])
v4 = step4("C2", ["C", "E-", "G"])

# 各小節＝(前半の型, 後半の型)。段1・段3は3音を HALF で並べ、段4は8音をそのまま
LH = ([("1", F1, F1)] * 2 + [("1", Eb1, Eb1)] * 5 + [("3", ["A-3", "F3", "C3"], V3)] +
      [("3", i3, i3)] * 2 + [("3", VII3, VII3)] * 2 + [("3", v3, v3)] * 2 + [("3", V3, V3), ("3", i3, i3)] +
      [("4", i4, i4)] * 2 + [("4", VII4, VII4)] * 2 + [("4", v4, v4)] * 2 + [("4", VII4, VII4), ("4", i64_4, V4)])
# 21〜22小節目：段4の VII は B♭ を含み、旋律 B♮ と対斜になる。同じ旋律の13〜14小節目で本人が選んだ v をそのまま使う
CH = ["i", "i", "VII", "VII", "VII", "VII", "VII", ("i₆⁴", "V"),
      "i", "i", "VII", "VII", "v", "v", "V", "i",
      "i", "i", "VII", "VII", "v", "v", "VII", ("i₆⁴", "V")]

rh, lh = stream.Part(), stream.Part()
rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
for i, (kind, a, b) in enumerate(LH):
    mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
    if i == 0:
        mm = tempo.MetronomeMark(number=96); mm.placement = "above"
        mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
        ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
    for nm, ql in MEL[i]:
        n = note.Note(nm, quarterLength=ql); n.volume.velocity = 78; mr.append(n)
    labs = CH[i] if isinstance(CH[i], tuple) else (CH[i], None)
    for h, cell in enumerate((a, b)):
        seq = cell if kind == "4" else [cell[j] for j in HALF]
        for jj, nm in enumerate(seq):
            n = note.Note(nm, quarterLength=0.25); n.volume.velocity = 52
            if jj == 0 and labs[h]: n.lyric = labs[h]
            ml.append(n)
    if i == 6:   # 本人の案：7小節目の最後 E♭–G
        ml.notes[-1].pitch.nameWithOctave = "G3"
    if i == 15:  # 16小節目：後半は低いFを伸ばす（仮）
        ml.remove(list(ml.notes)[8:])
        n = note.Note("F2", quarterLength=2); n.volume.velocity = 52; ml.append(n)
    rh.append(mr); lh.append(ml)
for p in (rh, lh):
    p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
lh.getElementsByClass(stream.Measure)[15].rightBarline = bar.Barline("light-light")
rh.getElementsByClass(stream.Measure)[15].rightBarline = bar.Barline("light-light")
s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
s.metadata = metadata.Metadata(title="A（16小節）＋ A′前半（左手 段4、右手・強弱は未定）", composer="")
print(render(s, Path("out"), "sketch07_a24"))
print("i4", i4, "VII4", VII4, "i64", i64_4, "V4", V4)
