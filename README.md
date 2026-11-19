# compose-lab

曲をPython（music21）で書き、譜面と音声に書き出す作業場。詳しい構造とClaudeへのルールは `CLAUDE.md` にある。

## セットアップ

```
pip install -r requirements.txt
```

- 譜面（PDF）を出したい場合：MuseScore（3 または 4）をインストールする
- 音声（MP3）を出したい場合：fluidsynth、GMサウンドフォント、ffmpeg をインストールする
  - mac: `brew install fluid-synth ffmpeg` のあと、環境変数 `SOUNDFONT` に .sf2 のパスを設定する
  - Ubuntu: `apt install fluidsynth fluid-soundfont-gm ffmpeg`
- どちらもなくても、MusicXML と MIDI は出力される。MusicXMLをMuseScoreで開けば見られるし、再生もできる

## 試す

```
python build.py pieces/01_chorale         # コラール（lint: 問題なし）
python build.py pieces/01b_mistake_demo   # わざと連続5度を入れた例
python build.py pieces/02_loop            # ミニマル系のループ
python build.py pieces/02_loop --style bach   # 同じ曲をバッハの規則で見る
python analyze_bach.py bach/bwv66.6 --lint
```

新しい曲は `pieces/01_chorale` をフォルダごと複製して始める。gitは必須ではないが、`git init` しておくと案の比較がしやすい。
