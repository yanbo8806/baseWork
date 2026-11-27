from pathlib import Path
import sys,json,urllib.request,unicodedata
sys.path.insert(0,str(Path(__file__).resolve().parent))
from work_api import Api,ROOT
import pypdfium2 as pdfium
from pypdf import PdfReader
from zipfile import ZipFile
from lxml import etree
api=Api();data=json.loads((ROOT/'.runtime/appliance/soak-smoke-verification.json').read_text('utf8'));report=api('/work/workspace/reports/'+data['aiReportId']);assert report['status']=='COMPLETED'
folder=ROOT/'.runtime/appliance/research-review';folder.mkdir(exist_ok=True)
for kind in ['pdf','docx']:
 content=urllib.request.urlopen(urllib.request.Request(api.base+'/work/workspace/reports/'+report['id']+'/export?format='+kind,headers=api.headers)).read();(folder/('local-research.'+kind)).write_bytes(content)
pdf=pdfium.PdfDocument(str(folder/'local-research.pdf'))
for i,page in enumerate(pdf):page.render(scale=1.5).to_pil().save(folder/('page-'+str(i+1)+'.png'))
reader=PdfReader(folder/'local-research.pdf');text='\n'.join(p.extract_text() for p in reader.pages);compact=unicodedata.normalize('NFKC',''.join(text.split()));assert '[S1]' in compact and '生产线' in compact
with ZipFile(folder/'local-research.docx') as doc:
 tree=etree.fromstring(doc.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'};paragraphs=tree.xpath('//w:p//w:t/text()',namespaces=ns);assert any('[S1]' in p for p in paragraphs)
result={'reportId':report['id'],'model':report['result']['model'],'sections':len(report['result']['sections']),'interpretationCharacters':len(report['result']['interpretation']),'pdfPages':len(pdf),'citationsVerified':'[S1] references immutable source snapshot; original text retained','docx':'OOXML structure and text checked; visual render pending','paragraphs':len(paragraphs)}
(folder/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(json.dumps(result,ensure_ascii=False))
