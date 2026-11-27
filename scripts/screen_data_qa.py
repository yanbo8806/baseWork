"""Read-only snapshots of screen datasets, used before/after an additive migration."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'saas': 'work-workbench-mysql-1', 'standalone': 'work-private-d7fff0a5dbd8-mysql-1'}

def sql(target, statement):
    result = subprocess.run(['docker', 'exec', '-i', TARGETS[target], 'sh', '-c',
        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -r -uroot "$MYSQL_DATABASE"'],
        input=statement.encode('utf8'), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
    if result.returncode: raise RuntimeError('Database check failed for ' + target)
    return result.stdout.decode('utf8')

def rows(target, table, columns, where='', order=''):
    fields = ','.join("'"+column+"',"+column for column in columns)
    result = sql(target, 'SELECT HEX(JSON_OBJECT('+fields+')) FROM '+table+where+order)
    return [json.loads(bytes.fromhex(line).decode('utf8')) for line in result.splitlines()]

def quote(value):
    return "'" + str(value).replace('\\', '\\\\').replace("'", "''") + "'"

def instances(target):
    result = rows(target, 'work_screen_instance', ['id','tenant_id','owner_user_id','product','name','data_kind','lifecycle','payload','revision','created_at','updated_at'], order=' ORDER BY id')
    for row in result:
        if isinstance(row['payload'], str): row['payload'] = json.loads(row['payload'])
    return result

def relational(target, row):
    where = ' WHERE tenant_id='+str(row['tenant_id'])+' AND product='+quote(row['product'])+' AND instance_id='+quote(row['id'])
    meta = rows(target, 'work_screen_dataset', ['schema_code','title','subtitle','data_label','data_updated_at'], where)[0]
    metrics = rows(target, 'work_screen_metric', ['metric_key','numeric_value'], where)
    points = rows(target, 'work_screen_chart_point', ['chart_key','point_label','numeric_value'], where, ' ORDER BY chart_key,sort_order')
    labels = rows(target, 'work_screen_list_item', ['item_text'], where+" AND list_key='vipCustomers'", ' ORDER BY sort_order')
    return {'schema':meta['schema_code'], 'meta':{'title':meta['title'],'subtitle':meta['subtitle'],'dataLabel':meta['data_label'],'updatedAt':meta['data_updated_at']},
            'metrics':{item['metric_key']:item['numeric_value'] for item in metrics},
            'qualityTrend':[{'date':item['point_label'],'value':item['numeric_value']} for item in points if item['chart_key']=='qualityTrend'],
            'issues':[{'name':item['point_label'],'value':item['numeric_value']} for item in points if item['chart_key']=='issues'],
            'vipCustomers':[item['item_text'] for item in labels]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', choices=TARGETS, required=True)
    parser.add_argument('--phase', choices=['before','after'], required=True)
    args = parser.parse_args()
    folder = ROOT/'.runtime/screen-data'; folder.mkdir(parents=True, exist_ok=True)
    baseline = folder/(args.target+'-before.json')
    current = instances(args.target)
    members = rows(args.target, 'work_screen_member', ['tenant_id','instance_id','user_id','access_role','created_at'], order=' ORDER BY tenant_id,instance_id,user_id')
    if args.phase == 'before':
        if baseline.exists(): raise RuntimeError('Baseline already exists; preserve the original migration evidence')
        baseline.write_text(json.dumps({'instances':current,'members':members}, ensure_ascii=False, indent=2), 'utf8')
        print(args.target + ': captured ' + str(len(current)) + ' instances and member grants without changes')
    else:
        saved = json.loads(baseline.read_text('utf8'))
        by_id = {row['id']:row for row in current}
        for row in saved['instances']:
            assert by_id.get(row['id']) == row, 'Pre-existing instance was modified: '+row['id']
        assert members == saved['members'], 'Member grants changed'
        for row in current:
            if row['product']=='telecom-v1': assert relational(args.target, row)==row['payload'], 'Relational data differs: '+row['id']
        evidence = {'originalInstancesPreserved':len(saved['instances']),'membersPreserved':True,'relationalInstancesVerified':len(current)}
        (folder/(args.target+'-database-verification.json')).write_text(json.dumps(evidence, indent=2), 'utf8')
        print(args.target + ': ' + json.dumps(evidence))

if __name__ == '__main__': main()
