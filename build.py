"""使い方: python build.py pieces/01_chorale [--style bach] [--no-render]

1. piece.py の SKELETON を検証して lint を表示
2. piece.py の realize() で Score を作る
3. pieces/<name>/out/ に MusicXML・MIDI（あれば PDF・MP3）を書き出す
"""
import argparse
import importlib.util
import sys
from pathlib import Path

from music21 import key as m21key, metadata

from lib import lint, model
from lib.render import render


def load(piece_dir: Path):
    spec = importlib.util.spec_from_file_location("piece", piece_dir / "piece.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("piece")
    ap.add_argument("--style", help="lint のスタイルを上書き (例: bach, minimal)")
    ap.add_argument("--no-render", action="store_true", help="lint だけ実行")
    ap.add_argument("--texture", help="piece.py の TEXTURES から伴奏の型を選ぶ")
    ap.add_argument("--variant", help="piece.py の VARIANTS から選んだ進行で書き出す（A/B比較用）")
    a = ap.parse_args()

    d = Path(a.piece)
    piece = load(d)
    k = m21key.Key(piece.KEY)
    prog = piece.VARIANTS[a.variant] if a.variant in getattr(piece, "VARIANTS", {}) else getattr(piece, "PROGRESSION", None)
    rows = (getattr(piece, "SKELETON", None) if a.variant not in getattr(piece, "VARIANTS", {}) else None) or model.from_progression(
        prog, getattr(piece, "BEATS_PER_BAR", 4))
    name = d.name + (f"_{a.variant}" if a.variant else "") + (f"_{a.texture}" if a.texture else "")
    if a.texture:
        piece.TEXTURE = a.texture
    melody = getattr(piece, "MELODY", None)
    if a.variant and a.variant in getattr(piece, "MELODY_VARIANTS", {}):
        melody = piece.MELODY_VARIANTS[a.variant]   # 旋律だけを差し替えた聴き比べ
    tenor = getattr(piece, "TENOR", None)
    if a.variant and a.variant in getattr(piece, "TENOR_VARIANTS", {}):
        tenor = piece.TENOR_VARIANTS[a.variant]
    bass = getattr(piece, "BASS", None)
    if a.variant and a.variant in getattr(piece, "BASS_VARIANTS", {}):
        bass = piece.BASS_VARIANTS[a.variant]     # バスだけを差し替えた聴き比べ
    events = model.parse(rows, k, melody, bass, tenor, getattr(piece, "LH_SPAN", None))
    style = a.style or getattr(piece, "STYLE", "bach")

    print(f"== {name}  key={k}  style={style}")
    problems = lint.check(events, k, style=style, loop=getattr(piece, "LOOP", False))
    print(lint.report(problems))

    if not a.no_render:
        piece.VARIANT = a.variant
        score = piece.realize(events, k)
        if getattr(piece, "FIGURES", None) or a.variant in getattr(piece, "FIGURE_VARIANTS", {}):
            rp = lint.check_realized(score, style=style)
            print("-- 装飾後の検査 --")
            print(lint.report(rp))
            problems += rp
        score.insert(0, metadata.Metadata(title=getattr(piece, "TITLE", name), composer=""))
        for f in render(score, d / "out", name):
            print("→", f)
    sys.exit(1 if any(p.severity == "error" for p in problems) else 0)


if __name__ == "__main__":
    main()
