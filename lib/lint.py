"""骨格（4声の和音列）に対する声部書法チェック。

規則は「正しさ」ではなく「スタイルごとの制約」として扱う。
STYLES で規則ごとの重さ（error / warning / info / off）を切り替える。
"""
from dataclasses import dataclass
from music21 import key as m21key
from .model import ChordEvent, VOICES

# 規則ごとの重さ。新しいスタイルはここに足す。
# repeated_short（様式の規則、和声の禁則ではない）：16分音符以下の短い音で、同じ高さを続けて打つ「足踏み」。
#   バッハの流れる16分音符（BWV 870 の1〜2小節）にはない。タイでのばした音を打ち直すのは許す（3小節目以降に多い）
# rhythm_gap（様式の規則）：全声部を重ねて、16分音符の位置で誰も新しく音を打たない瞬間。
#   BWV 870 は少なくとも冒頭6小節、16分の刻みが一度も途切れない。コラール（bach）では見ない
STYLES = {
    # 芸大和声・バッハのコラール相当
    "bach": {
        "parallel_8ve": "error", "parallel_5th": "error",
        "contrary_perfect": "info", "hidden_outer": "warning", "crossing": "error",
        "spacing": "warning", "range": "warning",
        "leading_tone": "warning", "seventh": "warning", "suspension": "warning",
        "repeated_short": "warning", "rhythm_gap": "off",
    },
    # バッハの鍵盤曲：規則は bach と同じ。合唱の声域はピアノには当てはまらないので見ない
    "bach_keyboard": {
        "parallel_8ve": "error", "parallel_5th": "error",
        "contrary_perfect": "info", "hidden_outer": "warning", "crossing": "error",
        "spacing": "warning", "range": "off",
        "leading_tone": "warning", "seventh": "warning", "suspension": "warning",
        "repeated_short": "warning", "rhythm_gap": "warning",
    },
    # ミニマル／ポップス系のパッド：平行は様式として許容し、記録だけ残す
    "minimal": {
        "parallel_8ve": "info", "parallel_5th": "info",
        "contrary_perfect": "off", "hidden_outer": "off", "crossing": "warning",
        "spacing": "info", "range": "warning",
        "leading_tone": "off", "seventh": "info", "suspension": "info",
        "repeated_short": "off", "rhythm_gap": "off",
    },
}

# 声域（MIDI番号）。合唱の一般的な範囲。
RANGES = {"S": (60, 79), "A": (55, 74), "T": (48, 67), "B": (40, 62)}


@dataclass
class Problem:
    severity: str
    rule: str
    where: str
    message: str

    def __str__(self):
        icon = {"error": "✖", "warning": "▲", "info": "·"}[self.severity]
        return f"{icon} {self.severity:<7} [{self.rule}] {self.where}: {self.message}"


def _label(i, ev):
    return f"#{i + 1} {ev.figure}"


def check(events: list[ChordEvent], k: m21key.Key, style="bach", loop=False) -> list[Problem]:
    sev = STYLES[style]
    out: list[Problem] = []

    def add(rule, where, msg):
        if sev[rule] != "off":
            out.append(Problem(sev[rule], rule, where, msg))

    # 単一の和音に対するチェック
    for i, ev in enumerate(events):
        ps = [p.midi for p in ev.pitches()]
        where = _label(i, ev)
        for lo in range(3):
            if ps[lo] > ps[lo + 1]:
                add("crossing", where, f"{VOICES[lo]} が {VOICES[lo + 1]} より上にある")
        if ps[3] - ps[2] > 12:
            add("spacing", where, "S–A が1オクターブを超える")
        if ps[2] - ps[1] > 12:
            add("spacing", where, "A–T が1オクターブを超える")
        for v, m in zip(VOICES, ps):
            lo, hi = RANGES[v]
            if not lo <= m <= hi:
                add("range", where, f"{v} が声域外")

    # 掛留：前の拍と同じ音で準備され、次の拍で2度下がって解決するか
    for i, ev in enumerate(events):
        s_ = ev.pitches()[3]
        if not getattr(ev, "s_held", False):
            continue
        if s_.pitchClass in {p.pitchClass for p in ev.roman(k).pitches}:
            continue   # 構成音をのばしているだけ
        where = _label(i, ev)
        if i == 0 or events[i - 1].pitches()[3].midi != s_.midi:
            add("suspension", where, "掛留音が前の拍で準備されていない")
        if i + 1 >= len(events) or not (-2 <= events[i + 1].pitches()[3].midi - s_.midi <= -1):
            add("suspension", where, "掛留音が次の拍で2度下がって解決しない")

    # 連結に対するチェック
    pairs = list(zip(events, events[1:]))
    if loop and len(events) > 1:
        pairs.append((events[-1], events[0]))
    leading_pc = k.getLeadingTone().pitchClass
    tonic_pc = k.tonic.pitchClass

    for j, (a, b) in enumerate(pairs):
        pa = [p.midi for p in a.pitches()]
        pb = [p.midi for p in b.pitches()]
        where = f"{_label(j, a)} → {b.figure}" + ("（ループの継ぎ目）" if j == len(events) - 1 else "")

        for lo in range(4):
            for hi in range(lo + 1, 4):
                ia, ib = (pa[hi] - pa[lo]) % 12, (pb[hi] - pb[lo]) % 12
                dlo, dhi = pb[lo] - pa[lo], pb[hi] - pa[hi]
                if dlo == 0 or dhi == 0 or ia != ib or ia not in (0, 7):
                    continue
                pair = f"{VOICES[lo]}–{VOICES[hi]}"
                name = "8度（1度）" if ia == 0 else "5度"
                if dlo * dhi > 0:   # 同方向 = 連続
                    add("parallel_8ve" if ia == 0 else "parallel_5th", where, f"{pair} 連続{name}")
                else:               # 反行 = 反行による連続
                    add("contrary_perfect", where, f"{pair} 反行による連続{name}")

        # 外声の並達：同方向に完全協和音程へ入り、ソプラノが跳躍
        db, ds = pb[0] - pa[0], pb[3] - pa[3]
        ib = (pb[3] - pb[0]) % 12
        ia = (pa[3] - pa[0]) % 12
        if db * ds > 0 and ib in (0, 7) and ia != ib and abs(ds) > 2:
            add("hidden_outer", where, "外声の並達（ソプラノが跳躍して完全協和音程へ）")

        # 導音・第7音の解決（属和音 → 主和音系）
        ra, rb = a.roman(k), b.roman(k)
        if ra.scaleDegree == 5 and rb.scaleDegree in (1, 6):
            for v in range(4):
                if pa[v] % 12 == leading_pc and pb[v] % 12 != tonic_pc:
                    if v == 3:
                        add("leading_tone", where, "ソプラノの導音が主音に解決しない")
            if ra.seventh is not None:
                sev_pc = ra.seventh.pitchClass
                for v in range(4):
                    if pa[v] % 12 == sev_pc and not (-2 <= pb[v] - pa[v] <= -1):
                        add("seventh", where, f"{VOICES[v]} の第7音が2度下行で解決しない")
    return out


def report(problems: list[Problem]) -> str:
    if not problems:
        return "✓ 問題なし"
    order = {"error": 0, "warning": 1, "info": 2}
    return "\n".join(str(p) for p in sorted(problems, key=lambda p: order[p.severity]))


def check_realized(score, style="bach") -> list[Problem]:
    """装飾を付けたあとの実際の音で、声部間の連続5度・8度を16分音符の格子で調べる。

    score は satb_grand の出力（上段：S・A の2声部、下段：T・B の2声部）。
    """
    from music21 import stream as m21stream
    sev = STYLES[style]
    names = {(0, 0): "S", (0, 1): "A", (1, 0): "T", (1, 1): "B"}
    lines = {}
    for pi, part in enumerate(score.parts[:2]):
        for m in part.getElementsByClass(m21stream.Measure):
            for vi, v in enumerate(m.voices):
                for n in v.notes:
                    off = float(m.offset + n.offset)
                    lines.setdefault(names[(pi, vi)], []).append((off, off + float(n.quarterLength), n.pitch.midi))
    end = max(e for ln in lines.values() for _, e, _ in ln)
    grid = [i * 0.25 for i in range(int(end / 0.25))]

    def at(v, t):
        for st, en, m in lines.get(v, []):
            if st <= t < en:
                return m, st == t
        return None, False

    out = []
    # 様式：短い音どうしの同音連打（タイのあとの打ち直しは除く）
    if sev.get("repeated_short", "off") != "off":
        for pi, part in enumerate(score.parts[:2]):
            for vi in (0, 1):
                seq = []
                for m in part.getElementsByClass(m21stream.Measure):
                    if len(m.voices) > vi:
                        seq += [(float(m.offset + n.offset), n) for n in m.voices[vi].notesAndRests]
                for (t0, a), (t1, b) in zip(seq, seq[1:]):
                    if not (a.isNote and b.isNote) or a.pitch.midi != b.pitch.midi:
                        continue
                    if a.tie is not None and a.tie.type in ("start", "continue"):
                        continue          # タイでつながっている（のばしている）
                    if b.tie is not None and b.tie.type == "stop":
                        continue
                    if float(a.quarterLength) <= 0.25 and float(b.quarterLength) <= 0.25:
                        bar, beat = int(t1 // 4) + 1, t1 % 4 + 1
                        out.append(Problem(sev["repeated_short"], "repeated_short", f"{bar}小節 {beat:g}拍目（装飾）",
                                           f"{names[(pi, vi)]} が {b.pitch.nameWithOctave} を短い音で続けて打っている（足踏み）"))
    # 様式：16分音符の刻みの途切れ（全声部を重ねて、誰も新しく打たない16分の位置）
    if sev.get("rhythm_gap", "off") != "off":
        onsets = set()
        for part in score.parts[:2]:
            for m in part.getElementsByClass(m21stream.Measure):
                for v in m.voices:
                    for n in v.notes:
                        if n.tie is not None and n.tie.type in ("stop", "continue"):
                            continue
                        onsets.add(round(float(m.offset + n.offset) * 4) / 4)
        for g in grid:
            if g not in onsets:
                bar, beat = int(g // 4) + 1, g % 4 + 1
                out.append(Problem(sev["rhythm_gap"], "rhythm_gap", f"{bar}小節 {beat:g}拍目（装飾）",
                                   "16分音符の刻みが途切れる（どの声部も新しく音を打たない）"))
    order = ["B", "T", "A", "S"]
    for g0, g1 in zip(grid, grid[1:]):
        for i in range(4):
            for j in range(i + 1, 4):
                lo, hi = order[i], order[j]
                (a0, _), (b0, _) = at(lo, g0), at(hi, g0)
                (a1, na), (b1, nb) = at(lo, g1), at(hi, g1)
                if None in (a0, b0, a1, b1) or not (na or nb):
                    continue
                if a0 == a1 or b0 == b1 or (a1 - a0) * (b1 - b0) <= 0:
                    continue
                ia, ib = (b0 - a0) % 12, (b1 - a1) % 12
                if ia == ib and ia in (0, 7):
                    rule = "parallel_8ve" if ia == 0 else "parallel_5th"
                    if sev[rule] != "off":
                        bar, beat = int(g1 // 4) + 1, g1 % 4 + 1
                        out.append(Problem(sev[rule], rule, f"{bar}小節 {beat:g}拍目（装飾）",
                                           f"{lo}–{hi} 連続{'8度' if ia == 0 else '5度'}"))
    return out
