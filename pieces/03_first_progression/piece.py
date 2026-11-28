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


def realize(events, k):
    if TEXTURE == "variations":
        sc = concat_scores([_one(events, k, t) for t in SEQUENCE] + [_coda(events, k)])
        last = 2 * len(SEQUENCE)                   # 最後の変奏の2小節目
        return add_ritardando(sc, last, 72, 52, final_bpm=44)   # rit. → じゃ〜ん
    return _one(events, k, TEXTURE)
