"""分岐の例：ミニマル系。同じ骨格を反復し、層の出入りで形式を作る。

骨格（4小節）を8回繰り返す。曲の中身は FORM（どの層が何周目に鳴るか）にある。
"""
from music21 import chord, note, stream, tempo, tinyNotation

from lib.realize import new_part

KEY = "d"            # ニ短調
STYLE = "minimal"    # 平行5度・8度は info 扱い（--style bach で比べられる）
LOOP = True          # 最後 → 最初 の継ぎ目も lint する
BPM = 66
REPS = 8

# 骨格：1和音 = 1小節。(度数, 拍, "B T A S")
SKELETON = [
    ("i",   4, "D3 A3 D4 F4"),
    ("VI",  4, "B-2 B-3 D4 F4"),
    ("III", 4, "F2 A3 C4 F4"),
    ("VII", 4, "C3 G3 C4 E4"),
]

# 形式：層ごとに、鳴らす周回（0始まり）
FORM = {
    "pad":    range(0, 8),
    "bass":   range(1, 8),
    "pulse":  range(2, 7),
    "melody": range(4, 8),
}

# 旋律は骨格1周分（4小節）を短い記法で書く。c = 中央のド、c' = 1オクターブ上
MELODY = {
    4: "a1 b-2 d'2 c'2 a2 g1",
    5: "a1 b-2 d'2 c'2 a2 g1",
    6: "d'1 f'2 d'2 c'2 f'2 e'1",
    7: "d'1 f'2 d'2 c'2 a2 e'1",
}


# ---- 層ごとの「1小節の鳴らし方」 ----------------------------------------
def pad(ev):        # T A S を全音符の和音で
    return [chord.Chord(ev.pitches()[1:], quarterLength=4)]


def bass(ev):       # B を全音符で
    return [note.Note(ev.pitches()[0], quarterLength=4)]


def pulse(ev):      # T A S A の8分音符を繰り返す
    t, a, s = ev.pitches()[1:]
    return [note.Note(p, quarterLength=0.5) for p in (t, a, s, a) * 2]


LAYERS = {
    "pad":   ("Strings", 48, pad),
    "bass":  ("Cello",   42, bass),
    "pulse": ("Viola",   41, pulse),
}


def realize(events, k):
    parts = {name: new_part(label, prog) for name, (label, prog, _) in LAYERS.items()}
    melody = new_part("Violin", 40)
    parts["pad"].insert(0, tempo.MetronomeMark(number=BPM))

    for rep in range(REPS):
        for name, (_, _, fn) in LAYERS.items():
            for ev in events:
                if rep in FORM[name]:
                    for n in fn(ev):
                        parts[name].append(n)
                else:
                    parts[name].append(note.Rest(quarterLength=ev.beats))
        if rep in FORM["melody"]:
            line = tinyNotation.Converter("4/4 " + MELODY[rep]).parse().stream
            for n in line.flatten().notesAndRests:
                melody.append(n)
        else:
            melody.append(note.Rest(quarterLength=sum(ev.beats for ev in events)))

    # 終止：主和音を1小節のばす
    parts["pad"].append(pad(events[0])[0])
    parts["bass"].append(bass(events[0])[0])
    parts["pulse"].append(note.Rest(quarterLength=4))
    melody.append(note.Note("D5", quarterLength=4))

    order = [melody, parts["pulse"], parts["pad"], parts["bass"]]
    for p in order:
        p.insert(0, k)
    return stream.Score(order)
