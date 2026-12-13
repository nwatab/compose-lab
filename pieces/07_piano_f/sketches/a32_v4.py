"""A（16）＋A′（32小節目まで）。A′後半（25〜32）も本人の決定だけで仮に組む：
旋律は1〜8と同じ、和音は i i VII VII v v VII VII（最後は VII＝変イ長調のVでBへ渡す）、左手は段5（2オクターブを上下）。
以下は元の a24 の説明。A（16小節、決定版）＋ A′前半（17〜24）。A′前半は本人の決定のみを機械的に当てはめる：
旋律は1〜8と同じ（右手・強弱は未定なので、Aと同じ単音・同じ強さのまま）、
和音は1〜8と同じ流れ（i i VII×5 i₆⁴ V、Vで開いて終える）、左手は段4（和音の音で1オクターブ以上）。
段4の型：和音の音を低音から開いて並べた5音（根・5・8・10・12度）を上がって下がる。"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import expressions
from music21 import stream, note, chord, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch, dynamics
from lib.render import render
import importlib.util
spec = importlib.util.spec_from_file_location("k", "keys.py"); k = importlib.util.module_from_spec(spec)
sys.argv = ["keys.py", "__none__"]; spec.loader.exec_module(k)
M8 = k.MEL_F2
END_A = [[("G4", 2), ("G4", 1.5), ("E4", 0.5)], [("F4", 4)]]
# A′後半（本人決定）：頭の動機（2小節のまま）を半音ずつ上げて3回 → 最後は半音で下がる4音（7〜8小節目）に戻る
UP1 = [[("F#4", 2), ("F#4", 1.5), ("G#4", 0.5)], [("A4", 4)]]          # 1〜2小節目を半音上げたもの
DEV = M8[:2] + UP1 + M8[2:4] + M8[6:8]                                   # 25〜26 原形／27〜28 半音上／29〜30 全音上（＝3〜4小節目）／31〜32 下降4音
MEL = M8 + M8[:6] + END_A + M8 + DEV
# 第3版（本人 2026-12-13）
# (1)「32が15〜16みたいに終わった感じが出ない」→ A′の最後を A後半と同じ終わり方（旋律 G G E｜F、和音 V7 → i）にする
MEL[30:32] = END_A
# (2) 旋律の装飾を4回に割り振る（本人「1回目はそのまま」、割り振りと音は Claude の案）
#   2回目（9〜16）：全音符だけ「分ける」：10小節目 A♭→A♭ G A♭、12小節目 B♭→B♭ A♭ B♭
MEL[9] = [("A-4", 2), ("G4", 1), ("A-4", 1)]
MEL[11] = [("B-4", 2), ("A-4", 1), ("B-4", 1)]
#   3回目（17〜24）：経過音と前打音：17小節目 F G F F G、18小節目 B♭（前打音）→A♭、20小節目 C（前打音）→B♭
MEL[16] = [("F4", 1), ("G4", 0.5), ("F4", 0.5), ("F4", 1.5), ("G4", 0.5)]
MEL[17] = [("B-4", 0.5), ("A-4", 3.5)]
MEL[19] = [("C5", 0.5), ("B-4", 3.5)]
#   4回目（25〜32）：すでに展開（半音ずつ上がる）なので装飾しない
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

def step5s(bass, names):
    """step5 と同じ形。綴りは names に合わせる（シャープ系の和音用）"""
    pcs = {pitch.Pitch(n).pitchClass: n for n in names}
    out, m = [], pitch.Pitch(bass).midi
    while len(out) < 9:
        pc = m % 12
        if pc in pcs:
            q = pitch.Pitch(pcs[pc]); q.octave = 0
            while q.midi < m: q.octave += 1
            out.append(q.nameWithOctave)
        m += 1
    up = [out[0]] + out[2:9]
    return up + up[6::-1][:7] + [up[1]]

def step5(bass, names):
    """段5：低音から和音の音を上へ並べ、1つ目の上の音を飛ばして8音上がり、8音で下りてくる（1小節16音）"""
    out, p = [], pitch.Pitch(bass)
    pcs = {pitch.Pitch(n).pitchClass for n in names}
    while len(out) < 9:
        if p.pitchClass in pcs: out.append(p.nameWithOctave)
        p = pitch.Pitch(midi=p.midi + 1)
        p = p.getEnharmonic() if p.name in ("G#", "C#", "D#", "A#") else p
    up = [out[0]] + out[2:9]
    return up + up[6::-1][:7] + [up[1]]
i5, VII5, v5 = step5("F1", ["F", "A-", "C"]), step5("E-1", ["E-", "G", "B-"]), step5("C1", ["C", "E-", "G"])

# 各小節＝(前半の型, 後半の型)。段1・段3は3音を HALF で並べ、段4は8音をそのまま
Q4 = lambda c: ("4", c, c)
LH = ([("1", F1, F1)] * 2 + [("1", Eb1, Eb1)] * 5 + [("3", ["A-3", "F3", "C3"], V3)] +
      [("3", i3, i3)] * 2 + [("3", VII3, VII3)] * 2 + [("3", v3, v3)] * 2 + [("3", V3, V3), ("3", i3, i3)] +
      [Q4(step4("D-2", ["D-","F","A-"])), Q4(step4("A-1", ["A-","C","E-"])), ("4", VII4, VII4), Q4(step4("B-1", ["B-","D-","F"])), ("4", v4, v4), ("4", v4, v4), ("4", VII4, VII4), ("4", i64_4, V4)])
# A′前半の和音を変える（Claudeの案、段階2）：A′前半 和音 案B：VIから始める VI｜III｜VII｜iv｜v｜v｜VII｜i₆⁴ V
# 25〜32の和音：動機と一緒に和音も半音ずつ上げる（真正ゼクエンツ）。25〜26は17〜18と同じ VI｜III（24のVからVIへ＝偽終止）
# 本人（2026-12-13）「2オクターブ駆け回るのはドラクエみたいでダサい」→「半音を混ぜたうねる形」を選択。
# 段1の「半音のうねうね」を低い音域で大きくした形（Claude の具体化）：半小節8音＝根音・根音の半音下・根音・5度・5度の隣・5度・根音の8度上・5度。
# 5度の隣は、旋律と同じ音名で♮/♭がぶつからない方を選ぶ（31〜32小節目は旋律に A♭ があるので、A♮ ではなく C）
def wave(root, fifth, nb5):
    r = root; r8 = r[:-1] + str(int(r[-1]) + 1)
    from music21 import pitch as _p
    lead = _p.Pitch(midi=_p.Pitch(r).midi - 1)
    lead = lead.getEnharmonic() if lead.name in ("C-", "F-") else lead
    cell = [r, lead.nameWithOctave, r, fifth, nb5, fifth, r8, fifth]
    return cell * 2
LH5 = [wave("D-2", "A-2", "G2"), wave("A-1", "E-2", "D2"),
       wave("D2", "A2", "G#2"), wave("A1", "E2", "D#2"),
       wave("E-2", "B-2", "A2"), wave("B-1", "F2", "E2"),
       wave("C2", "G2", "F#2"), None]   # 第3版：31小節目は V7 の上でうねり、32小節目は i をのばして止まる   # 32小節目は和音をのばして止まる（下で処理）
# 21〜22小節目：段4の VII は B♭ を含み、旋律 B♮ と対斜になる。同じ旋律の13〜14小節目で本人が選んだ v をそのまま使う
CH = ["i", "i", "VII", "VII", "VII", "VII", "VII", ("i₆⁴", "V"),
      "i", "i", "VII", "VII", "v", "v", "V", "i",
      "VI", "III", "VII", "iv", "v", "v", "VII", ("i₆⁴", "V"),
      "VI", "III", "D", "A", "VII", "IV", "V7", "i"]

# 強弱：本人の決定＝「最初は p で始め、A′に向けて大きく」「A′後半は f」。
# 補間（Claude）：1〜8 p、9〜16 クレッシェンドで mp へ、17 mf、21〜24 クレッシェンド、25〜32 f
LEVEL = {"p": 46, "mp": 58, "mf": 72, "f": 90}
def vel(i, off):
    x = i + off / 4.0           # 小節番号（0始まり）＋小節内の位置
    if x < 8: return LEVEL["p"]
    if x < 16: return LEVEL["p"] + (LEVEL["mp"] - LEVEL["p"]) * (x - 8) / 8
    if x < 20: return LEVEL["mf"]
    if x < 24: return LEVEL["mf"] + (LEVEL["f"] - LEVEL["mf"]) * (x - 20) / 4
    return LEVEL["f"]
MARKS = {0: "p", 16: "mf", 24: "f"}
TONES = {"i": ["F", "A-", "C"], "VII": ["E-", "G", "B-"], "v": ["C", "E-", "G"], "V": ["C", "E", "G"], "i₆⁴": ["C", "F", "A-"], "i₂⁴": ["F", "A-", "C", "E-"], "ii°₃⁴": ["G", "B-", "D-", "F"], "V7": ["C", "E", "G", "B-"], "VI": ["D-", "F", "A-"], "III": ["A-", "C", "E-"], "iv": ["B-", "D-", "F"], "D": ["D", "F#", "A"], "A": ["A", "C#", "E"], "IV": ["B-", "D", "F"]}
def chord_at(i, off):
    c = CH[i]
    return (c[0] if off < 2 else c[1]) if isinstance(c, tuple) else c
def below(m, tones, prefs=(3, 4, 8, 9, 5)):
    """旋律 m の下に、和音の音を3度（なければ6度、4度）で置く"""
    mp = pitch.Pitch(m)
    for d in prefs:
        q = pitch.Pitch(midi=mp.midi - d)
        for t in tones:
            if pitch.Pitch(t).pitchClass == q.pitchClass:
                return pitch.Pitch(t + str(q.octave)) if pitch.Pitch(t + str(q.octave)).midi == q.midi else q
    return None
def rh_notes(i, nm, off, ql=0):
    tones = TONES[chord_at(i, off)]
    m = pitch.Pitch(nm)
    if i < 8:                       # A前半：単音
        return [m]
    if i < 16:                      # A後半：3度下に声部
        b = below(nm, tones); return [b, m] if b else [m]
    up = pitch.Pitch(m.nameWithOctave); up.octave += 1
    if i < 24:                      # A′前半：オクターブで重ねる。本人の案：たまに3度・6度を足す → 2拍以上の長い音にだけ、上の音の3度下（なければ6度下）の和音の音を1つ挟む
        if ql >= 2:
            b = below(up.nameWithOctave, tones, prefs=(3, 4, 8, 9))
            if b is not None and m.midi < b.midi < up.midi and b.step != m.step:
                return [m, b, up]
        return [m, up]
    inner = []                      # A′後半：オクターブの間に和音の音を2つ
    for t in tones:
        for octv in (m.octave, m.octave + 1):
            q = pitch.Pitch(t + str(octv))
            if m.midi < q.midi < up.midi and q.step != m.step: inner.append(q)
    inner = sorted(inner, key=lambda q: q.midi)[-2:]
    return [m] + inner + [up]
HAIR = [(8, 15), (20, 23)]
rh, lh = stream.Part(), stream.Part()
rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
LH = LH + [("5", c, None) for c in LH5]
for i, (kind, a, b) in enumerate(LH):
    mr, ml = stream.Measure(number=i + 1), stream.Measure(number=i + 1)
    if i == 0:
        mm = tempo.MetronomeMark(number=96); mm.placement = "above"
        mr.append([clef.TrebleClef(), key.Key("f"), meter.TimeSignature("4/4"), mm])
        ml.append([clef.BassClef(), key.Key("f"), meter.TimeSignature("4/4")])
    if i in MARKS:
        d = dynamics.Dynamic(MARKS[i]); d.placement = "below"; mr.insert(0, d)
    o = 0.0
    for nm, ql in MEL[i]:
        ps = rh_notes(i, nm, o, ql)
        n = note.Note(ps[0], quarterLength=ql) if len(ps) == 1 else chord.Chord(ps, quarterLength=ql)
        n.volume.velocity = round(vel(i, o)); mr.append(n); o += ql
    labs = CH[i] if isinstance(CH[i], tuple) else (CH[i], None)
    if kind == "5" and a is None:   # 32小節目（第4版、本人「自然にコラールへ入りたい」）：止めずに、左手のうねりを8分音符に落として静まっていく
        cell = wave("F2", "C3", "B2")[:8]
        for jj, nm in enumerate(cell):
            n = note.Note(nm, quarterLength=0.5)
            n.volume.velocity = round((90 - 30 * jj / 8) * 0.72)
            if jj == 0: n.lyric = "i"
            ml.append(n)
        for n in mr.notes:
            n.volume.velocity = 80
        t = expressions.TextExpression("rit."); t.placement = "above"; mr.insert(0, t)
        rh.append(mr); lh.append(ml)
        continue
    for h, cell in enumerate((a, b) if kind != "5" else (a,)):
        seq = cell if kind in ("4", "5") else [cell[j] for j in HALF]
        for jj, nm in enumerate(seq):
            n = note.Note(nm, quarterLength=0.25)
            n.volume.velocity = round(vel(i, h * 2 + jj * 0.25) * 0.72)
            if jj == 0 and labs[h]: n.lyric = labs[h]
            ml.append(n)
    if i == 6:   # 本人の案：7小節目の最後 E♭–G
        ml.notes[-1].pitch.nameWithOctave = "G3"
    if False and i == 15:  # 16小節目：後半は低いFを伸ばす（仮）→ 本人「Aで終わりすぎ」。左手は止めずに型を続けて A′へ流し込む
        ml.remove(list(ml.notes)[8:])
        n = note.Note("F2", quarterLength=2); n.volume.velocity = round(vel(i, 2) * 0.72); ml.append(n)
    rh.append(mr); lh.append(ml)
for p in (rh, lh):
    p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
for p in (rh, lh):
    p.getElementsByClass(stream.Measure)[15].rightBarline = bar.Barline("light-light")
ms = rh.getElementsByClass(stream.Measure)
for a, b in HAIR:
    na, nb = ms[a].notes[0], ms[b].notes[-1]
    rh.insert(0, dynamics.Crescendo(na, nb))
s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
s.metadata = metadata.Metadata(title="A′後半 動機の展開（半音ずつ上げる）／A′前半 左手 段4／A′後半 段5、右手・左手のはしご、強弱つき", composer="")
print(render(s, Path("out"), "sketch07_a32_v4"))
print("i5", i5, "VII5", VII5, "v5", v5)
print("i4", i4, "VII4", VII4, "i64", i64_4, "V4", V4)
