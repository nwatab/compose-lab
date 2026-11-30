"""骨格（skeleton）の最小データモデル。

骨格 = 和音イベントの列。各イベントは
    度数 (figure)、長さ (拍)、ボイシング "B T A S"
を持つ。テクスチャ（実現）や楽器はここには入れない。
"""
from dataclasses import dataclass
from music21 import key as m21key, pitch, roman

VOICES = ("B", "T", "A", "S")  # 低い順


@dataclass
class ChordEvent:
    figure: str           # 例 "V7", "ii6", "VI"
    beats: float          # 四分音符単位の長さ
    voicing: str          # "C3 G3 E4 C5"（B T A S の順）

    def pitches(self) -> list[pitch.Pitch]:
        ps = [pitch.Pitch(n) for n in self.voicing.split()]
        if len(ps) != 4:
            raise ValueError(f"{self.figure}: ボイシングは4音 (B T A S) で書く: {self.voicing!r}")
        return ps

    def roman(self, k: m21key.Key) -> roman.RomanNumeral:
        return roman.RomanNumeral(self.figure, k)


def from_progression(text: str, beats_per_bar: float = 4) -> list[tuple]:
    """スマホでも書きやすい書式を (度数, 拍) の列に変換する。

    "I IV V I | vi ii6 V7 - | I"
    - "|" で小節を区切り、小節内の和音は等分する
    - "-" は直前の和音をのばす
    """
    rows: list[list] = []
    for bar in text.split("|"):
        toks = bar.split()
        if not toks:
            continue
        unit = beats_per_bar / len(toks)
        for t in toks:
            if t == "-":
                rows[-1][1] += unit
            else:
                rows.append([t, unit])
    return [tuple(r) for r in rows]


def parse_melody(text: str | None, n: int) -> list[str | None] | None:
    """MELODY = "E F F D | E A D C" のような、和音1つにつき1音のソプラノ指定を読む。

    "?" はその和音のソプラノを自由（自動）にする。"|" は読みやすさのためだけで無視する。
    オクターブは省略すると自動。"B4" のように数字を付けると固定する（C4 = 中央のド）。
    """
    if not text:
        return None
    toks = [t for t in text.replace("|", " ").split()]
    if len(toks) != n:
        raise ValueError(f"MELODY の音の数（{len(toks)}）が和音の数（{n}）と合わない")
    return [None if t == "?" else t[0] + t[1:].replace("b", "-") for t in toks]


def parse_bass(text: str | None, n: int) -> list[str | None] | None:
    """BASS = "C2 C2 ... | F2 E2" のような、和音1つにつき1音のバス指定を読む（オクターブ必須、"?" は自動）。

    和音の構成音でない音も書ける（保続低音）。
    """
    if not text:
        return None
    toks = text.replace("|", " ").split()
    if len(toks) != n:
        raise ValueError(f"BASS の音の数（{len(toks)}）が和音の数（{n}）と合わない")
    return [None if t == "?" else t[0] + t[1:].replace("b", "-") for t in toks]


def parse(rows, k: m21key.Key, melody: str | None = None, bass: str | None = None) -> list[ChordEvent]:
    """(度数, 拍[, ボイシング]) の列を検証しつつ ChordEvent に変換する。

    ボイシングを省いた和音は lib.voicing.auto_voice で自動配置する
    （書いたボイシングは固定したまま、残りだけを埋める）。
    ボイシングの音が度数の構成音に含まれない場合はエラーにする
    （骨格段階では非和声音を置かない、という約束）。
    """
    from .voicing import auto_voice

    rows = [tuple(r) for r in rows]
    pinned = {i: r[2] for i, r in enumerate(rows) if len(r) > 2 and r[2]}
    basses = parse_bass(bass, len(rows))
    voicings = auto_voice([r[0] for r in rows], k, pinned, parse_melody(melody, len(rows)), basses)

    events = []
    for i, ((figure, beats, *_), voicing) in enumerate(zip(rows, voicings)):
        ev = ChordEvent(figure, beats, voicing)
        chord_pcs = {p.pitchClass for p in ev.roman(k).pitches}
        pedal = bool(basses and basses[i])
        for p in ev.pitches()[1 if pedal else 0:]:   # 指定したバスは構成音でなくてよい
            if p.pitchClass not in chord_pcs:
                raise ValueError(f"{figure}: {p.nameWithOctave} は {figure} の構成音ではない")
        events.append(ev)
    return events
