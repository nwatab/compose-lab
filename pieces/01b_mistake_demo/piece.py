"""lint の動作確認用。01_chorale の IV→V だけ、よくある誤りに書き換えたもの。

IV (F3 A3 F4 C5) → V (G3 B3 D4 D5)：外声が F–C から G–D へ同方向に動く = 連続5度
"""
from lib.realize import satb_score

KEY = "C"
STYLE = "bach"

SKELETON = [
    ("I",  1, "C3 G3 E4 C5"),
    ("IV", 1, "F3 A3 F4 C5"),
    ("V",  1, "G3 B3 D4 D5"),
    ("I",  1, "C3 G3 E4 C5"),
]


def realize(events, k):
    return satb_score(events, k, bpm=72)
