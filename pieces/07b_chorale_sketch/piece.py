"""07（へ短調のピアノ曲）の B：変イ長調のコラール。いまは最初の4小節だけ。

旋律（本人）：A♭ A♭ B♭ A♭｜B♭ C D♭ E♭｜F E♭ F D♭｜（D♭をタイで1小節のばす）
和音は Claude の案（段階2）。VARIANTS の a / b を聴き比べ、採用したものだけ残す。
"""
from lib.realize import satb_grand

KEY = "A-"
STYLE = "bach"
BPM = 68   # 本人「コラールをもっと遅く、ゆっくり」（86 → 66）→「66のところを68に」（2026-12-13）

# 本人の旋律（和音1つにつき1音。4小節目は3小節目の最後の D♭ をのばすので音なし）
MELODY = "Ab4 Ab4 Bb4 Ab4 | Bb4 C5 Db5 Eb5 | F5 Eb5 F5 Db5"

VARIANTS = {
    # a：機能和声どおり（2小節目は低音を旋律と逆向きにして連続8度を避けた）。区切りは V7（D♭ は V7 の第7音）で開いたまま次へ
    "a": "I IV V6 I | ii6 I6 ii V | vi I6 ii6 V7 | - - - -",
    # b：暗い長調。2小節目に借用の iv（D♭ F♭ A♭）、区切りも iv でやわらかく開く
    "b": "I IV V6 I | ii6 I iv V | vi I6 ii6 iv | - - - -",
}
# 旋律2案目（本人、全部4分音符、2026-12-12）。古典的な機能和声のコラール（本人の要望）。和声は Claude の案（段階2）
MELODY_VARIANTS = {
    "c2": "Ab4 Ab4 Bb4 C5 | Db5 C5 Db5 Bb4 | Db5 C5 Db5 Bb4 | C5 Db5 Db5 C5 | Db5 Bb4 | F5 Eb5 F5 Db5 | Eb5 F5 F5 Eb5 | F5 Db5",
}
# c3：c2 の後ろに本人の続き（D♭ F E♭ C D♭ E♭ C C E♭ D♭ B♭、全部4分音符）を足す。最後の B♭ は小節を埋めるため2拍。
# 最後は V7/vi（＝へ短調の V7、C E G B♭）。B♭ をその第7音にして、へ短調の主題へ帰る準備をする（Claude の案）
MELODY_VARIANTS["c3"] = MELODY_VARIANTS["c2"] + " | Db5 F5 Eb5 C5 | Db5 Eb5 C5 C5 | Eb5 Db5 Bb4"
VARIANTS["c2"] = "I IV V6 I | ii I6 IV6 V6 | - - - - | V65 I IV V | I IV ii I6 | IV6 V6 - - | vi I6 ii6 ii | V vi6 ii V | ii6 V7 - - | - - - -"
VARIANTS["c3"] = VARIANTS["c2"] + " | IV ii V I | IV V vi I6 | iii IV V7/vi -"
# 10→11小節目の V7→IV（逆行、第7音が解決しない）を直す2案（Claude の案、本人「かえる」）
#  c3a：9〜10小節目の D♭ の下を V7 ではなく IV（下属和音）にする。区切りは IV で開いたまま、11小節目は ii6 から
#  c3b：V7 のまま、11小節目を V9 → V → I と属和音を引きのばしてから I に解決する
MELODY_VARIANTS["c3a"] = MELODY_VARIANTS["c3b"] = MELODY_VARIANTS["c3"]
_head = "I IV V6 I | ii I6 IV6 V6 | - - - - | V65 I IV V | I IV ii I6 | IV6 V6 - - | vi I6 ii6 ii | V vi6 ii V"
VARIANTS["c3a"] = _head + " | ii6 IV - - | - - - - | ii6 ii V I | IV V vi I6 | iii IV V7/vi -"
VARIANTS["c3b"] = _head + " | ii6 V7 - - | - - - - | V7 V9 V I | IV V vi I6 | iii IV V7/vi -"
# c4a / c4b：本人が冒頭を変更（全部4分音符）。A♭ A♭ B♭ A♭｜B♭ C D♭ D♭｜C D♭ B♭（B♭ を次の小節いっぱいまでのばす）
# 元の3小節が4小節になり、B は全部で14小節。冒頭の和音は Claude の案
_old_m, _new_m = "Ab4 Ab4 Bb4 C5 | Db5 C5 Db5 Bb4 |", "Ab4 Ab4 Bb4 Ab4 | Bb4 C5 Db5 Db5 | C5 Db5 Bb4 |"
_old_h, _new_h = "I IV V6 I | ii I6 IV6 V6 | - - - - |", "I IV V6 I | ii6 I6 IV6 ii | I6 IV6 V6 - | - - - - |"
for _v in ("a", "b"):
    MELODY_VARIANTS["c4" + _v] = MELODY_VARIANTS["c3"].replace(_old_m, _new_m)
    VARIANTS["c4" + _v] = VARIANTS["c3" + _v].replace(_old_h, _new_h)
# c5a / c5b：本人「削る」。c4 から5〜7小節目（D♭ C D♭ B♭｜C D♭ D♭ C｜D♭ B♭）を削除し、B は11小節
_cut_m = "Db5 C5 Db5 Bb4 | C5 Db5 Db5 C5 | Db5 Bb4 | "
_cut_h = "V65 I IV V | I IV ii I6 | IV6 V6 - - | "
for _v in ("a", "b"):
    assert _cut_m in MELODY_VARIANTS["c4" + _v] and _cut_h in VARIANTS["c4" + _v]
    MELODY_VARIANTS["c5" + _v] = MELODY_VARIANTS["c4" + _v].replace(_cut_m, "")
    VARIANTS["c5" + _v] = VARIANTS["c4" + _v].replace(_cut_h, "")
# 採用（本人、2026-12-12）：c5a。本人「11小節目で中途半端に終わっているものを12小節目まで続ける」→ 最後の V7/vi（B♭）を12小節目いっぱいまでのばす
# このあと本人が「Aへ向かう予感の4小節」（13〜16小節目）を付けて、B は16小節になる予定
VARIANTS["c6"] = VARIANTS["c5a"] + " | - - - -"
MELODY_VARIANTS["c6"] = MELODY_VARIANTS["c5a"]
# c7：本人「11小節目の4拍目に和音を足し、それを伸ばす」。3拍目は ii（＝へ短調の iv）、4拍目で V7/vi（＝へ短調の V7）に変え、12小節目いっぱいまでのばす
#     旋律の B♭ は3拍目から12小節目までタイでのばしたまま（B♭ は両方の和音の構成音）。3拍目の和音の選択は Claude
assert VARIANTS["c5a"].endswith("iii IV V7/vi -")
VARIANTS["c7"] = VARIANTS["c5a"][:-len("iii IV V7/vi -")] + "iii IV ii V7/vi | - - - -"
MELODY_VARIANTS["c7"] = MELODY_VARIANTS["c5a"] + " Bb4~"
# c8：本人が11小節目の旋律を「E♭ D♭ A♭ B♭」に変更（全部4分音符）。4拍目の B♭ から V7/vi を12小節目までのばす（前回の本人の指示どおり）
#     3拍目の A♭ は2拍目と同じ IV の中で動く音にした（IV→V7/vi＝へ短調の VI→V7）。和音の選択は Claude
assert MELODY_VARIANTS["c7"].endswith("Eb5 Db5 Bb4 Bb4~")
MELODY_VARIANTS["c8"] = MELODY_VARIANTS["c7"][:-len("Eb5 Db5 Bb4 Bb4~")] + "Eb5 Db5 Ab4 Bb4"
VARIANTS["c8"] = VARIANTS["c7"].replace("iii IV ii V7/vi | - - - -", "iii IV IV V7/vi | - - - -")
# d1：本人が1〜8小節目を書き直し（全部4分音符、2026-12-12）。「Aa」は A♭ と読んだ（要確認）。
#     各句の5音目は次の小節の頭に入り、最後の音を小節の終わりまでのばす（4拍に合わせて「-」を1つ減らした）。
#     のばしている間はアルト・テノールを動かす（本人）→ のばす音を含む和音を拍ごとに替える。
#     9〜12小節目は c8 の9〜12小節目（本人「今の9〜11もいい感じ」）。13〜16は未定。和声は Claude の案
MELODY_VARIANTS["d1"] = ("Ab4 Ab4 Bb4 Ab4 | Ab4 Bb4 C5 Db5 | Db5 Bb4 C5 Db5 | Ab4 Ab4~ Ab4~ Ab4~ | "
                         "F5 Eb5 F5 Db5 | Db5 Eb5 F5 F5 | Eb5 F5 Eb5 Db5 | C5 Bb4 Bb4~ Bb4~ | "
                         "Db5 F5 Eb5 C5 | Db5 Eb5 C5 C5 | Eb5 Db5 Ab4 Bb4")
VARIANTS["d1"] = ("I IV V6 I | vi V I6 IV6 | ii6 V vi IV | I IV64 I vi | "
                  "ii V ii6 IV | IV6 I6 ii6 vi | I6 ii6 V V7 | I V V6 V7 | "
                  "V7 V9 V I | IV V vi I6 | iii IV IV V7/vi | - - - -")
# d2：本人「4小節目の A♭ は下がりすぎ、B♭ に降りて」「内声は2分音符で」
#     4小節目は B♭ を4拍のばし、下は V（2分）→ V7（2分）。5小節目の頭は V7→vi（偽終止）にして第7音 D♭→C を解決
#     8小節目は C のあと B♭ を3拍のばし、下は V（1拍）→ V7（2分）
MELODY_VARIANTS["d2"] = (MELODY_VARIANTS["d1"]
    .replace("| Ab4 Ab4~ Ab4~ Ab4~ |", "| Bb4 Bb4~ |")
    .replace("| C5 Bb4 Bb4~ Bb4~ |", "| C5 Bb4 Bb4~ |"))
VARIANTS["d2"] = (VARIANTS["d1"]
    .replace("| I IV64 I vi | ii V ii6 IV |", "| V - V7 - | vi V ii6 IV |")
    .replace("| I V V6 V7 |", "| I V V7 - |"))
assert MELODY_VARIANTS["d2"] != MELODY_VARIANTS["d1"] and VARIANTS["d2"].count("V - V7 -") == 1 and "| I V V7 - |" in VARIANTS["d2"]
# d3：本人が1〜4小節目を再修正。A♭ A♭ B♭ A♭｜A♭ B♭ C D♭｜C B♭ C A♭｜（A♭ をタイでのばし、内声を2分音符で変化）
#     3小節目は vi V6 I IV6、4小節目は A♭ の下で I（2分）→ vi（2分）。5小節目は ii から（d1 と同じ）。和声は Claude
_m, _p = MELODY_VARIANTS["d2"], VARIANTS["d2"]
assert "| Db5 Bb4 C5 Db5 | Bb4 Bb4~ |" in _m and "| ii6 V vi IV | V - V7 - | vi V ii6 IV |" in _p
MELODY_VARIANTS["d3"] = _m.replace("| Db5 Bb4 C5 Db5 | Bb4 Bb4~ |", "| C5 Bb4 C5 Ab4 | Ab4~ Ab4~ |")
VARIANTS["d3"] = _p.replace("| ii6 V vi IV | V - V7 - | vi V ii6 IV |", "| vi V6 I IV6 | I - vi - | ii V ii6 IV |")
# d4：本人の修正（2026-12-13）
#   - 4小節目の頭（I）は下3声のうちバスだけ鳴らす（アルト・テノールは休み、3拍目の vi から入る）→ realize() の figures
#   - 7小節目も4拍目の音（D♭）から8小節目いっぱいまでのばす。下は 7小節目 I6 ii6 I IV、8小節目 IV6（2分）→ ii（2分）
#     （前の V7→IV の逆行を避けるため7小節目3・4拍目も変更。和声は Claude）
#   - 12小節目は旋律を B♭ から C へ。下は V7/vi（＝へ短調のV7）のまま鳴らし直し、終わっていない感じを残す
_m, _p = MELODY_VARIANTS["d3"], VARIANTS["d3"]
assert "| C5 Bb4 Bb4~ |" in _m and "| I6 ii6 V V7 | I V V7 - |" in _p and _p.endswith("iii IV IV V7/vi | - - - -")
MELODY_VARIANTS["d4"] = _m.replace("| C5 Bb4 Bb4~ |", "| Db5~ Db5~ |") + " | C5"
VARIANTS["d4"] = (_p.replace("| I6 ii6 V V7 | I V V7 - |", "| I6 ii6 I IV | IV6 - ii - |")
                  .replace("iii IV IV V7/vi | - - - -", "iii IV IV V7/vi | V7/vi - - -"))
# d5：本人の修正（2026-12-13）
#   - 4小節目頭の休符を音に戻す（アルト・テノールも2分音符で鳴らす）→ realize() の後処理をやめる
#   - 13〜16小節目を追加（本人、全部4分音符。「Aa」は A♭）：A♭ A♭ B♭ C｜(C タイ)｜A♭ C B♭ A♭｜(A♭ タイ)
#   - タイの小節（14・16）は下3声を2分音符で動かす
#   和声（Claude の案）：12小節目のへ短調のV7から、13小節目でへ短調に着く（変イ長調の vi＝へ短調の i）。
#   13: vi IV ii vi6（へ短調の i VI iv i6）｜14: V/vi→V7/vi（へ短調の V→V7）｜15: vi vi6 ii6 IV（i i6 iv6 VI）｜16: vi→vi6（i→i6）→ Aへ
MELODY_VARIANTS["d5"] = MELODY_VARIANTS["d4"] + " | Ab4 Ab4 Bb4 C5 | C5~ C5~ | Ab4 C5 Bb4 Ab4 | Ab4~ Ab4~"
VARIANTS["d5"] = VARIANTS["d4"] + " | vi IV ii vi6 | V/vi - V7/vi - | vi vi6 ii6 IV | vi - vi6 -"
# d6：本人（2026-12-13）「14小節目の頭の打鍵は不要、余韻がない」→ 13小節目4拍目の vi6 を14小節目の前半までのばし、3拍目で V7/vi
#     「左手が10度も広がるのは広がりすぎ」→ LH_SPAN＝12（バスとテノールの幅を1オクターブ以内に）
assert "| vi IV ii vi6 | V/vi - V7/vi - |" in VARIANTS["d5"] and "| Ab4 Ab4 Bb4 C5 | C5~ C5~ |" in MELODY_VARIANTS["d5"]
VARIANTS["d6"] = VARIANTS["d5"].replace("| vi IV ii vi6 | V/vi - V7/vi - |", "| vi IV ii vi6 | - - V7/vi - |")
MELODY_VARIANTS["d6"] = MELODY_VARIANTS["d5"].replace("| Ab4 Ab4 Bb4 C5 | C5~ C5~ |", "| Ab4 Ab4 Bb4 C5 | C5~ |")
# LH_SPAN＝12 にすると、4→5小節目（vi → ii）で外声の並達5度（warning）が出たので、5小節目の頭を IV にして避ける
assert "| I - vi - | ii V ii6 IV |" in VARIANTS["d6"]
VARIANTS["d6"] = VARIANTS["d6"].replace("| I - vi - | ii V ii6 IV |", "| I - vi - | IV V ii6 IV |")
LH_SPAN = 12
# d7：本人（2026-12-13）
#   - 8小節目のソプラノは C の全音符（7小節目4拍目の D♭ はのばさない）。下は I → vi（2分ずつ）。和声は Claude
#   - 4小節目の I を消し、3小節目4拍目の IV6 を4小節目前半までのばす（余韻）。3拍目で vi
#   - バスの跳躍：和音は変えずに、バスの音域を狭めて（G2〜A♭3）オクターブ単位の大きな跳躍を減らす（Claude の案）
assert "| C5 Bb4 C5 Ab4 | Ab4~ Ab4~ |" in MELODY_VARIANTS["d6"] and "| Db5~ Db5~ |" in MELODY_VARIANTS["d6"]
MELODY_VARIANTS["d7"] = (MELODY_VARIANTS["d6"].replace("| C5 Bb4 C5 Ab4 | Ab4~ Ab4~ |", "| C5 Bb4 C5 Ab4 | Ab4~ |")
                         .replace("| Db5~ Db5~ |", "| C5 C5~ |"))
assert "| vi V6 I IV6 | I - vi - |" in VARIANTS["d6"] and "| I6 ii6 I IV | IV6 - ii - |" in VARIANTS["d6"]
VARIANTS["d7"] = (VARIANTS["d6"].replace("| vi V6 I IV6 | I - vi - |", "| vi V6 I IV6 | - - vi - |")
                  .replace("| I6 ii6 I IV | IV6 - ii - |", "| I6 ii6 I IV | I - vi - |"))
# バスの音域を狭めたら、10小節目 IV→V でバスとソプラノが同じ向きに D♭→E♭（連続8度、error）になったので、IV を IV6（バス F）にして反行させる
assert VARIANTS["d7"].count("| IV V vi I6 |") == 1
VARIANTS["d7"] = VARIANTS["d7"].replace("| IV V vi I6 |", "| IV6 V vi I6 |")
from lib import voicing as _voicing
_voicing.RANGES["B"] = (43, 56)   # G2〜A♭3
# d8：本人「16小節目の最初の vi は押さずに、前（15小節目4拍目の IV）から4声ともタイでのばして」→ 3拍目で vi6
assert VARIANTS["d7"].endswith("| vi - vi6 -") and MELODY_VARIANTS["d7"].endswith("| Ab4~ Ab4~")
VARIANTS["d8"] = VARIANTS["d7"][:-len("| vi - vi6 -")] + "| - - vi6 -"
MELODY_VARIANTS["d8"] = MELODY_VARIANTS["d7"][:-len("| Ab4~ Ab4~")] + "| Ab4~"
PROGRESSION = VARIANTS["d8"]
MELODY = MELODY_VARIANTS["d8"]


# 強弱（本人「静かに始まり、盛り上がって、静かに終わる」2026-12-13）。山の位置と段階は Claude の補間：
#   1〜6 p → 7〜8 クレッシェンド → 9〜13 mf → 14〜15 ディミヌエンド → 16 pp（本人「記号が長すぎる」→ 2小節ずつに短縮）
LEVEL = {"pp": 34, "p": 46, "mf": 70}
def _vel(x):            # x＝小節番号（0始まり）＋小節内の位置
    if x < 6: return LEVEL["p"]
    if x < 8: return LEVEL["p"] + (LEVEL["mf"] - LEVEL["p"]) * (x - 6) / 2
    if x < 13: return LEVEL["mf"]
    if x < 15: return LEVEL["mf"] + (LEVEL["pp"] - LEVEL["mf"]) * (x - 13) / 2
    return LEVEL["pp"]


def _dynamics(sc):
    from music21 import dynamics
    beats = 4
    for pi, part in enumerate(sc.parts):
        for n in part.recurse().notes:
            x = n.getOffsetInHierarchy(part) / beats
            v = _vel(x) + (8 if pi == 0 and n.stemDirection == "up" else 0)   # ソプラノ（上段・符尾↑）を少し浮かせる
            n.volume.velocity = round(v)
    up = sc.parts[0]
    ms = up.getElementsByClass("Measure")
    for idx, mark in ((0, "p"), (8, "mf"), (15, "pp")):
        d = dynamics.Dynamic(mark); d.placement = "below"; ms[idx].insert(0, d)
    for a, b, cls in ((6, 7, dynamics.Crescendo), (13, 14, dynamics.Diminuendo)):
        na = list(ms[a].recurse().notes)[0]; nb = list(ms[b].recurse().notes)[-1]
        up.insert(0, cls(na, nb))


def realize(events, k):
    sc = satb_grand(events, k, bpm=BPM)
    if PROGRESSION in (VARIANTS.get("d5"), VARIANTS.get("d6"), VARIANTS.get("d7"), VARIANTS.get("d8")):
        _dynamics(sc)
    if PROGRESSION is VARIANTS.get("d4"):   # d5 では使わない（本人「休符を音に戻して」）
        # 4小節目の頭はバスだけ鳴らす（本人）。上段の2声目（アルト）と下段の1声目（テノール）の、4小節目頭の音を休符にする
        from music21 import note as m21note
        for part, vi in ((sc.parts[0], 1), (sc.parts[1], 0)):
            m = part.measure(4)
            vs = m.voices
            target = vs[vi] if len(vs) > vi else None
            if target is None:
                continue
            for n in list(target.notes):
                if n.offset == 0:
                    r = m21note.Rest(quarterLength=n.quarterLength)
                    target.replace(n, r)
    return sc
