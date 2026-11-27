from pathlib import Path
import pypdfium2 as pdfium,json
from PIL import Image,ImageOps,ImageDraw
from pypdf import PdfReader
root=Path('.runtime/appliance');results=[]
for suffix in ['', '-standalone']:
 folder=root/('composition-report-review'+suffix);pdf=pdfium.PdfDocument(str(folder/'promotion-report.pdf'));tiles=[]
 for i,page in enumerate(pdf):
  image=page.render(scale=1.2).to_pil().convert('RGB');image.save(folder/('page-'+str(i+1)+'.png'));image.thumbnail((420,594));tile=Image.new('RGB',(440,625),'#e9ecee');tile.paste(image,((440-image.width)//2,20));ImageDraw.Draw(tile).text((12,605),str(i+1),fill='black');tiles.append(tile)
 sheet=Image.new('RGB',(440*min(3,len(tiles)),625*((len(tiles)+2)//3)),'#dfe5e8')
 for i,tile in enumerate(tiles):sheet.paste(tile,((i%3)*440,(i//3)*625))
 sheet.save(folder/'contact.png');text=''.join(p.extract_text() for p in PdfReader(folder/'promotion-report.pdf').pages);assert 'P4' in text and '[S' in text;results.append({'edition':suffix or 'platform','pages':len(pdf),'draft':True,'citations':True})
(root/'composition-report-exports.json').write_text(json.dumps(results,indent=2),'utf8');print(results)
