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


def parse(rows, k: m21key.Key) -> list[ChordEvent]:
    """(figure, beats, voicing) のタプル列を検証しつつ ChordEvent に変換する。

    ボイシングの音が度数の構成音に含まれない場合はエラーにする
    （骨格段階では非和声音を置かない、という約束）。
    """
    events = []
    for figure, beats, voicing in rows:
        ev = ChordEvent(figure, beats, voicing)
        chord_pcs = {p.pitchClass for p in ev.roman(k).pitches}
        for p in ev.pitches():
            if p.pitchClass not in chord_pcs:
                raise ValueError(f"{figure}: {p.nameWithOctave} は {figure} の構成音ではない")
        events.append(ev)
    return events
