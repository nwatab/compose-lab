"""MuseScore から書き出した音源の音量を、配信の基準（既定 −14 LUFS）に合わせる。

    python master.py <入力.flac> [出力.flac] [--target -14]

処理（Study No. 5 で決めたもの）：
  1. ゆっくり効くコンプレッサー（−20dB、2.5:1、attack 50ms／release 500ms）で、盛り上がり全体をなだらかに下げる
  2. 目標の LUFS になるまで持ち上げる（自動で探す）
  3. リミッター（−1.5dB）で、残った打鍵の頭だけを止める
リミッターだけで持ち上げると f の打鍵が大きく潰れるので、1 を先に入れる。

あわせて SoundCloud 用の MP3（160kbps）も書き出す。ブラウザ経由のアップロードは 1 ファイル約 3.8MB までなので、
長い曲で超える場合は警告する。
"""
import argparse
import re
import subprocess
from pathlib import Path

COMP = "acompressor=threshold=0.1:ratio=2.5:attack=50:release=500:knee=6"
LIMIT = "alimiter=limit=0.84:attack=5:release=80:level=disabled"   # 0.84 ≈ −1.5dB
UPLOAD_LIMIT = 3.8e6


def measure(src, af=None):
    """(平均 LUFS, 強弱の幅 LU, ピーク dBFS) を返す。"""
    chain = (af + "," if af else "") + "ebur128=peak=true"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", chain, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = out[out.rfind("Summary"):]
    get = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-inf)", summary).group(1))
    return get("I"), get("LRA"), get("Peak")


def chain(gain):
    return f"{COMP},volume={gain:.2f}dB,{LIMIT}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst", nargs="?")
    ap.add_argument("--target", type=float, default=-14.0)
    a = ap.parse_args()
    src = Path(a.src)
    dst = Path(a.dst) if a.dst else src.with_name(src.stem + "_master.flac")

    before = measure(src)
    gain = a.target - measure(src, COMP)[0]          # コンプ後の音量から最初の見積もり
    for _ in range(4):                                # リミッターで下がる分を詰める
        now = measure(src, chain(gain))[0]
        if abs(now - a.target) < 0.2:
            break
        gain += a.target - now
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", chain(gain),
                    "-c:a", "flac", "-sample_fmt", "s16", str(dst)], check=True)
    after = measure(dst)

    mp3 = dst.with_suffix(".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-codec:a", "libmp3lame", "-b:a", "160k", str(mp3)],
                   check=True)

    print(f"持ち上げ: {gain:+.1f} dB")
    print(f"           平均 LUFS   強弱の幅 LU   ピーク dBFS")
    print(f"  前      {before[0]:8.1f}   {before[1]:10.1f}   {before[2]:10.1f}")
    print(f"  後      {after[0]:8.1f}   {after[1]:10.1f}   {after[2]:10.1f}")
    print(f"→ {dst}\n→ {mp3}（{mp3.stat().st_size / 1e6:.1f} MB）")
    if mp3.stat().st_size > UPLOAD_LIMIT:
        print("！ MP3 がブラウザ経由のアップロード上限（約 3.8MB）を超えている。ビットレートを下げるか、本人がアップロードする")


if __name__ == "__main__":
    main()
