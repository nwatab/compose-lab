"""07（Study No. 5）の楽譜を SoundCloud 用の正方形画像（3000×3000）にする。冒頭8小節を2小節×4段（ピアノ2段譜は背が低いので、正方形に近づけるため）。"""
import os, subprocess
from music21 import converter, layout, metadata, tempo, dynamics, expressions
from PIL import Image, ImageOps

src = "/home/claude/compose-lab/pieces/07_piano_f/out/07_piano_f.musicxml"
s = converter.parse(src).measures(1, 8)
s.metadata = metadata.Metadata(); s.metadata.title = ""; s.metadata.composer = ""; s.metadata.movementName = ""
for cls in (tempo.MetronomeMark, dynamics.Dynamic):
    for x in list(s.recurse().getElementsByClass(cls)):
        x.activeSite.remove(x)
for n in s.recurse().notes:          # 和音名（歌詞）は表紙には出さない
    n.lyrics = []
for p in s.parts:   # 2小節ごとに改段、楽器名は出さない
    p.partName = ""; p.partAbbreviation = ""
    for ins in p.recurse().getElementsByClass("Instrument"):
        ins.partName = ""; ins.partAbbreviation = ""; ins.instrumentName = ""; ins.instrumentAbbreviation = ""
    for k in (3, 5, 7):
        mk = p.measure(k)
        if mk is not None:
            mk.insert(0, layout.SystemLayout(isNew=True))
s.insert(0, layout.StaffGroup(list(s.parts), symbol="brace", barTogether=True))
s.write("musicxml", fp="sq.musicxml")
x = open("sq.musicxml").read()
x = x.replace("<millimeters>7</millimeters>", "<millimeters>5</millimeters>")
x = x.replace("</scaling>", """</scaling>
    <page-layout>
      <page-height>3360</page-height>
      <page-width>2600</page-width>
      <page-margins type="both">
        <left-margin>120</left-margin><right-margin>120</right-margin>
        <top-margin>120</top-margin><bottom-margin>120</bottom-margin>
      </page-margins>
    </page-layout>""", 1)
open("sq.musicxml", "w").write(x)
env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
subprocess.run(["mscore3", "-o", "sq.pdf", "sq.musicxml"], env=env, capture_output=True)
for f in os.listdir("."):
    if f.startswith("pg-"): os.remove(f)
subprocess.run(["pdftoppm", "-png", "-r", "500", "sq.pdf", "pg"], check=True)
pages = sorted(f for f in os.listdir(".") if f.startswith("pg-") and f.endswith(".png"))
crops = []
for f in pages:
    im = Image.open(f).convert("L")
    box = ImageOps.invert(im).point(lambda v: 255 if v > 40 else 0).getbbox()
    if box:
        crops.append(Image.open(f).convert("RGB").crop(box))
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
