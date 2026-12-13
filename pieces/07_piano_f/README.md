# 07 ピアノ曲 へ短調（仮題）

右手の「ジャーン、ジャーンジャジャーン」という旋律と、左手のうねる16分音符から始めた曲。A–A′–B–A の三部形式。

| 部分 | 小節 | 調 | テンポ | 中身 |
|---|---|---|---|---|
| A | 1〜16 | へ短調 | ♩=96 | 主題（前楽節は V で開き、後楽節は V→i で閉じる）。左手は半音のうねうね |
| A′ | 17〜32 | へ短調 | ♩=96 | 和音を VI から付け直し、旋律をオクターブに。後半は動機を半音ずつ上げる展開 |
| つなぎ | 33〜34 | へ短調→変イ長調 | ♩=80→72 | コラールの頭を予告し、バスを F→E♭ に下げて調を移す |
| B | 35〜50 | 変イ長調→へ短調 | ♩=68 | 4声のコラール（compose-lab の `07b_chorale_sketch`）。声部を少しずつ増やし、少しずつ減らす |
| A | 51〜60 | へ短調 | ♩=96 | 最初のAを短くして閉じる |

- 決めたことの記録：`PLAN.md`（本人の決定と、Claude が補ったところを分けて書いてある）
- 最終版：`release/study07.*`（MusicXML・MIDI・PDF・MP3 プレビュー）。Muse Sounds での書き出し（FLAC）はこれから
- 作り直し：`sketches/` で `python3 full7.py`（`out/sketch07_*.musicxml` と `pieces/07b_chorale_sketch/out/` を読む。先に `a32_v4.py`・`afinal.py`、B は `python build.py pieces/07b_chorale_sketch`）
- コラール B の lint：`python build.py pieces/07b_chorale_sketch` → ✓ 問題なし
