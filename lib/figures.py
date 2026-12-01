"""装飾（第3層）の部品：骨格のある拍の音から、次の拍の音までを16分音符でつなぐ。

どの部品も、拍の頭の音（骨格の音）は変えない。変わるのは拍の中の残りの音だけ。
したがって第2層で確かめた声部の正しさは保たれる（拍の間に生まれる連続は lint.check_realized で確かめる）。

部品
- hold  : のばす（次の拍と同じ音ならタイでつなぐ）
- pass  : 音階でつなぐ（経過音）。距離が短ければ刺繍音で埋める
- arp   : 和音の構成音を上下する（分散和音）
- neigh : 隣の音へ行って戻る（刺繍音）
- run   : 走句（ソプラノに書く）。前半は32分音符4つで音階を駆け抜け、後半は16分音符2つ（和音の音）で
          次の拍の音へ向かう（BWV 870 2小節目 ラソファミ ファ ラ の型）。その拍のアルトは吸収される
- rest  : その拍はその声部を鳴らさない（骨格には残る）
- comp  : 複旋律（ソプラノに書く）。アルトとソプラノを「低・高・低・高」と交互に弾く。
          後半の2音は、それぞれの線が次の拍へ向かう経過音（BWV 870 冒頭の ソ ミ ファ レ の型）。
          その拍のアルトは独立して鳴らさない（ソプラノの線に吸収される）
"""
from music21 import key as m21key, pitch, roman

SUB = 0.25  # 16分音符


def _scale_midis(rn: roman.RomanNumeral, k: m21key.Key) -> list[int]:
    """その拍で使う音階（調の音階を、和音の臨時記号で上書きしたもの）の全音域の midi 番号。"""
    deg = {}  # 音名の文字（C D E …）→ ピッチクラス
    for p in k.getPitches()[:7]:
        deg[p.step] = p.pitchClass
    for p in rn.pitches:  # V7/IV のシ♭ など、和音の音を優先
        deg[p.step] = p.pitchClass
    pcs = set(deg.values())
    return [m for m in range(24, 108) if m % 12 in pcs]


def _chord_midis(rn: roman.RomanNumeral) -> list[int]:
    pcs = {p.pitchClass for p in rn.pitches}
    return [m for m in range(24, 108) if m % 12 in pcs]


def _step_path(x: int, y: int, scale: list[int]) -> list[int]:
    """x から y へ音階で進む途中の音（x を含み、y を含まない）。"""
    if x == y:
        return [x]
    up = y > x
    seq = [m for m in scale if (x <= m < y if up else y < m <= x)]
    return seq if up else list(reversed(seq))


def realize_beat(fig: str, x: pitch.Pitch, y: pitch.Pitch | None, rn: roman.RomanNumeral,
                 k: m21key.Key, beats: float = 1.0) -> list[tuple[int, float]]:
    """1拍分の音（midi, 長さ）の列を返す。y は次の拍の同じ声部の音（なければ None）。"""
    n = int(round(beats / SUB))
    xm = x.midi
    if fig == "hold" or y is None or n < 2:
        return [(xm, beats)]
    ym = y.midi
    scale = _scale_midis(rn, k)
    chord = _chord_midis(rn)

    if fig == "pass":
        path = _step_path(xm, ym, scale)
        upper = min(m for m in scale if m > xm)
        lower = max(m for m in scale if m < xm)
        away = lower if ym > xm else upper
        if n != 4:
            notes = (path + [path[-1]] * n)[:n]
            return [(m, SUB) for m in notes]
        if xm == ym:                # 同じ音：上の刺繍音で揺らしてから戻る
            return [(xm, 0.5), (upper, SUB), (xm, SUB)]
        if len(path) == 1:          # 隣の音へ：反対側の隣へ寄ってから向かう
            return [(xm, 0.5), (away, SUB), (xm, SUB)]
        if len(path) == 2:          # 3度：反対側の隣へ寄ってから、間の音を通る（ド シ ド レ → ミ）
            return [(xm, SUB), (away, SUB), (xm, SUB), (path[1], SUB)]
        if len(path) == 3:          # 4度：8分＋16分2つで音階を下りる／上る
            return [(xm, 0.5), (path[1], SUB), (path[2], SUB)]
        idx = [round(i * (len(path) - 1) / (n - 1)) for i in range(n)]   # 遠い：間引いて4音
        return [(path[i], SUB) for i in idx]

    if fig == "neigh":
        upper = min(m for m in scale if m > xm)
        lower = max(m for m in scale if m < xm)
        pat = [xm, upper, xm, lower] if ym <= xm else [xm, lower, xm, upper]
        return [(m, SUB) for m in (pat * n)[:n]]

    if fig == "arp":
        up = ym >= xm
        cs = [m for m in chord if (m > xm if up else m < xm)]
        cs = cs if up else list(reversed(cs))
        notes = [xm] + cs[: n - 1]
        while len(notes) < n:
            notes.append(notes[-1])
        return [(m, SUB) for m in notes]

    raise ValueError(f"知らない部品: {fig}（hold / pass / arp / neigh / comp）")


def realize_comp(a: pitch.Pitch, s: pitch.Pitch, a_next: pitch.Pitch | None, s_next: pitch.Pitch | None,
                 rn: roman.RomanNumeral, k: m21key.Key, beats: float = 1.0) -> list[tuple[int, float]]:
    """複旋律の1拍：低（アルト）・高（ソプラノ）・低'・高'。

    低' と 高' は、それぞれの線が次の拍の音へ音階で向かう途中の音。
    次の音が隣（2度）か同じ音なら、その線は動かさない。
    """
    if int(round(beats / SUB)) != 4:
        raise ValueError("comp は1拍（16分音符4つ）の和音にだけ使える")
    scale = _scale_midis(rn, k)

    def mid(x, y):
        if y is None:
            return x
        path = _step_path(x, y.midi, scale)
        return path[len(path) // 2] if len(path) >= 2 else x

    am, sm = a.midi, s.midi
    return [(am, SUB), (sm, SUB), (mid(am, a_next), SUB), (mid(sm, s_next), SUB)]


def realize_run(x: pitch.Pitch, y: pitch.Pitch | None, rn: roman.RomanNumeral,
                k: m21key.Key, beats: float = 1.0) -> list[tuple[int, float]]:
    """走句の1拍：32分音符4つで y の方向へ音階を進み、16分音符2つで折り返して y に近づく。

    - 前半：x から y の向き（同じ音なら下）へ音階で4音（y を通り越してもよい）
    - 後半1音目：前半の最後から、反対向きに1歩戻った音
    - 後半2音目：和音の音のうち y に一番近い音（y そのものは避け、次の拍で新しく鳴らす）
    """
    if int(round(beats / SUB)) != 4:
        raise ValueError("run は1拍（16分音符4つ）の和音にだけ使える")
    scale = _scale_midis(rn, k)
    chord = _chord_midis(rn)
    xm = x.midi
    ym = y.midi if y is not None else xm
    down = ym <= xm
    i = scale.index(xm) if xm in scale else min(range(len(scale)), key=lambda j: abs(scale[j] - xm))
    step = -1 if down else 1
    fast = [scale[i + step * t] for t in range(4)]
    back = scale[scale.index(fast[-1]) - step]
    near = min((m for m in chord if m != ym), key=lambda m: (abs(m - ym), m))
    return [(m, SUB / 2) for m in fast] + [(back, SUB), (near, SUB)]


def parse_figures(text: str | None, n: int) -> list[str] | None:
    if not text:
        return None
    toks = text.replace("|", " ").split()
    if len(toks) != n:
        raise ValueError(f"FIGURES の数（{len(toks)}）が和音の数（{n}）と合わない")
    return toks
