"""Read-only display-text audit for UTF-8 misinterpreted as Windows-1252/Latin-1."""
import argparse
import json
import re
from work_api import ROOT, sql

parser = argparse.ArgumentParser()
parser.add_argument('--output', default='.runtime/encoding-audit.json')
args = parser.parse_args()

def repair_candidate(value):
    def decode(match):
        text = match.group(0)
        try:
            raw = bytes(ord(c) if ord(c) <= 255 else c.encode('cp1252')[0] for c in text)
            decoded = raw.decode('utf8')
            return decoded if any(0x3400 <= ord(c) <= 0x9FFF for c in decoded) else text
        except (UnicodeError, ValueError):
            return text
    extras = [338,339,352,353,376,381,382,402,710,732,8211,8212,8216,8217,8218,8220,8221,8222,8224,8225,8226,8230,8240,8249,8250,8364,8482]
    pattern = '[' + chr(128) + '-' + chr(255) + ''.join(chr(n) for n in extras) + ']+'
    return re.sub(pattern, decode, value)

columns_to_read = {'name','nickname','label','remark','description','introduction','title','category','contact_name','dict_type','config_key'}
excluded = re.compile(r'(log|message|history|record|token|client|mail|sms|codegen|job|file|notify|event)$')
metadata = sql("SELECT TABLE_NAME,COLUMN_NAME,DATA_TYPE,COLUMN_KEY FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME,ORDINAL_POSITION")
tables, primaries = {}, {}
for line in metadata.splitlines():
    table, column, datatype, key = line.split(chr(9))
    if not table.startswith(('system_', 'infra_', 'ai1_', 'iot_', 'crm_', 'erp_', 'bpm_', 'work_')) or excluded.search(table):
        continue
    if key == 'PRI':
        primaries.setdefault(table,column)
    if column in columns_to_read and datatype in {'varchar','text','mediumtext','longtext'}:
        tables.setdefault(table, []).append(column)
ident = lambda name: chr(96)+name+chr(96)
queries=[]
for table, columns in tables.items():
    if table not in primaries:
        continue
    members=','.join("'"+c+"',"+ident(c) for c in columns)
    queries.append("SELECT HEX(JSON_OBJECT('table','"+table+"','rowId',"+ident(primaries[table])+','+members+')) FROM '+ident(table))
findings, cells = [], 0
for raw in sql(' UNION ALL '.join(queries)).splitlines():
    row=json.loads(bytes.fromhex(raw))
    for column,value in row.items():
        if column in {'table','rowId'} or not isinstance(value,str):
            continue
        cells+=1
        replacement=repair_candidate(value)
        if replacement!=value or chr(65533) in value or '锟斤拷' in value:
            findings.append({'table':row['table'],'primaryKey':primaries[row['table']],'id':row['rowId'],'column':column,'before':value,'after':replacement,'repairable':replacement!=value})
sources=[]
for directory in [ROOT/'branding/presets', ROOT/'deploy/demo', ROOT/'scripts', ROOT/'app/yudao-ui-admin-vue3/src', ROOT/'app/yudao-ui-admin-uniapp/work-src']:
    if not directory.exists():
        continue
    for path in directory.rglob('*'):
        if not path.is_file() or path.suffix not in {'.vue','.ts','.js','.md','.json','.sql','.ps1','.py','.java'} or path.name=='audit-encoding.py':
            continue
        if path.name=='china.json' and 'assets' in path.parts and 'map' in path.parts:
            # ECharts UTF8-encoded polygon coordinates intentionally contain these codepoints.
            continue
        for index,line in enumerate(path.read_text('utf8').splitlines(),1):
            if repair_candidate(line)!=line:
                sources.append({'path':str(path.relative_to(ROOT)),'line':index})
report={'tables':len(tables),'displayCells':cells,'databaseFindings':findings,'sourceFindings':sources}
target=ROOT/args.output
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
