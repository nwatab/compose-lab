"""最初の自作進行（2026-11-28）。ボイシングは自動配置。

前半は V で止め（半終止）、後半は I で終える（全終止）。
"""
from lib.realize import satb_score

KEY = "C"
STYLE = "bach"
PROGRESSION = "I IV IV V | I IV V I"


def realize(events, k):
    return satb_score(events, k, bpm=72)
