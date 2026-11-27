from pathlib import Path
import fitz,json
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'.runtime/appliance/canvas-report/research.pdf';doc=fitz.open(p)
assert len(doc)>0;text=''.join(page.get_text() for page in doc);assert len(text)>200
doc[0].get_pixmap(matrix=fitz.Matrix(1,1)).save(str(p.with_name('report-preview.png')))
print('Generated report readable',len(doc),'pages',len(text),'characters')
