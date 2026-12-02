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
BASS = "C3 C3 C3 C3 | C3 C3 C3 C3 | C3 C3 C3 G2 | F2 F2 F2 E2"  # ド3を1小節目から3小節3拍目まで1回打ってのばす（保続低音、打ち直さない）。3小節目でド2に下りると、16分で動くテノールと左手が届かないため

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
        # 1小節4拍目（V7/IV）はA案：870 の1-4拍目（ミ ソ ド シ♭）の形。ド5→シ♭5 の短7度でシ♭を目立たせる
        # （C案 ミ5 ド5 ソ4 シ♭5 の10度跳躍と聴き比べて、Aを採用）
        # 1小節1拍目は休符から レ ミ ファ と上がる。拍の頭は左手のドだけにして、右手のドと溶けてこもるのを避ける。
        # （休）ド レ ミ は 870 と同じ4音で、2拍目の頭とミ ミが続く（足踏み）のでやめた
        # 2小節1拍目も走句（870 の2小節1拍目 ラソファミ ファ ラ と同じ位置）
        # 1小節2拍目は分散和音で下りる（ミ ド ソ ド）：交互のカタカタをやめ、いったん低く下りて次の走句の上昇を大きく見せる
        # （4分でのばす→止まりすぎ、8分 ミ ファ→16分に戻したい、を経て）
        # 2小節2拍目は音階で下りる（レ ド シ ラ）。分散和音（レ ラ ファ ラ）と聴き比べて採用
        # 2小節4拍目は和音を上がって第7音ファへ（ソ シ レ ファ → ミ）。足踏み（ファ ファ）をなくす。下りて上がる案（ソ ファ レ ファ）と聴き比べて採用
        # 1小節3拍目は走句（run）：32分音符で駆け上がる（2拍目版は stages/04_run。急に感じたので3拍目へ）
        # 1〜2小節は複旋律（comp）：アルトとソプラノを「低・高・低・高」と交互に弾く（BWV 870 冒頭の型）
        # 前の版（pass、ハノン的に聞こえた）は stages/02_figured_draft に保存
        "S": "r.D5.E5.F5 E5.C5.G4.C5 run E5.G5.C5.Bb5 | run D5.C5.B4.A4 comp G4.B3.D4.F4 | hold hold hold hold | hold hold hold hold",
        # 1〜2小節はテノールを鳴らさない：バスとテノール（ミ4など）が10度以上離れ、左手で届かないため。
        # 870 と同じく、左手は保続低音だけ、和音は右手が暗示する（第3音のミは右手が鳴らす）
        # 3小節目テノールの1拍目・4拍目は8分でのばさず16分4つ（ドー シ ラ／ドー レ ミ の間延びをやめる）。
        # 4拍目を ド レ ミ ソ にするとバスのソ2と連続8度（→ファ）になるので、ド レ ミ レ
        # 4小節目も8分でのばさず16分4つ：1拍目 刺繍音（ファ ソ ファ ミ）、2拍目 下りて戻る（ド シ ラ シ）、3拍目 分散和音で下りてレからドへ（レ シ ソ レ）。
        # 最後をシにすると、ソプラノのシと導音を重ねてドへ連続8度になるため（レ ミ ファ ミ 案と聴き比べて採用）
        "T": "rest rest rest rest | rest rest rest rest | C4.B3.A3.B3 pass pass C3.D3.E3.D3 | F3.G3.F3.E3 C3.B2.A2.B2 D3.B2.G2.D3 hold",
    },
    # 聴き比べ：3小節目テノール＝1小節目の材料を上下逆さまに（設計A）
    # mirror1：バスは3小節1拍目で手放し、テノールが一番低い声部として下へ動く（870 の3小節目と同じ）
    "mirror1": {
        "S": "r.D5.E5.F5 E5.C5.G4.C5 run E5.G5.C5.Bb5 | run D5.C5.B4.A4 comp G4.B3.D4.F4 | hold hold hold hold | hold hold hold hold",
        "T": "rest rest rest rest | rest rest rest rest | r.A3.G3.F3 G3.C4.G3.F3 E3:32.D3:32.C3:32.B2:32.C3:16.B2:16 E3.G3.C3.G2 | pass pass pass hold",
        "B": "hold hold hold hold | hold hold hold hold | hold rest rest hold | hold hold hold hold",
    },
    # mirror2：バスのド3は3小節3拍目までのばしたまま。テノールの走句はド3より下へ行かない（幅を縮める）
    "mirror2": {
        "S": "r.D5.E5.F5 E5.C5.G4.C5 run E5.G5.C5.Bb5 | run D5.C5.B4.A4 comp G4.B3.D4.F4 | hold hold hold hold | hold hold hold hold",
        "T": "rest rest rest rest | rest rest rest rest | r.A3.G3.F3 G3.C4.G3.F3 E3:32.D3:32.C3:32.D3:32.E3:16.D3:16 E3.G3.C3.G2 | pass pass pass hold",
    },
}


def realize(events, k):
    if VARIANT in FIGURE_VARIANTS:
        return satb_grand(events, k, bpm=60, vel={"S": 92, "T": 92, "A": 52, "B": 60},
                          figures=FIGURE_VARIANTS[VARIANT])
    if VARIANT in (None, "imitation", "inversion"):   # 旋律を持つソプラノとテノールを強く、アルトとバスを弱く
        return satb_grand(events, k, bpm=60, vel={"S": 92, "T": 92, "A": 52, "B": 60})
    return satb_grand(events, k, bpm=60)
