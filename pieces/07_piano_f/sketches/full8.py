"""通し 第4版（本人「自然に入っていく感じ」「予告しつつコントラストを、別の曲が始まったようには聞かせたくない」）。
つなぎは Claude の案：
  A′→B：32小節目は左手のうねりを8分音符に落として rit.。そのあと2小節のつなぎ（33〜34）を足す。
        33：左手は同じうねりを4分音符でさらにゆっくり、右手はコラールの頭（A♭ A♭ B♭）を単音で予告（♩=80、mp）
        34：バスを F→E♭ に下げるだけで、へ短調の i が変イ長調の和音（A♭/E♭）に変わる。右手は A♭ をのばす（♩=72、p）
        → B（♩=66）
  B→A：Bの最後の2小節で accel.（15小節目 ♩=74、16小節目 ♩=84）。16小節目の後半、左手はAのうねうね（A♭ G F G）を8分音符で先に始める
        → 最後のA（♩=96）"""
import sys, copy; sys.path.insert(0, "/home/claude/compose-lab")
from pathlib import Path
from music21 import converter, stream, layout, metadata, bar, instrument, tempo, note, chord, dynamics, expressions
from lib.render import render

def mm(n):
    m = tempo.MetronomeMark(number=n); m.placement = "above"; return m

A = converter.parse("out/sketch07_a32_v4.musicxml")
B = converter.parse("/home/claude/compose-lab/pieces/07b_chorale_sketch/out/07b_chorale_sketch.musicxml")
F = converter.parse("out/sketch07_afinal.musicxml")

def bridge():
    r1, l1, r2, l2 = (stream.Measure() for _ in range(4))
    r1.insert(0, mm(80)); d = dynamics.Dynamic("mp"); d.placement = "below"; r1.insert(0, d)
    for nm, ql in (("A-4", 2), ("A-4", 1), ("B-4", 1)):
        n = note.Note(nm, quarterLength=ql); n.volume.velocity = 52; r1.append(n)
    for nm in ("F2", "E2", "F2", "C3"):
        n = note.Note(nm, quarterLength=1); n.volume.velocity = 40; l1.append(n)
    l1.notes[0].lyric = "i"
    # 34小節目（本人 2026-12-13）：2分音符にし、3拍目にソプラノとバスだけの2音を足す（テンポ68は本人の意図ではコラールの方。34小節目は72のまま）
    r2.insert(0, mm(72)); d = dynamics.Dynamic("p"); d.placement = "below"; r2.insert(0, d)
    for ql, vel_ in ((2, 44), (2, 40)):
        n = note.Note("A-4", quarterLength=ql); n.volume.velocity = vel_; r2.append(n)
    c = chord.Chord(["E-2", "A-2", "C3"], quarterLength=2); c.volume.velocity = 36; c.lyric = "I₆⁴（変イ長調）"; l2.append(c)
    n = note.Note("E-2", quarterLength=2); n.volume.velocity = 34; l2.append(n)   # 3拍目：バスだけ（右手のA♭と2音）
    return [(r1, l1), (r2, l2)]

def measures(sc):
    return list(zip(sc.parts[0].getElementsByClass(stream.Measure), sc.parts[1].getElementsByClass(stream.Measure)))

seq = []
seq += [(copy.deepcopy(a), copy.deepcopy(b), "A") for a, b in measures(A)]
seq += [(a, b, "bridge") for a, b in bridge()]
bm = [(copy.deepcopy(a), copy.deepcopy(b), "B") for a, b in measures(B)]
# Bの最後の2小節で accel.
bm[14][0].insert(0, mm(74)); t = expressions.TextExpression("accel."); t.placement = "above"; bm[14][0].insert(0, t)
bm[15][0].insert(0, mm(84))
# 16小節目の後半：下段の音（vi6）を、Aのうねうね（A♭ G F G）の8分音符に置き換える
lo16 = bm[15][1]
for v in lo16.voices:
    for n in list(v.notes):
        if n.offset >= 2:
            v.remove(n)
    if v is lo16.voices[-1]:
        for j, nm in enumerate(("A-3", "G3", "F3", "G3")):
            x = note.Note(nm, quarterLength=0.5); x.volume.velocity = 34; v.insert(2 + j * 0.5, x)
# 第5版（本人「声部を少しずつ増やす、少しずつ減らす」）：Bの1〜2小節目はソプラノとバスだけ → 3〜4小節目でテノールが入る → 5小節目から4声。
# 終わりは逆に、13〜14小節目でテノールが抜け、15〜16小節目はソプラノとバスだけ（16小節目後半はAのうねうね）。どの声部をいつ足し引きするかは Claude の案
from music21 import tie as _tie
def thin(mpair, keep):
    """keep＝残す声部の集合（"S","A","T","B"）。消す声部の音は休符（楽譜には出さない）にする"""
    up, lo = mpair[0], mpair[1]
    for part_m, names in ((up, ("S", "A")), (lo, ("T", "B"))):
        for v, name in zip(part_m.voices, names):
            if name in keep:
                continue
            for n in list(v.notesAndRests):
                if n.isRest: continue
                r = note.Rest(quarterLength=n.quarterLength); r.style.hideObjectOnPrint = True
                v.replace(n, r)
PLAN_V = {0: "SB", 1: "SB", 2: "STB", 3: "STB", 12: "SAB", 13: "SAB", 14: "SB", 15: "SB"}   # 始まりはテノールが先に入る（アルトはソプラノと同度で重なりやすい）。終わりはアルトを残す（14小節目の導音 E♮ をアルトが持っているため）
for idx, keep in PLAN_V.items():
    thin(bm[idx], set(keep))
# 消した声部と残した声部の境目で、片側だけ残ったタイを外す
for a, b, _ in bm:
    for part_m in (a, b):
        for v in part_m.voices:
            ns = list(v.notes)
            for n in ns:
                if n.tie is not None and n.tie.type in ("start", "continue"):
                    pass
for i in range(len(bm)):
    for pi in (0, 1):
        for vi in (0, 1):
            vs = bm[i][pi].voices
            if len(vs) <= vi: continue
            ns = list(vs[vi].notes)
            if not ns: continue
            first, last = ns[0], ns[-1]
            prev_ok = i > 0 and len(bm[i-1][pi].voices) > vi and list(bm[i-1][pi].voices[vi].notes)
            next_ok = i + 1 < len(bm) and len(bm[i+1][pi].voices) > vi and list(bm[i+1][pi].voices[vi].notes)
            if first.tie is not None and first.tie.type in ("stop", "continue") and not prev_ok:
                first.tie = None if first.tie.type == "stop" else _tie.Tie("start")
            if last.tie is not None and last.tie.type in ("start", "continue") and not next_ok:
                last.tie = None if last.tie.type == "start" else _tie.Tie("stop")
seq += bm
seq += [(copy.deepcopy(a), copy.deepcopy(b), "Afin") for a, b in measures(F)]

parts = [stream.Part(), stream.Part()]
for p in parts: p.insert(0, instrument.Piano())
prev = None
for num, (a, b, sec) in enumerate(seq, start=1):
    a.number = b.number = num
    if prev is not None and prev != sec and sec != "bridge":
        parts[0].getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("light-light")
        parts[1].getElementsByClass(stream.Measure)[-1].rightBarline = bar.Barline("light-light")
    parts[0].append(a); parts[1].append(b); prev = sec
# 第7版（本人 2026-12-13）
# (1) 声部が小節まるごと休むときは全休符を見せる（休符はタイでつなげないので、続く小節にもそれぞれ全休符）
for p in parts:
    for m in p.getElementsByClass(stream.Measure):
        for v in m.voices:
            if v.notesAndRests and not v.notes:
                for x in list(v.notesAndRests): v.remove(x)
                r = note.Rest(quarterLength=m.barDuration.quarterLength); r.fullMeasure = True
                v.insert(0, r)
# (2) 旋律とバスを強く、内声を弱く。分散和音では拍の頭（バスにあたる音）を強く
SEC = lambda n: "B" if 35 <= n <= 50 else "A"
def setv(n, f):
    n.volume.velocity = max(1, min(127, round((n.volume.velocity or 64) * f)))
for pi, p in enumerate(parts):
    for m in p.getElementsByClass(stream.Measure):
        num = m.number
        if SEC(num) == "B" and m.voices:            # コラール：上段1声目＝ソプラノ、下段2声目＝バス
            for vi, v in enumerate(m.voices):
                f = {(0, 0): 1.25, (0, 1): 0.8, (1, 0): 0.8, (1, 1): 1.15}[(pi, vi)]
                for n in v.notes: setv(n, f)
            continue
        for n in m.recurse().notes:
            if pi == 0:                               # 右手：いちばん上の音（旋律）を強く、重ねた音を弱く
                if n.isChord:
                    top = max(n.pitches, key=lambda q: q.midi)
                    base = n.volume.velocity or 64
                    for cn in n.notes:
                        cn.volume.velocity = max(1, min(127, round(base * (1.2 if cn.pitch is top or cn.pitch.midi == top.midi else 0.75))))
                    n.volume.velocity = round(base * 1.2)
                else:
                    setv(n, 1.2)
            else:                                     # 左手：拍の頭の音を強く、それ以外を弱く
                on_beat = abs(n.offset - round(n.offset)) < 1e-6
                if n.isChord: setv(n, 1.1)
                else: setv(n, 1.25 if on_beat else 0.85)
# 第8版：MuseScore では2段が別々の「Piano」として読み込まれ、強弱記号が上段（右手）にしか付いていないため、
# 下段（左手）は既定の mf で鳴り、p の旋律が埋もれていた。→ 下段にも同じ位置に強弱記号とヘアピンを付ける（右手より1段階弱く）
SOFTER = {"ff": "f", "f": "mf", "mf": "mp", "mp": "p", "p": "pp", "pp": "ppp"}
up_ms = list(parts[0].getElementsByClass(stream.Measure)); lo_ms = list(parts[1].getElementsByClass(stream.Measure))
for mu, ml in zip(up_ms, lo_ms):
    for d in mu.recurse().getElementsByClass(dynamics.Dynamic):
        nd = dynamics.Dynamic(SOFTER.get(d.value, d.value)); nd.placement = "below"
        ml.insert(d.getOffsetInHierarchy(mu), nd)
# ヘアピンは小節をつなぎ合わせるときに失われていたので、両手に付け直す（通しの小節番号）
HAIRPINS = [(9, 16, dynamics.Crescendo), (21, 24, dynamics.Crescendo),      # A後半、A′前半
            (41, 42, dynamics.Crescendo), (48, 49, dynamics.Diminuendo),    # B（コラール）
            (57, 59, dynamics.Diminuendo)]                                  # 最後のA
for a, b, cls in HAIRPINS:
    for ms in (up_ms, lo_ms):
        na = list(ms[a - 1].recurse().notes); nb = list(ms[b - 1].recurse().notes)
        if na and nb:
            ms[a - 1].getContextByClass(stream.Part).insert(0, cls(na[0], nb[-1]))
s = stream.Score(parts); s.insert(0, layout.StaffGroup(parts, symbol="brace"))
s.metadata = metadata.Metadata(title="Study No. 5", composer="")
s.metadata.movementName = "Piano in F minor, after Chopin's Nocturne No. 13"   # 本人「これも習作、3部形式でショパンのノクターン13を参考に。タイトルも楽譜に」
print(render(s, Path("out"), "sketch07_full8"))
print("小節数", len(seq))

# ヘアピン（< >）の開きは MuseScore の既定に任せる。music21 が書く spread="15" だと、
# 2小節にわたる記号がほぼ平らな線に見える（本人「42小節の横棒って何？」）
import re, subprocess, os
_xp = Path("out/sketch07_full8.musicxml")
_xp.write_text(re.sub(r' spread="\d+"', '', _xp.read_text()))
subprocess.run(["mscore3", "-o", "out/sketch07_full8.pdf", str(_xp)],
               env=dict(os.environ, QT_QPA_PLATFORM="offscreen"), capture_output=True)
