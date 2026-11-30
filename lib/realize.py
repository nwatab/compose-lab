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


def satb_grand(events: list[ChordEvent], k, ts="4/4", bpm=72, program=0, vel=None) -> stream.Score:
    """骨格を2段（大譜表）の4声で書く。符尾の向きで声部を区別する。

    上段：ソプラノ（符尾↑）・アルト（符尾↓）、下段：テノール（↑）・バス（↓）
    音色は既定でピアノ（program=0）。
    vel = {"S": 90, "T": 90, ...} を渡すと、声部ごとの打鍵の強さを変えられる（旋律を浮かび上がらせる）。
    """
    from music21 import clef, layout

    from music21 import tie as m21tie
    lines = {v: stream.Part() for v in "SATB"}
    prev_s = None
    for ev in events:
        b, t, a, s = ev.pitches()
        for v, p in zip("SATB", (s, a, t, b)):
            n = note.Note(p, quarterLength=ev.beats)
            n.stemDirection = "up" if v in "ST" else "down"
            if vel and v in vel:
                n.volume.velocity = vel[v]
            if v == "B":
                n.addLyric(ev.figure)
            if v == "S":
                if getattr(ev, "s_held", False) and prev_s is not None and prev_s.pitch.midi == p.midi:
                    prev_s.tie = m21tie.Tie("start" if prev_s.tie is None else "continue")
                    n.tie = m21tie.Tie("stop")
                prev_s = n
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


_DEG = {"R": "root", "3": "third", "5": "fifth", "7": "seventh"}


def _pattern_pitch(token: str, ev: ChordEvent, k):
    """型の記号（R 3 5 7、' で1オクターブ上）を、その和音の実際の音にする。

    基準はバスの音。R はバスの音以上で最も低い根音、3・5・7 はその R より上で最も低い音。
    """
    from music21 import pitch as m21pitch
    up = token.count("'")
    deg = token.rstrip("'")
    rn = ev.roman(k)
    bass = ev.pitches()[0]
    root = m21pitch.Pitch(rn.root().name)
    root.octave = bass.octave
    while root.midi < bass.midi:
        root.octave += 1
    if deg == "R":
        p = root
    else:
        target = getattr(rn, _DEG[deg])
        if target is None:
            raise ValueError(f"{ev.figure} には {deg} の音がない")
        p = m21pitch.Pitch(target.name)
        p.octave = root.octave
        while p.midi <= root.midi:
            p.octave += 1
    p = p.transpose(12 * up) if up else p
    return p


def pattern_score(events: list[ChordEvent], k, lh="R 5 3 5", sub=0.25, rh="melody",
                  ts="4/4", bpm=72, rh_vel=92, lh_vel=66) -> stream.Score:
    """伴奏の型でピアノを鳴らす（2段）。

    lh : 左手の型。"R 5 3 5" のような記号の並びを、sub（拍）刻みで和音の長さいっぱい繰り返す。
         "octave" なら根音のオクターブをのばす
    rh : "melody" = ソプラノの音をのばす、"chords" = T A S の和音を8分音符で打つ
    rh_vel / lh_vel : 打鍵の強さ（MIDIベロシティ 1〜127）。旋律を前に出し、伴奏を下げる
    """
    from music21 import chord, clef, dynamics, layout

    def vel(x, v):
        x.volume.velocity = v
        return x

    rhp = new_part("Piano", 0, instrument.Piano, ts, bpm)
    lhp = new_part("Piano", 0, instrument.Piano, ts)
    rhp.insert(0, clef.TrebleClef())
    lhp.insert(0, clef.BassClef())
    for p in (rhp, lhp):
        p.insert(0, k)

    for ev in events:
        b, t, a, s = ev.pitches()
        if rh == "melody":
            rhp.append(vel(note.Note(s, quarterLength=ev.beats), rh_vel))
        else:
            for _ in range(int(ev.beats / 0.5)):
                rhp.append(vel(chord.Chord([t, a, s], quarterLength=0.5), rh_vel))

        if lh == "octave":
            r = _pattern_pitch("R", ev, k)
            notes = [chord.Chord([r.transpose(-12), r], quarterLength=ev.beats)]
        else:
            toks = lh.split()
            n = int(round(ev.beats / sub))
            notes = [note.Note(_pattern_pitch(toks[i % len(toks)], ev, k), quarterLength=sub)
                     for i in range(n)]
        notes[0].addLyric(ev.figure)
        for x in notes:
            lhp.append(vel(x, lh_vel))

    rhp.insert(0, dynamics.Dynamic("mf"))
    lhp.insert(0, dynamics.Dynamic("p"))
    score = stream.Score([rhp, lhp])
    score.insert(0, layout.StaffGroup([rhp, lhp], symbol="brace", barTogether=True))
    return score


def concat_scores(scores: list[stream.Score]) -> stream.Score:
    """2段のスコアを順につなげる（変奏曲など）。2つ目以降の音部記号・調号・拍子・テンポは省く。"""
    import copy
    from music21 import clef, key as m21key, layout

    out = [stream.Part(), stream.Part()]
    num = 1
    for si, sc in enumerate(scores):
        sc = sc.makeNotation(inPlace=False)
        parts = list(sc.parts)
        n_measures = len(parts[0].getElementsByClass(stream.Measure))
        for pi in range(2):
            ms = list(parts[pi].getElementsByClass(stream.Measure))
            if si == 0:
                for el in parts[pi].getElementsByClass(instrument.Instrument):
                    out[pi].insert(0, copy.deepcopy(el))
            for mi, m in enumerate(ms):
                m = copy.deepcopy(m)
                m.number = num + mi
                if si > 0 and mi == 0:
                    for cls in (clef.Clef, m21key.KeySignature, m21meter.TimeSignature,
                                m21tempo.MetronomeMark, instrument.Instrument):
                        for el in list(m.recurse().getElementsByClass(cls)):
                            el.activeSite.remove(el)
                out[pi].append(m)
        num += n_measures
    score = stream.Score(out)
    score.insert(0, layout.StaffGroup(out, symbol="brace", barTogether=True))
    return score


def add_ritardando(score: stream.Score, start_measure: int, bpm_from: float, bpm_to: float,
                   end_measure: int | None = None, final_bpm: float | None = None):
    """start_measure から end_measure（含む）まで、拍ごとにテンポを下げる（再生用）。

    譜面には "rit." だけを書き、細かいテンポ表示は隠す。
    final_bpm を指定すると、次の小節（最後の和音など）をそのテンポで鳴らす。
    """
    from music21 import expressions
    end_measure = end_measure or start_measure
    top = score.parts[0]
    measures = [top.measure(n) for n in range(start_measure, end_measure + 1)]
    beats = [(m, float(b)) for m in measures for b in range(int(m.barDuration.quarterLength))]
    for i, (m, off) in enumerate(beats):
        bpm = bpm_from + (bpm_to - bpm_from) * (i + 1) / len(beats)
        mm = m21tempo.MetronomeMark(number=round(bpm))
        mm.style.hideObjectOnPrint = True
        m.insert(off, mm)
    measures[0].insert(0, expressions.TextExpression("rit."))
    if final_bpm:
        nxt = top.measure(end_measure + 1)
        mm = m21tempo.MetronomeMark(number=final_bpm)
        mm.style.hideObjectOnPrint = True
        nxt.insert(0, mm)
    return score


def full_beams(score: stream.Score) -> stream.Score:
    """16分音符4つの組を、途中で切れない二重の連桁（== ==ではなく ====）でつなぐ。音は変わらない。"""
    from music21 import beam
    for part in score.parts:
        for m in part.getElementsByClass(stream.Measure):
            containers = list(m.voices) or [m]
            for c in containers:
                notes = [n for n in c.notesAndRests]
                groups: dict[int, list] = {}
                for n in notes:
                    groups.setdefault(int(n.offset), []).append(n)
                for g in groups.values():
                    if len(g) == 4 and all(n.isNote or n.isChord for n in g) and \
                            all(n.quarterLength == 0.25 for n in g):
                        for i, n in enumerate(g):
                            t = "start" if i == 0 else "stop" if i == 3 else "continue"
                            n.beams = beam.Beams()
                            n.beams.append(t)
                            n.beams.append(t)
        part.streamStatus.beams = True
    return score
