"""最初の自作進行（2026-11-28）。ボイシングは自動配置。

前半は V で止め（半終止）、後半は I で終える（全終止）。
"""
from lib.realize import pattern_score, satb_grand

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


def realize(events, k):
    if TEXTURE:
        return pattern_score(events, k, bpm=72, **TEXTURES[TEXTURE])
    return satb_grand(events, k, bpm=72)
