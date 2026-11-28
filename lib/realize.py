"""実現（realization）の部品。骨格をどう鳴らすかはここと各 piece.py に書く。"""
from music21 import instrument, meter as m21meter, note, stream, tempo as m21tempo

from .model import ChordEvent


def _inst(cls, name, program):
    i = cls()
    i.partName = name
    i.midiProgram = program
    return i


def new_part(name, program, cls=instrument.Instrument, ts="4/4", bpm=None):
    p = stream.Part()
    p.insert(0, _inst(cls, name, program))
    p.insert(0, m21meter.TimeSignature(ts))
    if bpm:
        p.insert(0, m21tempo.MetronomeMark(number=bpm))
    return p


def satb_score(events: list[ChordEvent], k, ts="4/4", bpm=72) -> stream.Score:
    """骨格をそのまま4声の合唱として鳴らす（コラールの素の形）。"""
    names = [("Soprano", instrument.Soprano), ("Alto", instrument.Alto),
             ("Tenor", instrument.Tenor), ("Bass", instrument.Bass)]
    parts = [new_part(n, 52, c, ts, bpm if i == 0 else None) for i, (n, c) in enumerate(names)]
    for p in parts:
        p.insert(0, k)
    for ev in events:
        ps = ev.pitches()  # B T A S
        for v, p in zip((3, 2, 1, 0), parts):  # S A T B の順にパートへ
            n = note.Note(ps[v], quarterLength=ev.beats)
            if p is parts[3]:
                n.addLyric(ev.figure)  # バスの下に度数を表示
            p.append(n)
    return stream.Score(parts)


def piano_score(events: list[ChordEvent], k, ts="4/4", bpm=72) -> stream.Score:
    """骨格をピアノで鳴らす。右手 = S A、左手 = T B（大譜表）。"""
    from music21 import chord, clef, layout

    rh = new_part("Piano", 0, instrument.Piano, ts, bpm)
    lh = new_part("Piano", 0, instrument.Piano, ts)
    rh.insert(0, clef.TrebleClef())
    lh.insert(0, clef.BassClef())
    for p in (rh, lh):
        p.insert(0, k)
    for ev in events:
        b, t, a, s = ev.pitches()
        rh.append(chord.Chord([a, s], quarterLength=ev.beats))
        c = chord.Chord([b, t], quarterLength=ev.beats)
        c.addLyric(ev.figure)
        lh.append(c)
    score = stream.Score([rh, lh])
    score.insert(0, layout.StaffGroup([rh, lh], symbol="brace", barTogether=True))
    return score
