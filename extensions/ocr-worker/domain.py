"""Boundary and lossless table export helpers; never infer unreadable OCR values."""
import base64
import csv
import io
import re
from pathlib import Path
from bs4 import BeautifulSoup

MAX_BYTES = 16 * 1024 * 1024
TASKS = {'document', 'table', 'fields', 'question'}

def validate_upload(data):
    if not isinstance(data, dict): raise ValueError('请求格式不正确')
    task, mode = data.get('task', 'document'), data.get('mode', 'region')
    if task not in TASKS or mode not in {'page', 'region'}: raise ValueError('请选择有效的识别任务和模式')
    name = data.get('name', '')
    if not isinstance(name, str) or not 1 <= len(name) <= 180 or '/' in name or chr(92) in name or ':' in name or any(ord(c)<32 for c in name): raise ValueError('文件名不正确')
    suffix = Path(name).suffix.lower()
    if suffix not in {'.png', '.jpg', '.jpeg', '.webp', '.pdf'}: raise ValueError('仅支持 PNG/JPG/WebP/PDF')
    encoded = data.get('content', '')
    if not isinstance(encoded, str) or len(encoded) > (MAX_BYTES * 4 // 3 + 8): raise ValueError('文件不能超过16MB')
    try: raw = base64.b64decode(encoded, validate=True)
    except Exception as e: raise ValueError('文件编码不正确') from e
    if not raw or len(raw)>MAX_BYTES: raise ValueError('文件为空或超过16MB')
    is_pdf = suffix == '.pdf'
    pages = data.get('maxPages', 5)
    if type(pages) is not int or not 1 <= pages <= 5: raise ValueError('每次最多识别5页PDF')
    if is_pdf:
        if not raw.startswith(b'%PDF'): raise ValueError('PDF文件内容不正确')
        if task not in {'document','table'}: raise ValueError('字段提取和图片问答仅支持图片')
    else:
        from PIL import Image
        try:
            with Image.open(io.BytesIO(raw)) as img:
                if img.format not in {'PNG','JPEG','WEBP'} or img.width * img.height > 16_000_000: raise ValueError('图片格式不支持或超过1600万像素')
                img.verify()
        except Exception as e: raise ValueError('图片无法解码或尺寸超过限制') from e
    fields = data.get('fields', [])
    if not isinstance(fields, list) or len(fields)>30 or any(not isinstance(x,str) or not x.strip() or len(x)>80 for x in fields): raise ValueError('字段名最多30个，每个不超过80字')
    question = data.get('question', '')
    if not isinstance(question,str) or len(question)>1000: raise ValueError('问题不能超过1000字')
    if task=='question' and not question.strip(): raise ValueError('请输入关于图片内容的问题')
    request_key = data.get('requestKey', '')
    if not isinstance(request_key,str) or not re.fullmatch(r'[A-Za-z0-9_-]{16,100}',request_key): raise ValueError('缺少有效的请求编号')
    return raw, {'name':name,'task':task,'mode':mode,'maxPages':pages,'fields':fields,'question':question,'requestKey':request_key,'pdf':is_pdf,'suffix':suffix}

def html_tables(markdown):
    """Export model-returned table cells, preserving merges as a rectangular grid."""
    soup = BeautifulSoup(markdown, 'html.parser')
    tables=[]
    for table in soup.find_all('table',limit=30):
        cells={}; max_col=0; max_row=0
        for row_index,row in enumerate(table.find_all('tr',recursive=True)[:2000]):
            if row.find_parent('table') is not table: continue
            col=0
            for cell in row.find_all(['td','th'],recursive=False)[:200]:
                while (row_index,col) in cells: col+=1
                def span(name):
                    try: return max(1,min(int(cell.get(name,1)),100))
                    except (TypeError,ValueError): return 1
                rs,cs=span('rowspan'),span('colspan')
                value=cell.get_text(' ',strip=True)
                for r in range(row_index,min(2000,row_index+rs)):
                    for c in range(col,min(200,col+cs)): cells[(r,c)]=value if r==row_index and c==col else ''
                max_row=max(max_row,row_index+rs);max_col=max(max_col,col+cs);col+=cs
        if cells:
            tables.append([[cells.get((r,c),'') for c in range(min(max_col,200))] for r in range(min(max_row,2000))])
    if not tables:
        lines=markdown.splitlines();i=0
        while i+1<len(lines):
            if '|' in lines[i] and re.fullmatch(r'[\s|:\-]+',lines[i+1]) and '-' in lines[i+1]:
                values=[lines[i]];i+=2
                while i<len(lines) and '|' in lines[i] and lines[i].strip(): values.append(lines[i]);i+=1
                rows=[[v.strip() for v in re.split(r'(?<!\\)\|',line.strip().strip('|'))] for line in values]
                width=max(map(len,rows));tables.append([row+['']*(width-len(row)) for row in rows])
            else:i+=1
    return tables

def csv_bytes(rows):
    stream=io.StringIO(newline='');writer=csv.writer(stream)
    for row in rows:
        # Preserve text identifiers and block spreadsheet formula injection.
        writer.writerow(["'"+str(value) if str(value).lstrip().startswith(('=','+','-','@','\t','\r')) else str(value) for value in row])
    return ('\ufeff'+stream.getvalue()).encode('utf8')
