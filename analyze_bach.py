"""バッハのコラールを度数分析し、骨格の書式（SKELETON）で書き出す。

使い方: python analyze_bach.py bach/bwv66.6
        python analyze_bach.py bach/bwv66.6 --lint   # 自作の lint をバッハ自身にかける

度数表記は music21 の慣習に従う（短調の VII が bVII と出るなど）。
拍頭の4声をそのまま拾うので、経過音などの非和声音が混ざると度数が崩れる。
「バッハがどこで規則を破っているか（または lint が誤検出しているか）」を見る教材として使う。
"""
import argparse

from music21 import chord, corpus, roman

from lib import lint
from lib.model import ChordEvent


def skeleton_from_chorale(name: str, max_measures: int | None = None):
    s = corpus.parse(name)
    k = s.analyze("key")
    parts = s.parts[:4]  # S A T B
    flat = [p.flatten().notes for p in parts]
    end = s.highestTime if max_measures is None else max_measures * 4
    rows = []
    off = 0.0
    while off < end:
        voices = []
        for notes in flat:
            hit = [n for n in notes if n.offset <= off < n.offset + n.quarterLength]
            voices.append(hit[0].pitches[0] if hit else None)
        if None not in voices:
            s_, a, t, b = voices
            rn = roman.romanNumeralFromChord(
                chord.Chord([b, t, a, s_]), k)
            rows.append((rn.figure, 1, " ".join(p.nameWithOctave for p in (b, t, a, s_))))
        off += 1.0
    return k, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?", default="bach/bwv66.6")
    ap.add_argument("--measures", type=int, default=4)
    ap.add_argument("--lint", action="store_true")
    a = ap.parse_args()

    k, rows = skeleton_from_chorale(a.name, a.measures)
    print(f"# {a.name}  key={k}")
    print("SKELETON = [")
    for r in rows:
        print(f"    {r!r},")
    print("]")
    if a.lint:
        events = [ChordEvent(*r) for r in rows]
        print("\n" + lint.report(lint.check(events, k, style="bach")))


if __name__ == "__main__":
    main()
