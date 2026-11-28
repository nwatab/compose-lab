"""最初の自作進行（2026-11-28）。ボイシングは自動配置。

前半は V で止め（半終止）、後半は I で終える（全終止）。
"""
from lib.realize import satb_grand

KEY = "C"
STYLE = "bach"
PROGRESSION = "I IV IV V | I IV V I"

# 聴き比べ用（python build.py pieces/03_first_progression --variant ii）
VARIANTS = {
    "ii": "I ii IV V | I IV V I",   # 2拍目の IV を ii に
}


def realize(events, k):
    return satb_grand(events, k, bpm=72)
