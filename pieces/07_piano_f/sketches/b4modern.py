"""B（変イ長調）1〜4小節、本人の旋律に「ショパンより新しい」響きを付ける3つの方向（Claudeの案、段階2）。
芸大和声の禁則（連続5度など）は、様式として意図的に外している（q の平行和音など）。
旋律（本人）：A♭ A♭ B♭ A♭｜B♭ C D♭ E♭｜F E♭ F D♭（D♭は4小節目いっぱいまでのばす）
  q：4度堆積の平行和音（ドビュッシー／モーダル・ジャズの響き）
  t：ティンティナブリ（ペルト）。旋律のすぐ下に主和音（A♭ C E♭）の音を1つ添え、低音はA♭とE♭をのばすだけ
  p：add9・7の和音を1小節に1つ（坂本龍一やエイナウディのような、ゆっくり変わる響き）
"""
import sys; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import stream, note, chord, meter, key, tempo, instrument, metadata, bar, clef, layout, pitch
from lib.render import render

MEL = [[("A-4", 1), ("A-4", 1), ("B-4", 1), ("A-4", 1)],
       [("B-4", 1), ("C5", 1), ("D-5", 1), ("E-5", 1)],
       [("F5", 1), ("E-5", 1), ("F5", 1), ("D-5", 1)],
       []]          # 4小節目は3小節目の D♭ をタイでのばす
SCALE = ["A-", "B-", "C", "D-", "E-", "F", "G"]

def diatonic_below(p, steps):
    """変イ長調の音階で steps 段下の音"""
    i = SCALE.index(p.name); q = pitch.Pitch(p.nameWithOctave)
    for _ in range(steps):
        i -= 1; nm = SCALE[i % 7]
        cand = pitch.Pitch(nm + str(q.octave))
        if cand.midi >= q.midi: cand.octave -= 1
        q = cand
    return q

def nearest_below(p, names, exclude_same=True, gap=1):
    best = None
    for nm in names:
        for octv in range(2, 7):
            q = pitch.Pitch(nm + str(octv))
            if q.midi <= p.midi - gap and (not exclude_same or q.pitchClass != p.pitchClass):
                if best is None or q.midi > best.midi: best = q
    return best

TRIAD = ["A-", "C", "E-"]
P_CHORDS = [(0, 4, ["A-", "C", "E-", "B-"], "A♭add9"), (4, 4, ["B-", "D-", "F", "A-", "C"], "B♭m9"),
            (8, 3, ["F", "A-", "C", "E-"], "Fm7"), (11, 5, ["D-", "F", "A-", "C"], "D♭maj7")]

def build(tag, title):
    rh, lh = stream.Part(), stream.Part()
    rh.insert(0, instrument.Piano()); lh.insert(0, instrument.Piano())
    # 旋律を「拍の通し番号 → (音, 長さ)」に
    seq, t = [], 0
    for b in MEL:
        for nm, ql in b:
            seq.append([t, pitch.Pitch(nm), ql]); t += ql
    seq[-1][2] += 4   # 最後の D♭ を4小節目までのばす
    rnotes, lnotes = [], []
    for t0, m, ql in seq:
        if tag == "q":
            a, b = diatonic_below(m, 3), diatonic_below(diatonic_below(m, 3), 3)
            rnotes.append((t0, [b, a, m], ql))
            lo = pitch.Pitch(b.nameWithOctave); lo.octave -= 1
            lnotes.append((t0, [lo], ql))
        elif tag == "t":
            tv = nearest_below(m, TRIAD)
            if ql >= 2:   # のばす音では2番目に近い主和音の音にして、短2度でぶつかり続けないようにする
                tv = nearest_below(tv, TRIAD)
            rnotes.append((t0, [tv, m], ql))
        else:
            cur = [c for c in P_CHORDS if c[0] <= t0 < c[0] + c[1]][0]
            below1 = nearest_below(m, cur[2], gap=3); below2 = nearest_below(below1, cur[2], gap=3)   # 2度で密集しないように3半音以上あける
            rnotes.append((t0, [below2, below1, m], ql))
    if tag == "t":
        lnotes = [(0, [pitch.Pitch("A-2"), pitch.Pitch("E-3")], 16)]
    if tag == "p":
        for t0, dur, names, lab in P_CHORDS:
            root = pitch.Pitch(names[0] + "2"); fifth = pitch.Pitch(names[2] + "3")
            lnotes.append((t0, [root, fifth], dur, lab))
    # 小節に流し込む（小節線をまたぐ音は分割してタイ）
    def fill(part, items, vel):
        flat = stream.Part()
        for it in items:
            t0, ps, ql = it[0], it[1], it[2]
            c = chord.Chord(ps, quarterLength=ql) if len(ps) > 1 else note.Note(ps[0], quarterLength=ql)
            c.volume.velocity = vel
            if len(it) > 3: c.lyric = it[3]
            flat.insert(t0, c)
        flat.makeMeasures(inPlace=True); flat.makeTies(inPlace=True)
        for m_ in flat.getElementsByClass(stream.Measure): part.append(m_)
    fill(rh, rnotes, 58); fill(lh, lnotes, 44)
    ms_r, ms_l = rh.getElementsByClass(stream.Measure), lh.getElementsByClass(stream.Measure)
    mm = tempo.MetronomeMark(number=96); mm.placement = "above"
    ms_r[0].insert(0, mm); ms_r[0].insert(0, key.Key("A-")); ms_r[0].insert(0, meter.TimeSignature("4/4")); ms_r[0].insert(0, clef.TrebleClef())
    ms_l[0].insert(0, key.Key("A-")); ms_l[0].insert(0, meter.TimeSignature("4/4")); ms_l[0].insert(0, clef.BassClef())
    for p in (rh, lh):
        p.getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("final")
    s = stream.Score([rh, lh]); s.insert(0, layout.StaffGroup([rh, lh], symbol="brace"))
    s.metadata = metadata.Metadata(title=f"B 1〜4小節 {title}", composer="")
    print(render(s, Path("out"), f"sketch07_b4_{tag}"))

build("q", "案q：4度の平行和音")
build("t", "案t：ティンティナブリ（ペルト風）")
build("p", "案p：add9・7の和音を1小節に1つ")
