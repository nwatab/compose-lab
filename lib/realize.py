"""実現（realization）の部品。骨格をどう鳴らすかはここと各 piece.py に書く。"""
from music21 import instrument, meter as m21meter, note, pitch, stream, tempo as m21tempo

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


def _respell(p_new, p_ref, ev, k):
    """装飾で生まれた音の綴り（シャープ／フラット）を、和音と調に合わせる。"""
    from music21 import pitch as m21pitch
    names = {q.pitchClass: q.name for q in k.getPitches()[:7]}
    for q in ev.roman(k).pitches:
        names[q.pitchClass] = q.name
    if p_new.pitchClass in names:
        q = m21pitch.Pitch(names[p_new.pitchClass])
        q.octave = 4
        q.octave += (p_new.midi - q.midi) // 12
        return q
    return p_new



def _literal(fig: str, beats: float) -> list[tuple[int | None, float]]:
    """拍の音を直接書いた文字列を (midi, 長さ) の列にする。

    "E5.G5.C5.Bb5"         → 拍を等分（4音なら16分）
    "E3:32.D3:32.C3:16"    → ":32" ":16" ":8" で長さを指定（拍の長さと一致しなければエラー）
    "r" は休符。
    """
    toks = fig.split(".")
    out = []
    explicit = any(":" in t for t in toks)
    for t in toks:
        name, _, d = t.partition(":")
        ql = (4.0 / int(d)) if explicit else beats / len(toks)
        midi = None if name == "r" else pitch.Pitch(name.replace("b", "-") if len(name) > 2 else name).midi
        out.append((midi, ql))
    if abs(sum(q for _, q in out) - beats) > 1e-6:
        raise ValueError(f"{fig}: 長さの合計 {sum(q for _, q in out)} が拍の長さ {beats} と合わない")
    return out

def satb_grand(events: list[ChordEvent], k, ts="4/4", bpm=72, program=0, vel=None,
               figures=None) -> stream.Score:
    """骨格を2段（大譜表）の4声で書く。符尾の向きで声部を区別する。

    上段：ソプラノ（符尾↑）・アルト（符尾↓）、下段：テノール（↑）・バス（↓）
    音色は既定でピアノ（program=0）。
    vel = {"S": 90, "T": 90, ...} を渡すと、声部ごとの打鍵の強さを変えられる（旋律を浮かび上がらせる）。
    figures = {"S": "pass pass ... | ...", "T": ...} を渡すと、拍ごとの装飾（lib/figures.py）を付ける。
    装飾モードでは、動かない声部で同じ音が続くところはタイでのばす。
    """
    from music21 import clef, layout

    from music21 import tie as m21tie
    from .figures import parse_figures, realize_beat, realize_comp, realize_run

    figs = {v: parse_figures(figures.get(v), len(events)) if figures else None for v in "SATB"}
    lines = {v: stream.Part() for v in "SATB"}
    last = {v: None for v in "SATB"}   # 各声部の直前の音（タイでつなぐため）
    for i, ev in enumerate(events):
        b, t, a, s = ev.pitches()
        nxt = events[i + 1].pitches() if i + 1 < len(events) else None
        for v, p, j in zip("SATB", (s, a, t, b), (3, 2, 1, 0)):
            fig = figs[v][i] if figs[v] else None
            sfig = figs["S"][i] if figs["S"] else None
            literal = sfig is not None and "." in sfig     # 例 "E5.G5.C5.Bb5"：その拍の16分音符を直接書く
            comp = sfig in ("comp", "run") or literal    # アルトをソプラノの線に吸収する部品
            if fig == "rest":          # その声部をこの拍は鳴らさない（片手で届かないときなど）
                r = note.Rest(quarterLength=ev.beats)
                r.style.hideObjectOnPrint = True   # 声部がないところに休符は書かない（バッハの楽譜と同じ）
                lines[v].append(r)
                last[v] = None
                continue
            if v == "A" and comp:      # 複旋律：アルトはソプラノの線に吸収されるので、独立しては鳴らさない
                r = note.Rest(quarterLength=ev.beats)
                r.style.hideObjectOnPrint = True   # 楽譜に休符を並べない（1本の線として見せる）
                lines[v].append(r)
                last[v] = None
                continue
            if v == "S" and literal:
                seq = _literal(sfig, ev.beats)
            elif v == "S" and sfig == "run":
                seq = realize_run(s, nxt[3] if nxt else None, ev.roman(k), k, ev.beats)
            elif v == "S" and comp:
                seq = realize_comp(a, s, nxt[2] if nxt else None, nxt[3] if nxt else None,
                                   ev.roman(k), k, ev.beats)
            elif fig and "." in fig:   # ソプラノ以外でも、その拍の音を直接書ける（例 "C4.B3.A3.B3"）
                seq = _literal(fig, ev.beats)
            elif fig and fig != "hold":
                k_rn = ev.roman(k)
                seq = realize_beat(fig, p, nxt[j] if nxt else None, k_rn, k, ev.beats)
            else:
                seq = [(p.midi, ev.beats)]
            for idx, (m, ql) in enumerate(seq):
                if m is None:
                    lines[v].append(note.Rest(quarterLength=ql))
                    last[v] = None
                    continue
                n = note.Note(m, quarterLength=ql)
                n.pitch = _respell(n.pitch, p, ev, k)
                n.stemDirection = "up" if v in "ST" else "down"
                if vel and v in vel:
                    n.volume.velocity = vel[v]
                if v == "B" and idx == 0:
                    n.addLyric(ev.figure)
                # のばす：掛留の指定（ソプラノの ~）か、装飾モードで「動かない声部」の同じ音
                hold_here = (v == "S" and getattr(ev, "s_held", False)) or \
                            (figures is not None and (fig in (None, "hold")) and len(seq) == 1)
                prev = last[v]
                if idx == 0 and hold_here and prev is not None and prev.pitch.midi == m:
                    # のばす：前の音を長くする（4分のタイを並べず、小節線をまたぐところだけタイになる）
                    prev.quarterLength += ql
                    lines[v].coreElementsChanged()
                    continue
                last[v] = n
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
