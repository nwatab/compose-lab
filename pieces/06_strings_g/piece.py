"""06：弦五部の曲（耳コピの弦の曲の仕掛けを、ト長調で試す）。

骨格（調・和音・低音・旋律・ヘミオラの位置）はすべて本人が書いたもの。
Claude は伴奏の型（実現の層）だけをかぶせる：
- 4/4拍子、3連符の8分音符を4組で1小節（12/8 と同じ流れ）
- 1〜3小節（リフ）：チェロは「低音G」と「和音の動く1音」を3連符で交互に、
  ヴィオラは和音の残りの2音を3連符で交互に弾く
- 4小節目は1〜3と同じ3連符。8小節目（終わり）だけ伴奏を2分音符2つでのばす（じゃー、ジャーン）。本人の指定
- コントラバス：1・3拍目に低音G1、2・4拍目にチェロの3連符のもう一つの音（本人の指定）。どれも短く
- ヴァイオリン：旋律
"""
from fractions import Fraction

from music21 import articulations, clef, dynamics, instrument, note, roman, stream, tempo, meter, pitch

KEY = "G"
STYLE = "minimal"
BPM = 88
TITLE = "06 弦の曲（ト長調、8小節）"

# ---- 本人が書いた骨格 ----
# 2・6小節目の前半は、最初は bVI6 と書いていた。耳コピ式（低音＋動く1音の2音）にしたので
# 鳴るのは 1 と ♭3 だけになり、実質 i（同主短調の主和音、第5音省略）と読むのが自然 → i に直した
PROGRESSION = ("Isus4 I | i I | Isus4 I | V/vi V7/vi | "     # 半小節ごと
               "Isus4 I | i I6 | IV IV | V V7")   # 6小節目後半は I6（後半C を本人が採用）               # 5〜8：案a（5〜6は1〜2の繰り返し、IVでGを離れ、V→V7で半終止）
BASS = "G2 G2 | G2 G2 | G2 G2 | G2 G2 | G2 G2 | G2 B2 | C3 C3 | D3 D3"   # 1〜6はG（保続低音）、7でGを離れる。7〜8は根音（仮）
# 旋律（音, 4分音符いくつ分）。書いた音の1オクターブ上で鳴る（MEL_SHIFT）
VN = [
    [("B4", 3), ("A4", 1)],                         # 1小節目：シーーーラ（本人）
    [("B-4", 1), ("A4", 1), ("G4", 2)],             # 2小節目：シ♭・ラ・ソー。E♭/G の B♭ とぶつからないよう B→B♭（本人が案aを採用）
    [("A4", 4)],
    [("G4", 1), ("F#4", 1), ("G4", 1), ("A4", 1)],  # 4小節目：ソ・ファ♯・ソ・ラ（本人「GFGA」。調号どおり F は F♯）→ 5小節目のシへ
    [("B4", 3), ("A4", 1)],                         # 5〜6は1〜2と同じ（本人）
    [("B-4", 1), ("A4", 1), ("G4", 2)],
    [("E4", 4)],                                    # 7〜8：案3（E｜F♯）を本人が採用
    [("F#4", 4)],
]
# 7〜8小節の旋律の聴き比べ（--variant）。和声進行は同じ
MELODY78 = {
    "m1": [[("G4", 4)], [("G4", 3), ("A4", 1)]],   # 案1：4小節目の「ソー・ラ」を返して1小節目のBへ
    "m2": [[("C5", 4)], [("B4", 2), ("A4", 2)]],   # 案2：低音がGを離れるところで旋律も山（C5）
    "m3": [[("E4", 4)], [("F#4", 4)]],             # 案3：C・Dの3度をなぞる控えめな線
}
VARIANTS = {k: PROGRESSION for k in MELODY78}

# cross：旋律の4分音符を「3連符の4分音符」（3連の8分音符2つ分）にして、伴奏の3つずつの拍とずらす版。
# 耳コピの旋律の「8分音符2つ分」を、この曲の書き方（4/4＋3連符）に直したもの。音は同じ
Q3 = Fraction(2, 3)
CROSS = {
    2: [("B-4", Q3), ("A4", Q3), ("G4", Q3 + 2)],
    4: [("G4", Q3), ("F#4", Q3), ("G4", Q3), ("A4", 2)],
    6: [("B-4", Q3), ("A4", Q3), ("G4", Q3 + 2)],
}
VARIANTS["cross"] = PROGRESSION

# late：耳コピの旋律でいちばん多い形「前半は長くのばし、後半で1音だけ拍の途中から入る」（20小節目の 6｜2・4）。
# 2・6小節目だけ。シ♭を前半いっぱい、ラは3拍目の頭、ソは3拍目の途中から入って最後までのばす
T3 = Fraction(1, 3)
LATE = {
    2: [("B-4", 2), ("A4", 2 * T3), ("G4", 4 * T3)],
    6: [("B-4", 2), ("A4", 2 * T3), ("G4", 4 * T3)],
}
VARIANTS["late"] = PROGRESSION

# 5〜8小節目で下の層を変える（耳コピの曲が後半でやっていたこと。聴き比べて本人が採用）
# ・6小節目後半を I6（低音B）にして、7小節目の C へ B→C と半音で上がる（BASS と PROGRESSION に反映済み）
# ・7小節目の IV で、ヴィオラを「C・E」→ 後半「C・F♯」（♯11）に揺らす（IV_SHARP11）
# ・コントラバスは前半（1〜4小節）休み、5小節目から入る（CB_FROM）
# （チェロを「ズン・休み」にする案は、弱くなるだけなので不採用）
IV_SHARP11 = 7
CB_FROM = 5
# 保続低音の上の和音（Isus4・I・i）は、耳コピの曲と同じく「低音＋動く1音」の2音だけで鳴らす（本人が採用）
TWO_NOTE = {"Isus4", "I", "i", "I6"}
VARIANT = None

# 強弱：5小節目のシ（B）を山にして、そこから最後まで小さくしていき、静かに終わる（本人の指定）
# 4分音符ごとの強さの目安（MIDIの velocity）。小節の中は直線でつなぐ
LEVEL = {"pp": 38, "p": 50, "mp": 64, "mf": 80}
SHAPE = [  # (小節, 小節の頭, 小節の終わり)
    (1, 50, 50), (2, 50, 50), (3, 50, 64), (4, 64, 80),      # 3〜4小節で＜
    (5, 80, 71), (6, 71, 62), (7, 62, 50), (8, 50, 38),      # 5小節目の頭が山、そこから8小節目まで＞
]
MARKS = [(1, 0, "p"), (5, 0, "mf"), (8, 2, "pp")]            # (小節, 拍の位置, 記号)
HAIRPINS = [("cresc", 3, 4), ("dim", 5, 8)]                  # (種類, 始まりの小節, 終わりの小節)
ACCOMP = 0.8
BEAT_ACCENT = 1.12   # 拍の頭の強さ（ほかの3連符の音に対する倍率）   # 伴奏は旋律より一段弱く

MEL_SHIFT = 12     # 旋律を書いた音より1オクターブ上で鳴らす（本人賛成）
DOUBLE_FROM = 5    # 5小節目（強弱の山）から Vn I が1オクターブ上を重ねる（本人賛成）

HALVES = {8}   # 終わりの小節だけ伴奏を2分音符2つで（じゃー、ジャーン）。4小節目は1〜3と同じ3連符（本人の指定）

T = Fraction(1, 3)   # 3連符の8分音符
BASSES = BASS.replace("|", " ").split()
PEDAL = "G"


def tones(fig, k):
    """和音の構成音（音名）。sus4 は第5音を足す（music21 は G・C しか返さないため）。"""
    rn = roman.RomanNumeral(fig, k)
    names = [p.name for p in rn.pitches]
    if "sus4" in fig:
        names.append(rn.root().transpose("P5").name)
    return names


def place(name, low):
    """音名 name を、low 以上で一番低い高さに置く。"""
    p = pitch.Pitch(name + low[-1])
    while p < pitch.Pitch(low):
        p.octave += 1
    return p


def voices(fig, k, bass="G2"):
    """（チェロの動く1音, ヴィオラの2音）を決める。低音と同じ音名は除く。"""
    bname = pitch.Pitch(bass).name
    others = [t for t in tones(fig, k) if t != bname]
    low = pitch.Pitch(bass).transpose(1).nameWithOctave        # チェロの動く音は低音より上
    cello = place(others[0] if "sus4" in fig else sorted(others, key=lambda t: place(t, low).ps)[0], low)
    # ヴィオラはチェロと違う音を2つ優先（V7/vi で導音 D♯ が抜けないように）。足りなければ全部から選ぶ
    pool = [t for t in others if t != cello.name]
    if len(pool) < 2:
        pool = others
    rest = sorted({place(t, "A3").ps: place(t, "A3") for t in pool}.values(), key=lambda p: p.ps)
    return cello, rest[:2] if len(rest) >= 2 else rest * 2


def label(fig, b, h):
    """コントラバスの下に書く度数。最初だけ調を宣言する。"""
    t = fig.replace("b", "♭", 1) if fig.startswith("b") else fig
    return ("G: " + t) if (b, h) == (0, 0) else t


def realize(events, k):
    halves = [(e.figure) for e in events]          # 半小節ごとの度数（8個）
    parts = {}
    for name, cls, prog in [("Violin I", instrument.Violin, 40), ("Violin II", instrument.Violin, 40),
                            ("Viola", instrument.Viola, 41),
                            ("Violoncello", instrument.Violoncello, 42), ("Contrabass", instrument.Contrabass, 43)]:
        p = stream.Part()
        inst = cls(); inst.midiProgram = prog
        inst.partName = name
        p.insert(0, inst)
        parts[name] = p
    nbar = len(halves) // 2
    for b in range(nbar):
        ms = {n: stream.Measure(number=b + 1) for n in parts}
        if b == 0:
            for n, m in ms.items():
                m.insert(0, k)
                m.insert(0, meter.TimeSignature("4/4"))
                m.insert(0, {"Violin I": clef.TrebleClef(), "Violin II": clef.TrebleClef(), "Viola": clef.AltoClef()}.get(n, clef.BassClef()))
            mm = tempo.MetronomeMark(number=BPM); mm.placement = "above"
            ms["Violin I"].insert(0, mm)
        for h in range(2):
            fig = halves[2 * b + h]
            bass = BASSES[2 * b + h]
            vc, (va1, va2) = voices(fig, k, bass)
            if fig in TWO_NOTE:
                # 耳コピの曲と同じ書き方：低音と「動く1音」の2音だけ。ヴィオラはチェロの1オクターブ上をなぞる
                va1, va2 = pitch.Pitch(bass).transpose(12), vc.transpose(12)
            if b + 1 == IV_SHARP11:
                # IV の根音と3度（C・E）、後半は根音と♯4（C・F♯）。耳コピの IV(+♯11) と同じ揺らし方
                va1, va2 = pitch.Pitch("C4"), pitch.Pitch("E4" if h == 0 else "F#4")
            off0 = 2 * h
            from music21 import chord
            if b + 1 in HALVES:       # 2分音符で和音をのばす（じゃー、ジャーン）
                vcn = note.Note(bass, quarterLength=2); vcn.addLyric(label(fig, b, h))
                ms["Violoncello"].insert(off0, vcn)
                ms["Viola"].insert(off0, chord.Chord([va1, va2], quarterLength=2))
                ms["Contrabass"].insert(off0, note.Note(pitch.Pitch(bass).transpose(-12), quarterLength=2))
                continue
            for i in range(6):        # 3連符の8分音符を6つ（交互）
                o = off0 + i * T
                vcn = note.Note(bass if i % 2 == 0 else vc, quarterLength=T)
                if i == 0 and not (2 * b + h > 0 and halves[2 * b + h - 1] == fig):   # 同じ和音が続くときは書かない
                    vcn.addLyric(label(fig, b, h))   # 度数はチェロの下に（コントラバスは前半休むため）
                ms["Violoncello"].insert(o, vcn)
                ms["Viola"].insert(o, note.Note(va1 if i % 2 == 0 else va2, quarterLength=T))
            # 1・3拍目は低音G、2・4拍目はチェロの3連符のもう一つの音（1オクターブ下）。どれも短く
            other = vc.transpose(-12)
            if b + 1 < CB_FROM:
                continue
            # 拍ごとに「3連符の1つ目だけ」を短く（ギコギコさせず歯切れよく。本人の指定）。残り2つは休み
            for o, pp in ((off0, pitch.Pitch(bass).transpose(-12)), (off0 + 1, other)):
                cb = note.Note(pp, quarterLength=T); cb.articulations.append(articulations.Staccato())
                ms["Contrabass"].insert(o, cb)
                ms["Contrabass"].insert(o + T, note.Rest(quarterLength=2 * T))
        o = 0
        vn = VN[:6] + MELODY78[VARIANT] if VARIANT in MELODY78 else list(VN)
        if VARIANT in ("cross", "late"):
            alt = CROSS if VARIANT == "cross" else LATE
            vn = [alt.get(i + 1, bar) for i, bar in enumerate(vn)]
        for nm, ql in vn[b]:
            # 旋律の本体は Vn II で、書いた音の1オクターブ上（伴奏より上に出すため）。
            # Vn I は DOUBLE_FROM 小節目から、さらに1オクターブ上で重ねる（耳コピの曲と同じ手）
            mel = note.Rest(quarterLength=ql) if nm == "r" else note.Note(pitch.Pitch(nm).transpose(MEL_SHIFT), quarterLength=ql)
            ms["Violin II"].insert(o, mel)
            if b + 1 >= DOUBLE_FROM:
                ms["Violin I"].insert(o, note.Rest(quarterLength=ql) if nm == "r" else
                                      note.Note(pitch.Pitch(nm).transpose(MEL_SHIFT + 12), quarterLength=ql))
            o += ql
        if b + 1 < DOUBLE_FROM:   # Vn I が入る前の小節は全休符1つ
            ms["Violin I"].insert(0, note.Rest(quarterLength=4))
        if b + 1 < CB_FROM:       # コントラバスが入る前の小節も全休符1つ
            ms["Contrabass"].insert(0, note.Rest(quarterLength=4))
        for n, m in ms.items():
            parts[n].append(m)
    shape_dynamics(parts)
    # コントラバスは実音の1オクターブ上に書く（楽譜は G2、音は G1）
    parts["Contrabass"].atSoundingPitch = True
    s = stream.Score(list(parts.values()))
    return s


def level_at(t):
    """曲の頭からの位置 t（4分音符単位）での強さ。"""
    b = int(t // 4)
    _, a, z = SHAPE[min(b, len(SHAPE) - 1)]
    x = (t - 4 * b) / 4
    return a + (z - a) * x


def shape_dynamics(parts):
    """強弱記号・松葉（楽譜）と、音ごとの強さ（MIDI）を入れる。"""
    for name, part in parts.items():
        f = 1.0 if name.startswith("Violin") else ACCOMP
        ms = {m.number: m for m in part.getElementsByClass(stream.Measure)}
        for bar, off, mark in MARKS:
            if (name == "Violin I" and bar < DOUBLE_FROM) or (name == "Contrabass" and bar < CB_FROM):
                continue
            d = dynamics.Dynamic(mark); d.placement = "below"
            ms[bar].insert(off, d)
        for m in ms.values():
            for n in m.notes:
                # のばす音は、鳴っているあいだの平均の強さで
                t0 = 4 * (m.number - 1) + float(n.offset)
                t1 = t0 + float(n.quarterLength)
                v = (level_at(t0) + level_at(t1 - 1e-6)) / 2 * f
                # 内声（ヴィオラ・チェロ）の3連符は、拍の頭（3連符の1つ目）をほんの少し強く。
                # 楽譜には書かず、演奏の拍感として音だけに入れる（本人の指定）
                if name in ("Viola", "Violoncello") and n.quarterLength == T and float(n.offset) % 1 == 0:
                    v *= BEAT_ACCENT
                n.volume.velocity = int(v)
        for kind, b0, b1 in HAIRPINS:
            ns = [n for b in range(b0, b1 + 1) for n in ms[b].notes]
            if not ns:     # その区間で休んでいるパート（5小節目までの Vn I）には付けない
                continue
            first, last = ns[0], ns[-1]
            part.insert(0, dynamics.Crescendo(first, last) if kind == "cresc" else dynamics.Diminuendo(first, last))
