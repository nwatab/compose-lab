# Study No. 5 — Piano in F minor, after Chopin's Nocturne No. 13

- SoundCloud：https://soundcloud.com/kurokuro_kurokuro/study-no-5-piano-in-f-minor-after-chopin
- 音源：`study_no5_muse_sounds.flac`（MuseScore＋Muse Sounds のピアノで書き出し、2:52。書き出し後、ゆっくり効くコンプレッサー（−20dB、2.5:1、attack 50ms／release 500ms）＋12dB 持ち上げ＋リミッター（−1.5dB）で、配信の基準に合わせた：−23.2 → −14.1 LUFS、ピーク −1.4 dBTP、強弱の幅 20.6 → 17.5 LU）
- SoundCloud には同じ音源を MP3 160kbps にして上げた（ブラウザ経由のアップロード上限 約3.8MB のため）
- 楽譜：`study07.musicxml`（タイトル入り、MuseScore 用）／`study07.pdf`／`study07.mid`／`study07.mp3`（FluidSynth のプレビュー）
- ジャケット：`cover_3000.png`（`make_cover.py` で生成。冒頭8小節を2小節×4段）
- ジャンル：Classical ／ タグ：piano, chopin, ternary form, harmony study

## この曲でやったこと

- 三部形式（A–A′–B–A）。構成はショパンのノクターン第13番（作品48-1）を参考にした
- A：へ短調。右手の「ジャーン、ジャーンジャジャーン」の主題と、左手の半音のうねうね（段1）。前楽節は i₆⁴→V で開き、後楽節は V7→i で閉じる
- A′：和音を VI から付け直し、旋律をオクターブに。後半は動機を半音ずつ上げる展開（真正ゼクエンツ）、最後は V7→i で閉じる
- 旋律の装飾を4回に割り振る（1回目は原形、2・3回目に少しずつ、最後のAは原形に戻す）
- つなぎ2小節でテンポ・強さ・質感を段階的に落とし、バスを F→E♭ に下げて変イ長調へ
- B：変イ長調の4声コラール（♩=68）。芸大和声の禁則を lint で確認。声部を少しずつ増やし、少しずつ減らす
- Bの最後で accel.、左手がAのうねうねを先に始めて、最後のAへ
