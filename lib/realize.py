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


def satb_grand(events: list[ChordEvent], k, ts="4/4", bpm=72, program=0) -> stream.Score:
    """骨格を2段（大譜表）の4声で書く。符尾の向きで声部を区別する。

    上段：ソプラノ（符尾↑）・アルト（符尾↓）、下段：テノール（↑）・バス（↓）
    音色は既定でピアノ（program=0）。
    """
    from music21 import clef, layout

    lines = {v: stream.Part() for v in "SATB"}
    for ev in events:
        b, t, a, s = ev.pitches()
        for v, p in zip("SATB", (s, a, t, b)):
            n = note.Note(p, quarterLength=ev.beats)
            n.stemDirection = "up" if v in "ST" else "down"
            if v == "B":
                n.addLyric(ev.figure)
            lines[v].append(n)
    for v, p in lines.items():
        p.insert(0, m21meter.TimeSignature(ts))
        lines[v] = p.makeMeasures()
        lines[v].makeTies(inPlace=True)

    staves = []
    for upper, lower, cl, with_tempo in (("S", "A", clef.TrebleClef(), True), ("T", "B", clef.BassClef(), False)):
        part = stream.Part()
        part.insert(0, _inst(instrument.Piano, "Piano", program))
        mu = lines[upper].getElementsByClass(stream.Measure)
        ml = lines[lower].getElementsByClass(stream.Measure)
        for i, (m1, m2) in enumerate(zip(mu, ml)):
            m = stream.Measure(number=i + 1)
            if i == 0:
                m.insert(0, cl)
                m.insert(0, k)
                m.insert(0, m21meter.TimeSignature(ts))
                if with_tempo:
                    m.insert(0, m21tempo.MetronomeMark(number=bpm))
            for vid, src in (("1", m1), ("2", m2)):
                voice = stream.Voice(id=vid)
                for n in src.notesAndRests:
                    voice.append(n)
                m.insert(0, voice)
            part.append(m)
        staves.append(part)
    score = stream.Score(staves)
    score.insert(0, layout.StaffGroup(staves, symbol="brace", barTogether=True))
    return score
