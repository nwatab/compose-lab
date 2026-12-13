"""06 の楽譜を SoundCloud 用の正方形画像（3000×3000）にする。4小節×2段。"""
import os, subprocess
from music21 import converter, layout, metadata, tempo
from PIL import Image, ImageOps

src = "/home/claude/compose-lab/pieces/06_strings_g/out/06_strings_g.musicxml"
s = converter.parse(src)
s.metadata = metadata.Metadata(); s.metadata.title = ""; s.metadata.composer = ""; s.metadata.movementName = ""
for mm in list(s.recurse().getElementsByClass(tempo.MetronomeMark)):
    mm.activeSite.remove(mm)
for p in s.parts:   # 5小節目から2段目
    m5 = p.measure(5)
    if m5 is not None:
        m5.insert(0, layout.SystemLayout(isNew=True))
s.write("musicxml", fp="sq.musicxml")
# 1段に4小節が入るよう、横長の大きいページ（A3横）にして五線を小さめにする
x = open("sq.musicxml").read()
x = x.replace("<millimeters>7</millimeters>", "<millimeters>5</millimeters>")
x = x.replace("</scaling>", """</scaling>
    <page-layout>
      <page-height>2376</page-height>
      <page-width>3360</page-width>
      <page-margins type="both">
        <left-margin>120</left-margin><right-margin>120</right-margin>
        <top-margin>120</top-margin><bottom-margin>120</bottom-margin>
      </page-margins>
    </page-layout>""", 1)
open("sq.musicxml", "w").write(x)
env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
subprocess.run(["mscore3", "-o", "sq.pdf", "sq.musicxml"], env=env, capture_output=True)
subprocess.run(["pdftoppm", "-png", "-r", "500", "sq.pdf", "pg"], check=True)

pages = sorted(f for f in os.listdir(".") if f.startswith("pg-") and f.endswith(".png"))
crops = []
for f in pages:
    im = Image.open(f).convert("L")
    box = ImageOps.invert(im).point(lambda v: 255 if v > 40 else 0).getbbox()
    if box:
        crops.append(Image.open(f).convert("RGB").crop(box))
# ページが分かれたら縦に積む
gap = 120
w = max(c.width for c in crops); h = sum(c.height for c in crops) + gap * (len(crops) - 1)
body = Image.new("RGB", (w, h), "white"); y = 0
for c in crops:
    body.paste(c, (0, y)); y += c.height + gap

S, margin = 3000, 220
scale = min((S - 2 * margin) / body.width, (S - 2 * margin) / body.height)
body = body.resize((int(body.width * scale), int(body.height * scale)), Image.LANCZOS)
out = Image.new("RGB", (S, S), "white")
out.paste(body, ((S - body.width) // 2, (S - body.height) // 2))
out.save("cover_3000.png")
print(len(pages), "pages ->", body.size)
