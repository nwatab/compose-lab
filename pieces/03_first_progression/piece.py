"""最初の自作進行（2026-11-28）。ボイシングは自動配置。

前半は V で止め（半終止）、後半は I で終える（全終止）。
"""
from lib.realize import add_ritardando, concat_scores, pattern_score, satb_grand

KEY = "C"
STYLE = "bach"
PROGRESSION = "I IV IV V | I IV V I"
MELODY = "E F C D | E F D C"   # ミファドレ ミファレド（後半を案Bに。前は ミラシド）

# 聴き比べ用（python build.py pieces/03_first_progression --variant ii）
VARIANTS = {
    "ii": "I ii IV V | I IV V I",   # 2拍目の IV を ii に
}

# 伴奏の型（python build.py pieces/03_first_progression --texture arp）
# 和声リズムは1拍のまま、左手は16分音符
TEXTURE = None  # None = 4声のまま（satb_grand）
TEXTURES = {
    "arp":     dict(lh="R 5 R' 3'", sub=0.25, rh="melody"),   # A. アルペジオ
    "alberti": dict(lh="R 5 3 5",   sub=0.25, rh="melody"),   # B. アルベルティ・バス
    "chords":  dict(lh="octave",              rh="chords"),   # C. 和音の刻み
}


# 変奏曲：同じ2小節を、伴奏の型を変えながら続ける（静 → 動）
# python build.py pieces/03_first_progression --texture variations
SEQUENCE = [None, "arp", "alberti", "chords"]   # None = 4声（主題）


def _one(events, k, texture):
    if texture:
        return pattern_score(events, k, bpm=72, **TEXTURES[texture])
    return satb_grand(events, k, bpm=72)


def _coda(events, k):
    """終わり：最後の I を強拍で打ち直し、全音符＋フェルマータでのばす（じゃ〜ん）。"""
    from music21 import expressions
    from lib.model import ChordEvent
    last = events[-1]
    sc = satb_grand([ChordEvent(last.figure, 4, last.voicing)], k, bpm=72)
    for n in sc.recurse().notes:
        n.expressions.append(expressions.Fermata())
    return sc


def _final_cadence(sc, measure, v_event):
    """古典派の定番の終わり：最後の小節の3拍目からは刻みをやめ、V を1回「ダン」と打つ（1拍）。
    4拍目は休符にして、次の小節の I（ダーン）へ。

    そのまま次の小節の I（じゃ〜ん）へ。骨格の4拍目の I は、強拍の I に吸収される形になる。
    """
    from music21 import chord, note
    b, t, a, s_ = v_event.pitches()
    for part, notes in zip(sc.parts, ([t, a, s_], [b.transpose(-12), b])):
        m = part.measure(measure)
        for n in list(m.recurse().notesAndRests):
            if n.getOffsetInHierarchy(m) >= 2:
                n.activeSite.remove(n)
        c = chord.Chord(notes, quarterLength=1)
        c.volume.velocity = 100
        if part is sc.parts[1]:
            c.addLyric(v_event.figure)
        m.insert(2, c)
        m.insert(3, note.Rest(quarterLength=1))
    return sc


def realize(events, k):
    if TEXTURE == "variations":
        sc = concat_scores([_one(events, k, t) for t in SEQUENCE] + [_coda(events, k)])
        last = 2 * len(SEQUENCE)                   # 最後の変奏の2小節目
        # ダン（V）→ ダーン（I）。rit. は付けない（V をのばすだけで十分減速して聞こえるため）
        # 付けたくなったら：sc = add_ritardando(sc, last, 72, 64, final_bpm=60)
        return _final_cadence(sc, last, events[-2])
    return _one(events, k, TEXTURE)
