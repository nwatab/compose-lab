"""度数の列から4声のボイシングを自動で決める（道具。作曲の判断はしない）。

方法：各和音について、声域・配置の制約を満たす4声の候補を全列挙し、
隣り合う和音の連結コストの合計が最小になる経路を動的計画法（Viterbi）で選ぶ。

コストの考え方（小さいほど良い）
- 上3声の移動量の合計（＝共通音保持・最短距離の原則）
- 連続5度・8度、導音や第7音の未解決などは大きな罰則
- 重複（根音重複が基本、導音・第7音の重複は禁止）

ユーザーが書いたボイシング（ピン留め）はそのまま使い、残りだけを埋める。
"""
from itertools import product
from music21 import pitch, roman

RANGES = {"B": (40, 62), "T": (48, 67), "A": (55, 76), "S": (55, 84)}   # S の範囲は鍵盤曲向けに広げてある（低く歌う場所に対応）
BIG = 1000


def _spell(midi: int, name: str) -> str:
    p = pitch.Pitch(name)
    p.octave = 4
    p.octave += (midi - p.midi) // 12
    return p.nameWithOctave


def _candidates(rn: roman.RomanNumeral, bass: pitch.Pitch | None = None,
                soprano: pitch.Pitch | None = None):
    """bass を渡すと、バスをその音に固定する（保続低音など、和音の構成音でなくてもよい）。
    soprano を渡すと、ソプラノをその高さに固定する（掛留音など、構成音でなくてもよい）。"""
    names = {p.pitchClass: p.name for p in rn.pitches}
    pcs = set(names)
    root = rn.root().pitchClass
    # sus4 などの第3音がない和音は、根音以外の音（4度）を第3音の代わりに必ず含める
    third = rn.third.pitchClass if rn.third is not None else next((pc for pc in pcs if pc != root), root)
    fifth = rn.fifth.pitchClass if rn.fifth is not None else None
    seventh = rn.seventh.pitchClass if rn.seventh is not None else None
    bass_pc = rn.bass().pitchClass
    leading = rn.key.getLeadingTone().pitchClass if rn.key else None

    def notes(rng, pcset):
        lo, hi = rng
        return [m for m in range(lo, hi + 1) if m % 12 in pcset]

    out = []
    basses = [bass.midi] if bass is not None else notes(RANGES["B"], {bass_pc})
    if bass is not None:
        names.setdefault(bass.pitchClass, bass.name)
    sops = [soprano.midi] if soprano is not None else notes(RANGES["S"], pcs)
    if soprano is not None:
        names.setdefault(soprano.pitchClass, soprano.name)
    for b in basses:
        for t, a, s in product(notes(RANGES["T"], pcs), notes(RANGES["A"], pcs), sops):
            if not (b <= t <= a <= s) or s - a > 12 or a - t > 12:
                continue
            v = (b, t, a, s)
            have = [m % 12 for m in v if m % 12 in pcs]   # 保続低音・掛留音（構成音でない音）は数えない
            if root not in have or third not in have:
                continue
            if seventh is not None and seventh not in have:
                continue
            cost = 0.0
            if fifth is not None and fifth not in have:
                cost += 3
            for pc in set(have):
                n = have.count(pc)
                if n > 1:
                    if pc in (leading, seventh):
                        cost += BIG
                    elif pc == third:
                        cost += 4
                    elif pc != root:
                        cost += 1.5
            if max(have.count(pc) for pc in set(have)) >= 3:
                cost += 3   # 同じ音の3重複
            if len(set(v)) < 4:
                cost += 3   # 2声部が同じ高さ（同度）
            cost += abs(s - 72) * 0.05  # ソプラノは中音域を少し好む
            cost += abs(b - 50) * 0.1   # バスは低めを少し好む
            if t - b > 19:
                cost += (t - b - 19) * 0.5  # バスとテノールが離れすぎ
            out.append((v, cost, [names[m % 12] for m in v]))
    return out


def _transition(a, b, ra, rb):
    cost = abs(a[0] - b[0]) * 0.3 + sum(abs(x - y) for x, y in zip(a[1:], b[1:]))
    for i in range(1, 4):  # 上3声の跳躍
        leap = abs(a[i] - b[i])
        if leap > 7:
            cost += (leap - 7) * 3
        if leap > 12:
            cost += 50
    for lo in range(4):
        for hi in range(lo + 1, 4):
            ia, ib = (a[hi] - a[lo]) % 12, (b[hi] - b[lo]) % 12
            dl, dh = b[lo] - a[lo], b[hi] - a[hi]
            if dl and dh and ia == ib and ia in (0, 7):
                cost += BIG if dl * dh > 0 else 5
    ib = (b[3] - b[0]) % 12
    db, ds = b[0] - a[0], b[3] - a[3]
    if db * ds > 0 and ib in (0, 7) and abs(ds) > 2:
        cost += 20  # 外声の並達
    for i in range(1, 3):  # 声部の超越（前の和音の隣の声部を越える）
        if b[i] > a[i + 1] or b[i] < a[i - 1]:
            cost += 5
    if ra.scaleDegree == 5 and rb.scaleDegree in (1, 6) and ra.key:
        lt = ra.key.getLeadingTone().pitchClass
        tonic = ra.key.tonic.pitchClass
        for i in range(1, 4):
            if a[i] % 12 == lt and not (b[i] - a[i] == 1 and b[i] % 12 == tonic):
                cost += 50 if i == 3 else 5
        if ra.seventh is not None:
            sp = ra.seventh.pitchClass
            for i in range(4):
                if a[i] % 12 == sp and not (-2 <= b[i] - a[i] <= -1):
                    cost += 50
    return cost


def auto_voice(figures, k, pinned=None, soprano=None, bass=None, tenor=None, lh_span=None) -> list[str]:
    """figures: 度数の列。pinned: {index: "B T A S"} 固定するボイシング。
    soprano: 和音ごとのソプラノの音名（"E"、"F#" など。None は自由）。オクターブは自動で決める。
    lh_span: 左手（バスとテノール）の最大の幅（半音数）。鍵盤で片手が届く配置だけを選ぶ。
    """
    pinned = pinned or {}
    soprano = soprano or [None] * len(figures)
    bass = bass or [None] * len(figures)
    tenor = tenor or [None] * len(figures)
    rns = [roman.RomanNumeral(f, k) for f in figures]
    held = [bool(sp) and sp.endswith("~") for sp in soprano]
    soprano = [sp.rstrip("~") if sp else sp for sp in soprano]
    for i, (rn, sp) in enumerate(zip(rns, soprano)):
        if sp and not held[i] and pitch.Pitch(sp).pitchClass not in {p.pitchClass for p in rn.pitches}:
            names = " ".join(p.name for p in rn.pitches)
            raise ValueError(f"#{i + 1} {figures[i]}: ソプラノの {sp} は構成音ではない（{figures[i]} = {names}）"
                             "。掛留にするなら前の拍と同じ高さで「~」を付ける")
    layers = []
    for i, rn in enumerate(rns):
        if i in pinned:
            ps = [pitch.Pitch(n) for n in pinned[i].split()]
            layers.append([(tuple(p.midi for p in ps), 0.0, [p.name for p in ps])])
        else:
            fixed = pitch.Pitch(soprano[i]) if soprano[i] and held[i] else None
            cands = _candidates(rn, pitch.Pitch(bass[i]) if bass[i] else None, fixed)
            if lh_span is not None:   # 左手で届く配置だけ
                cands = [c for c in cands if c[0][1] - c[0][0] <= lh_span]
            if tenor[i]:   # テノールを指定の高さに固定（模倣など）
                tp = pitch.Pitch(tenor[i])
                cands = [c for c in cands if c[0][1] == tp.midi]
            if soprano[i] and not fixed:
                sp = pitch.Pitch(soprano[i])
                if any(ch.isdigit() for ch in soprano[i]):   # "B4" のようにオクターブ指定あり
                    cands = [c for c in cands if c[0][3] == sp.midi]
                else:
                    cands = [c for c in cands if c[0][3] % 12 == sp.pitchClass]
            layers.append(cands)
        if not layers[-1]:
            raise ValueError(f"{figures[i]}: 声域内で配置できない")

    best = [c[1] for c in layers[0]]
    back = []
    for i in range(1, len(layers)):
        prev, cur = layers[i - 1], layers[i]
        nb, bp = [], []
        for v, sc, _ in cur:
            j, val = min(((j, best[j] + _transition(pv, v, rns[i - 1], rns[i]))
                          for j, (pv, _, _) in enumerate(prev)), key=lambda x: x[1])
            nb.append(val + sc)
            bp.append(j)
        best, back = nb, back + [bp]

    idx = min(range(len(best)), key=best.__getitem__)
    path = [idx]
    for bp in reversed(back):
        idx = bp[idx]
        path.append(idx)
    path.reverse()
    return [" ".join(_spell(m, n) for m, n in zip(layers[i][p][0], layers[i][p][2]))
            for i, p in enumerate(path)]
