"""バッハ 平均律第2巻 第1番 前奏曲（BWV 870）の1〜4小節の和声を借りた習作。

和声とバスは、手で分析したバッハの骨格（2026-11-29〜30）。
ソプラノ（MELODY）は自分で書く。内声は自動配置。
"""
from lib.realize import satb_grand

KEY = "C"
STYLE = "bach_keyboard"

#           1小節目                 2小節目            3小節目              4小節目
PROGRESSION = "I I V7/IV V7/IV | IV ii7 viio V7 | I I I V7/IV | IV ii65 V42 I6"

# バス：1〜3小節頭はドの保続低音（和音の構成音でなくてもよい）
BASS = "C2 C2 C2 C2 | C2 C2 C2 C2 | C2 C3 C3 G2 | F2 F2 F2 E2"

# ソプラノ：自分で書く（"?" は自動）。1拍1音、オクターブは省略可
# 本線（2026-11-30）：前半は高いシ♭から半音でラへ（案C）、後半は低いミをのばして掛留（低く歌う）
MELODY = "C5 E5 G5 Bb5 | A5 ? ? ? | E4 E4~ E4~ E4~ | E4~ D4 B3 C4"
# 本線：後半でテノールが前半のソプラノを反行で模倣
TENOR = "? ? ? ? | ? ? ? ? | C4 G3 E3 C3 | F3 ? ? ?"

# 2小節目に向けた山の作り方の聴き比べ（python build.py pieces/04_bach_870_study --variant B）
MELODY_VARIANTS = {
    "B": "C5 E5 G5 G5 | A5 ? ? ? | C ? ? ? | ? ? ? C",    # 分散和音で登って、ラ（高）を山に
    "C": "C5 E5 G5 Bb5 | A5 ? ? ? | C ? ? ? | ? ? ? C",   # 高いシ♭からラへ半音で下りる（半音の嘆息）
    # 後半を低く静かに歌う：ミ4 を5拍のばし、4小節1拍目（IV）で掛留 → レに解決（バッハの3〜4小節の右手と同じ発想）
    "low": "C5 E5 G5 Bb5 | A5 ? ? ? | E4 E4~ E4~ E4~ | E4~ D4 B3 C4",
    "imitation": "C5 E5 G5 Bb5 | A5 ? ? ? | E4 E4~ E4~ E4~ | E4~ D4 B3 C4",
    "inversion": "C5 E5 G5 Bb5 | A5 ? ? ? | E4 E4~ E4~ E4~ | E4~ D4 B3 C4",
}

# 模倣：2回目（3小節目〜）で、テノールが1回目のソプラノ（ド ミ ソ シ♭｜ラ）を低い音域で繰り返す
TENOR_VARIANTS = {
    "imitation": "? ? ? ? | ? ? ? ? | C3 E3 G3 Bb3 | A3 ? ? ?",
    # 反行：向きを逆にする（上↑上↑上↑下↓ → 下↓下↓下↓上↑）。音程は和音に合わせて調整（4度・3度・3度・4度）
    "inversion": "? ? ? ? | ? ? ? ? | C4 G3 E3 C3 | F3 ? ? ?",
}
VARIANT = None

# 第3層：装飾。動く声部は1つだけ（1〜2小節はソプラノ、3〜4小節はテノール）、ほかはのばす
# 部品：hold（のばす） pass（音階でつなぐ） arp（分散和音） neigh（刺繍音）
FIGURE_VARIANTS = {
    "figured": {
        # 2小節4拍目は hold：pass だとソプラノが最後の16分でアルトのファと重なり、ミへ同時に進む（連続1度）ため
        "S": "pass pass pass pass | pass pass pass hold | hold hold hold hold | hold hold hold hold",
        "T": "hold hold hold hold | hold hold hold hold | pass pass pass pass | pass pass pass hold",
    },
}


def realize(events, k):
    if VARIANT in FIGURE_VARIANTS:
        return satb_grand(events, k, bpm=60, vel={"S": 92, "T": 92, "A": 52, "B": 60},
                          figures=FIGURE_VARIANTS[VARIANT])
    if VARIANT in (None, "imitation", "inversion"):   # 旋律を持つソプラノとテノールを強く、アルトとバスを弱く
        return satb_grand(events, k, bpm=60, vel={"S": 92, "T": 92, "A": 52, "B": 60})
    return satb_grand(events, k, bpm=60)
