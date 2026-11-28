"""段階1：コラール。骨格をそのまま4声で鳴らす。

ハ長調、3小節。I–IV–V–I | vi–ii6–V7 | I
"""
from lib.realize import satb_grand

KEY = "C"
STYLE = "bach"

# (度数, 拍, "B T A S")
SKELETON = [
    ("I",   1, "C3 G3 E4 C5"),
    ("IV",  1, "F3 A3 F4 C5"),
    ("V",   1, "G2 G3 D4 B4"),
    ("I",   1, "C3 G3 E4 C5"),

    ("vi",  1, "A2 A3 E4 C5"),
    ("ii6", 1, "F3 A3 D4 D5"),
    ("V7",  2, "G3 B3 F4 D5"),

    ("I",   4, "C3 C4 E4 C5"),
]


def realize(events, k):
    return satb_grand(events, k, bpm=72)
