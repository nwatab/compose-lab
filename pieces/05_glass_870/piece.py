"""05：BWV 870 の和声進行（04 と同じ）を、Glass 型の分散和音で鳴らす。

- 04 の1拍1和音を、1和音＝1小節にのばす（16小節）
- 両手とも3連符の分散和音（低・中・高）を1小節に4回くり返す。右手は左手の1オクターブ上
- 保続低音は使わない：各和音のバス（基本形・転回形）がそのまま最低音になる
- 7の和音は4音あるので、第5音を省いて3音にする（根音・第3音・第7音が残る）
"""
from fractions import Fraction

from music21 import chord, clef, note, roman, tempo

from lib.realize import new_part
from music21 import stream

KEY = "C"
STYLE = "minimal"
BPM = 120

# 04 と同じ進行。1和音＝1小節
PROGRESSION = ("I | I | V7/IV | V7/IV | IV | ii7 | viio | V7 | "
               "I | I | I | V7/IV | IV | ii65 | V42 | I6")

T = Fraction(1, 3)   # 3連符の8分音符

# 打鍵の強さの聴き比べ（--variant）。和声進行は同じ
VARIANTS = {"flat": PROGRESSION, "bass": PROGRESSION, "top": PROGRESSION, "voiced": PROGRESSION}
VARIANT = None   # None（--variant なし）＝本線：弾き分け＋ペダル＋曲全体の強弱
# 3連符の3音それぞれの強さ（左手, 右手）
VELOCITY = {
    "flat": ([64, 64, 64], [80, 80, 80]),   # 均一
    "bass": ([84, 58, 58], [92, 72, 72]),   # 各組の最初（拍の頭、一番下の音）を強く
    "top":  ([60, 60, 60], [72, 72, 96]),   # 右手の一番上の音を強く（上の線が旋律のように聞こえる）
    # ピアノで普通に弾くときの弾き分け：上（旋律）＞ 下（バス）＞ 内側。ペダルを和音ごとに踏み替える
    "voiced": ([80, 54, 58], [64, 66, 96]),
    None:     ([80, 54, 58], [64, 66, 96]),   # 本線
}
PEDAL = {"voiced", None}   # ペダルを踏む版

# 曲全体の強弱（shaped）。小節の頭の強さ。間の拍はなめらかにつなぐ（クレッシェンド／ディミヌエンド）
# 緊張が高まる和音（V⁷/IV、vii°、V⁷）へ向かって強く、解決（I、IV）で静める
LEVEL = {"p": 0.70, "mp": 0.82, "mf": 0.95, "f": 1.10, "ff": 1.22}
# 頂点は後半（15小節目）に置く：曲が後半へ向かって高まるように（前半の山は mf までに抑える）
SHAPE = ["p", "p", "mp", "mf",            # 1〜4  I I V⁷/IV V⁷/IV
         "mp", "mf", "mf", "mf",          # 5〜8  IV ii⁷ vii° V⁷（前半の山。抑えめ）
         "p", "p", "p", "mp",             # 9〜12 I I I V⁷/IV（解決して静める）
         "mf", "f", "ff", "mp"]           # 13〜16 IV ii⁶₅ V⁴₂ I⁶（曲の頂点。I⁶ は閉じきらないので p まで落とさない）


def triad3(fig, k):
    """左手の3音（低い順）。バスを C3〜B3 に置き、残りの和音の音を密集で上に積む。"""
    rn = roman.RomanNumeral(fig, k)
    tones = [p.name for p in rn.pitches]
    bass = rn.bass().name
    if len(tones) == 4:                      # 7の和音：第5音を省く（バスが第5音なら根音を省く）
        fifth = rn.fifth.name
        drop = fifth if bass != fifth else rn.root().name
        tones = [t for t in tones if t != drop]
    from music21 import pitch
    b = pitch.Pitch(bass + "3")
    out = [b]
    rest = [t for t in tones if t != bass]
    cur = b
    for _ in rest:                            # 下から近い順に積む
        cands = []
        for t in rest:
            if any(p.name == t for p in out):
                continue
            q = pitch.Pitch(t + "3")
            while q.midi <= cur.midi:
                q.octave += 1
            cands.append(q)
        nxt = min(cands, key=lambda q: q.midi)
        out.append(nxt)
        cur = nxt
    return out


LABEL = {"I": "I", "IV": "IV", "V7/IV": "V⁷/IV", "ii7": "ii⁷", "viio": "vii°", "V7": "V⁷",
         "ii65": "ii⁶₅", "V42": "V⁴₂", "I6": "I⁶"}


def realize(events, k):
    rh = new_part("Piano", 0)
    lh = new_part("Piano", 0)
    rh.insert(0, clef.TrebleClef())
    lh.insert(0, clef.BassClef())
    rh.insert(0, tempo.MetronomeMark(number=BPM))
    from music21 import dynamics
    prev = None
    shaped = VARIANT is None
    for bi, ev in enumerate(events):
        if shaped and (bi == 0 or SHAPE[bi] != SHAPE[bi - 1]):
            rh.insert(bi * 4.0, dynamics.Dynamic(SHAPE[bi]))
        lo = triad3(ev.figure, k)
        first = True
        for beat in range(int(ev.beats)):     # 1拍に3連符1組
            lv, rv = VELOCITY[VARIANT]
            if shaped:   # 次の小節の強さへ、拍ごとに近づける
                a = LEVEL[SHAPE[bi]]
                b = LEVEL[SHAPE[bi + 1]] if bi + 1 < len(SHAPE) else a
                g = a + (b - a) * beat / ev.beats
                lv = [min(127, int(v * g)) for v in lv]
                rv = [min(127, int(v * g)) for v in rv]
            for i, p in enumerate(lo):
                n = note.Note(p, quarterLength=T); n.volume.velocity = lv[i]
                if first and ev.figure != prev:   # 和音が変わった小節の頭に度数を書く
                    n.addLyric(LABEL.get(ev.figure, ev.figure))
                first = False
                lh.append(n)
                m = note.Note(p.transpose(12), quarterLength=T); m.volume.velocity = rv[i]
                rh.append(m)
        prev = ev.figure
    # 終わり：I（基本形）で閉じる。3連符を3組（3拍）弾いたあと、4拍目で和音をのばす（フェルマータ）。テンポは落とさない
    from music21 import expressions
    end_bar = sum(ev.beats for ev in events)
    up = [("C3", "C4"), ("E3", "E4"), ("G3", "G4")]
    for g in range(3):                       # 3連符を3組（3拍）
        for i, (l, r) in enumerate(up):
            n = note.Note(l, quarterLength=T); n.volume.velocity = 54 + 3 * g + (8 if i == 0 else 0)
            if g == 0 and i == 0:
                n.addLyric("I")
            lh.append(n)
            m = note.Note(r, quarterLength=T); m.volume.velocity = 58 + 3 * g + (18 if i == 2 else 0)
            rh.append(m)
    lc = chord.Chord(["C2", "C3"], quarterLength=5); lc.volume.velocity = 66     # 4拍目から次の小節までのばす
    rc = chord.Chord(["E4", "G4", "C5"], quarterLength=5); rc.volume.velocity = 74
    for c in (lc, rc):
        c.expressions.append(expressions.Fermata())
    lh.append(lc)
    rh.append(rc)
    events_beats = end_bar + 8
    s = stream.Score()
    s.insert(0, rh)
    s.insert(0, lh)
    if VARIANT in PEDAL:   # 和音が変わる小節の頭で踏み替える（同じ和音が続く間は踏んだまま）
        changes, t, prev = [], 0.0, None
        for ev in events:
            if ev.figure != prev:
                changes.append(t)
            prev = ev.figure
            t += ev.beats
        s.pedal_changes = changes + [t, events_beats + 2]   # 最後の和音は踏んだまま、のばした後もしばらく響かせる
        # 楽譜（MusicXML）にもペダル記号を書く：MuseScore などで開いたときにもペダルが効くように
        from music21 import expressions as ex
        bounds = s.pedal_changes[:-1] + [events_beats]
        lhn = list(lh.notes)
        for a, b in zip(bounds, bounds[1:]):
            seg = [n for n in lhn if a <= float(n.getOffsetInHierarchy(lh)) < b]
            if seg:
                pm = ex.PedalMark(seg[0], seg[-1])
                lh.insert(0, pm)
    return s
