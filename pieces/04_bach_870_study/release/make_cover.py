import subprocess, os
from music21 import converter, stream, expressions, clef, instrument, layout, meter, note, metadata, tempo
src = '/home/claude/compose-lab/pieces/04_bach_870_study/stages/06_lines_16th/04_bach_870_study_figured.musicxml'
s = converter.parse(src)
s.metadata = metadata.Metadata(); s.metadata.title = ''; s.metadata.movementName = ''; s.metadata.composer = ''
for mm in list(s.recurse().getElementsByClass(tempo.MetronomeMark)):
    mm.activeSite.remove(mm)
labels = [(0, 'I'), (2, 'V⁷/IV'),
          (4, 'IV'), (5, 'ii⁷'), (6, 'vii°'), (7, 'V⁷'),
          (8, 'I'), (11, 'V⁷/IV'),
          (12, 'IV'), (13, 'ii⁶₅'), (14, 'V⁴₂'), (15, 'I⁶')]
for p in s.parts:
    p.partName = ''; p.partAbbreviation = ''
    for inst in p.recurse().getElementsByClass('Instrument'):
        inst.partName = ''; inst.partAbbreviation = ''
    for n in p.recurse().notes:
        n.lyrics = []
    for te in list(p.recurse().getElementsByClass(expressions.TextExpression)):
        te.activeSite.remove(te)
ana = stream.Part()
for b in range(1, 5):
    m = stream.Measure(number=b)
    if b == 1:
        m.insert(0, clef.PercussionClef()); m.insert(0, meter.TimeSignature('4/4'))
        m.insert(0, layout.StaffLayout(staffLines=1))
    for beat in range(4):
        r = note.Rest(quarterLength=1); r.style.hideObjectOnPrint = True; m.insert(beat, r)
    for off, t in labels:
        if int(off // 4) + 1 == b:
            te = expressions.TextExpression(t); te.style.fontSize = 14; m.insert(off % 4, te)
    ana.append(m)
s.append(ana)
s.write('musicxml', fp='labeled.musicxml')
x = open('labeled.musicxml').read()
x = x.replace('<staff-lines>1</staff-lines>', '<staff-lines>0</staff-lines>')
open('labeled.musicxml', 'w').write(x)
env = dict(os.environ, QT_QPA_PLATFORM='offscreen')
subprocess.run(['mscore3', '-o', 'labeled.pdf', 'labeled.musicxml'], env=env, capture_output=True)
subprocess.run(['pdftoppm', '-png', '-r', '600', '-f', '1', '-l', '1', 'labeled.pdf', 'page'])
