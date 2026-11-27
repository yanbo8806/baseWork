"""Exercise saved-result XLSX export; optionally create a real merged-header OCR sample."""
import argparse
import base64
import io
import json
import sys
import time
import urllib.request
import uuid
import zipfile
import xml.etree.ElementTree as ET
from work_api import Api, ROOT

sys.stdout.reconfigure(encoding='utf8')
args = argparse.ArgumentParser(); args.add_argument('--live', action='store_true'); options = args.parse_args()
api = Api(); checks = []
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def check(name, condition):
    assert condition, name
    checks.append(name); print('PASS', name, flush=True)

def export(job, file):
    request = urllib.request.Request(api.base + '/work/ocr/jobs/' + job['id'] + '/download/xlsx', headers=api.headers)
    with urllib.request.urlopen(request, timeout=35) as response:
        data = response.read()
        check('XLSX MIME and no-store headers', response.headers.get_content_type() == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' and response.headers.get('Cache-Control') == 'no-store')
    check('XLSX is a valid ZIP container, not a renamed CSV', data.startswith(b'PK') and zipfile.is_zipfile(io.BytesIO(data)))
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        names = [s.attrib['name'] for s in workbook.findall('s:sheets/s:sheet', NS)]
        check('Table sheets plus recognition notes are present', names[0] == '表格1' and names[-1] == '识别说明')
        sheet = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
        merges = [x.attrib['ref'] for x in sheet.findall('s:mergeCells/s:mergeCell', NS)]
        check('OCR strings are never emitted as spreadsheet formulas', not sheet.findall('.//s:f', NS))
    file.write_bytes(data)
    return merges

before = api('/work/ocr/jobs')
saved = next(j for j in before if j['name'] == 'purchase-table.png' and j['status'] == 'completed')
detail_before = api('/work/ocr/jobs/' + saved['id'])
target = ROOT / '.runtime/ocr-excel-qa'; target.mkdir(exist_ok=True)
export(saved, target / 'historical-result.xlsx')
check('Historical result exports without new inference or record mutation', api('/work/ocr/jobs') == before and api('/work/ocr/jobs/' + saved['id']) == detail_before)
other = Api('demo')
check('Another user cannot export this workbook', other('/work/ocr/jobs/' + saved['id'] + '/download/xlsx', raw=True)['code'] != 0)
no_table = next((j for j in before if j['task'] == 'question' and j['status'] == 'completed'), None)
if no_table: check('No-table result does not return a fake workbook', api('/work/ocr/jobs/' + no_table['id'] + '/download/xlsx', raw=True)['code'] != 0)
output = {'checks': checks, 'historicalJobId': saved['id']}
if options.live:
    path = ROOT / 'app/yudao-ui-admin-vue3/public/ocr-samples/merged-table.png'
    data = {'name': path.name, 'content': base64.b64encode(path.read_bytes()).decode(), 'task': 'table', 'mode': 'region', 'maxPages': 1, 'fields': [], 'question': '', 'requestKey': str(uuid.uuid4())}
    job = api('/work/ocr/jobs', data); print('Started real merged-table OCR sample:', job['id'], flush=True)
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        job = api('/work/ocr/jobs/' + job['id'])
        if job['status'] == 'completed': break
        if job['status'] in ['failed', 'cancelled']: raise RuntimeError(job.get('error') or job['status'])
        time.sleep(3)
    check('Real OCR sample completed', job['status'] == 'completed')
    check('Model returned original merge markup', 'rowspan=' in job['result']['markdown'] and 'colspan=' in job['result']['markdown'])
    merges = export(job, target / 'merged-result.xlsx')
    check('Five recognized merge areas retained in exported XLSX', set(merges) == {'A1:A2','B1:C1','D1:E1','A3:A4','A5:D5'})
    output.update({'mergedJobId': job['id'], 'merges': merges, 'markdown': job['result']['markdown']})
(ROOT / '.runtime/ocr-excel-api.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), 'utf8')
