"""Private, tenant/user-scoped async adapter around the upstream Xiaomi OCR MCP tools."""
import base64
import hashlib
import hmac
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated

import httpx
from fastapi import FastAPI, Depends, Header, HTTPException, Request
from fastapi.responses import Response
from domain import validate_upload,html_tables,csv_bytes

STATE=Path(os.environ.get('WORK_OCR_STATE','/state'));STATE.mkdir(parents=True,exist_ok=True)
TOKEN=os.environ.get('WORK_OCR_TOKEN','')
MODEL=os.environ.get('XIAOMI_OCR_MODEL','longwayxu/xiaomi-ocr-0:bf16')
MODEL_URL=os.environ.get('XIAOMI_OCR_LOCAL_URL','http://127.0.0.1:11434/v1')
POOL=ThreadPoolExecutor(max_workers=1);LOCK=threading.Lock();ACTIVE={}
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)

def db():
    conn=sqlite3.connect(STATE/'jobs.sqlite',timeout=15);conn.row_factory=sqlite3.Row;return conn
with db() as c:
    c.execute('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,tenant TEXT NOT NULL,user TEXT NOT NULL,request_key TEXT NOT NULL,status TEXT NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,request TEXT NOT NULL,result TEXT,error TEXT,UNIQUE(tenant,user,request_key))')
    c.execute("UPDATE jobs SET status='failed',error='服务重启，任务已中止；请重新提交。' WHERE status IN ('queued','running')")

def auth(authorization:Annotated[str|None,Header()]=None,x_work_tenant:Annotated[str|None,Header()]=None,x_work_user:Annotated[str|None,Header()]=None):
    if not TOKEN or not hmac.compare_digest(authorization or '','Bearer '+TOKEN):raise HTTPException(401,'执行服务未授权')
    if not re.fullmatch(r'[1-9][0-9]{0,17}',x_work_tenant or '') or not re.fullmatch(r'[1-9][0-9]{0,17}',x_work_user or ''):raise HTTPException(400,'缺少企业和用户身份')
    return x_work_tenant,x_work_user

def row_for(id,owner):
    with db() as c: row=c.execute('SELECT * FROM jobs WHERE id=? AND tenant=? AND user=?',(id,*owner)).fetchone()
    if not row:raise HTTPException(404,'任务不存在或没有访问权限')
    return row

def public(row,detail=False):
    request=json.loads(row['request']);out={k:row[k] for k in ['id','status','created','updated','error']}
    out.update({k:request[k] for k in ['name','task','mode','maxPages']});out['model']=MODEL
    if detail and row['result']:out['result']=json.loads(row['result'])
    return out

def update(id,**fields):
    with db() as c:c.execute('UPDATE jobs SET '+','.join(k+'=?' for k in fields)+',updated=? WHERE id=?',(*fields.values(),time.time(),id))

def execute(id):
    with db() as c:row=c.execute('SELECT * FROM jobs WHERE id=?',(id,)).fetchone()
    if not row or row['status']!='queued':return
    request=json.loads(row['request']);start=time.monotonic()
    with db() as c:
        transitioned=c.execute("UPDATE jobs SET status='running',error=NULL,updated=? WHERE id=? AND status='queued'",(time.time(),id)).rowcount
    if not transitioned:return
    try:
        with LOCK:
            with db() as c:current=c.execute('SELECT status FROM jobs WHERE id=?',(id,)).fetchone()[0]
            if current!='running':return
            proc=subprocess.Popen([sys.executable,str(Path(__file__).with_name('mcp_job.py'))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8')
            ACTIVE[id]=proc
        try:stdout,stderr=proc.communicate(json.dumps(request,ensure_ascii=False),timeout=600)
        except subprocess.TimeoutExpired:
            proc.kill();proc.communicate();raise RuntimeError('本次识别超过10分钟，请减少页数或使用更清晰的单页图片。')
        with db() as c:status=c.execute('SELECT status FROM jobs WHERE id=?',(id,)).fetchone()[0]
        if status=='cancelled':return
        if proc.returncode:
            message=(stderr.strip().splitlines() or ['模型执行失败'])[-1]
            raise RuntimeError(message[:700])
        result_lines=[line[16:] for line in stdout.splitlines() if line.startswith('WORK_OCR_RESULT ')]
        # Prefix is 16 ASCII characters; output is single-line JSON.
        if not result_lines:raise RuntimeError('模型未返回识别结果')
        result=json.loads(result_lines[-1]);markdown=result.get('markdown','')
        if not markdown and result.get('json') is not None:markdown=json.dumps(result['json'],ensure_ascii=False,indent=2)
        if not markdown:markdown=result.get('answer') or result.get('raw') or ''
        if not markdown.strip():raise RuntimeError('未识别到可用内容，请检查图片清晰度')
        result['markdown']=markdown;result['tables']=html_tables(markdown);result['durationSeconds']=round(time.monotonic()-start,2)
        warnings=[]
        if result.get('warning'):warnings.append(result['warning'])
        if request['task']=='table' and not result['tables']:warnings.append('模型没有返回可识别的表格结构，未生成空表格或补造数据。')
        if result.get('mode')=='page_fallback':warnings.append('未检测到有效版面区域，官方流程已降为整页模式。')
        warnings.append('OCR识别可能有误，金额、日期、合并单元格和公式请对照原图复核。')
        result['warnings']=warnings;result['sourceName']=request['name']
        with db() as c:c.execute("UPDATE jobs SET status='completed',result=?,error=NULL,updated=? WHERE id=? AND status='running'",(json.dumps(result,ensure_ascii=False),time.time(),id))
        (STATE/'verified.json').write_text(json.dumps({'model':MODEL,'mode':result.get('mode',request['task']),'at':time.time()}),'utf8')
    except Exception as e:
        with db() as c:status=c.execute('SELECT status FROM jobs WHERE id=?',(id,)).fetchone()[0]
        if status!='cancelled':
            with db() as c:c.execute("UPDATE jobs SET status='failed',error=?,updated=? WHERE id=? AND status='running'",(str(e)[:700],time.time(),id))
    finally:
        with LOCK:ACTIVE.pop(id,None)

@app.get('/health')
def health():return {'status':'UP'}

@app.get('/status')
def status(owner=Depends(auth)):
    try:
        models=httpx.get(MODEL_URL+'/models',timeout=5).json().get('data',[])
        loaded=any(x.get('id')==MODEL for x in models)
    except Exception:loaded=False
    layout=Path(os.environ.get('XIAOMI_OCR_LAYOUT_MODEL_DIR','/cache/PP-DocLayoutV3'))
    region=all((layout/f).is_file() for f in ['inference.json','inference.pdiparams','inference.yml'])
    return {'available':loaded,'regionAvailable':region,'verified':(STATE/'verified.json').exists(),'model':MODEL,'engine':'Ollama BF16 · CPU',
            'maxFileMb':16,'maxPdfPages':5,'message':'本地模型已安装；CPU识别较慢，任务在后台执行。' if loaded else 'OCR模型尚未下载完成，请先初始化模型。',
            'accuracyNote':'官方实验性Ollama后端；不保证与HF基线一致，公式/金额需人工复核。'}

@app.post('/jobs')
async def create(request:Request,owner=Depends(auth)):
    body=bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body)>24*1024*1024:raise HTTPException(413,'文件过大')
    try:raw,config=validate_upload(json.loads(body))
    except (ValueError,TypeError) as e:raise HTTPException(400,str(e))
    config['sha256']=hashlib.sha256(raw).hexdigest()
    if config['mode']=='region' and config['task'] in {'document','table'} and not status(owner)['regionAvailable']:raise HTTPException(409,'版面模型尚未就绪，请先下载PP-DocLayoutV3或明确选择整页模式。')
    if not status(owner)['available']:raise HTTPException(503,'本地OCR模型尚未就绪')
    with LOCK:
        with db() as c:
            existing=c.execute('SELECT * FROM jobs WHERE tenant=? AND user=? AND request_key=?',(*owner,config['requestKey'])).fetchone()
            if existing:
                old=json.loads(existing['request'])
                if any(old.get(k)!=config.get(k) for k in ['sha256','task','mode','maxPages','fields','question']):raise HTTPException(409,'同一请求编号不能提交不同资料或参数')
                return public(existing)
            owned=c.execute('SELECT COUNT(*) FROM jobs WHERE tenant=? AND user=?',owner).fetchone()[0]
            if owned>=200:raise HTTPException(429,'当前账号已保存200个识别任务，请联系管理员归档后继续')
            active=c.execute("SELECT COUNT(*) FROM jobs WHERE status IN ('queued','running')").fetchone()[0]
            if active>=8:raise HTTPException(429,'当前队列已满，请稍后提交')
            id=str(uuid.uuid4());folder=STATE/'files'/owner[0]/owner[1]/id;folder.mkdir(parents=True)
            path=folder/('input'+config['suffix']);path.write_bytes(raw);config['path']=str(path)
            now=time.time();c.execute('INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?,?)',(id,*owner,config['requestKey'],'queued',now,now,json.dumps(config,ensure_ascii=False),None,None))
        POOL.submit(execute,id)
    return public(row_for(id,owner))

@app.get('/jobs')
def jobs(owner=Depends(auth)):
    with db() as c:rows=c.execute('SELECT * FROM jobs WHERE tenant=? AND user=? ORDER BY created DESC LIMIT 100',owner).fetchall()
    return [public(row) for row in rows]

@app.get('/jobs/{id}')
def get_job(id:str,owner=Depends(auth)):return public(row_for(id,owner),True)

@app.get('/jobs/{id}/source')
def source(id:str,owner=Depends(auth)):
    config=json.loads(row_for(id,owner)['request'])
    return Response(Path(config['path']).read_bytes(),media_type='application/octet-stream',headers={'Cache-Control':'no-store'})

@app.post('/jobs/{id}/cancel')
def cancel(id:str,owner=Depends(auth)):
    row=row_for(id,owner)
    if row['status'] not in {'queued','running'}:return public(row)
    with db() as c:c.execute("UPDATE jobs SET status='cancelled',error='用户已取消任务',updated=? WHERE id=? AND status IN ('queued','running')",(time.time(),id))
    with LOCK:
        proc=ACTIVE.get(id)
        if proc:proc.kill()
    return public(row_for(id,owner))

@app.get('/jobs/{id}/download/{format}')
def download(id:str,format:str,owner=Depends(auth)):
    row=row_for(id,owner)
    if row['status']!='completed':raise HTTPException(409,'识别尚未完成')
    result=json.loads(row['result'])
    if format=='md':return Response(result['markdown'].encode('utf8'),media_type='text/markdown; charset=utf-8')
    if format=='json':return Response(json.dumps(result.get('json',result),ensure_ascii=False,indent=2).encode('utf8'),media_type='application/json')
    if format=='csv':
        if not result['tables']:raise HTTPException(409,'本次识别没有表格')
        if len(result['tables'])!=1:raise HTTPException(409,'识别到多张表格，请下载表格ZIP以保留全部内容')
        return Response(csv_bytes(result['tables'][0]),media_type='text/csv; charset=utf-8')
    if format=='zip':
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('document.md',result['markdown'])
            for i,table in enumerate(result['tables'],1):archive.writestr(f'table-{i}.csv',csv_bytes(table))
            archive.writestr('source.json',json.dumps({'source':result['sourceName'],'model':MODEL,'warnings':result['warnings']},ensure_ascii=False,indent=2))
        return Response(stream.getvalue(),media_type='application/zip')
    raise HTTPException(400,'不支持的导出格式')

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='0.0.0.0',port=8012,access_log=False)
