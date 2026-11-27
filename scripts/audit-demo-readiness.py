"""Read-only demo inventory. Logs in locally, probes GET APIs, and saves no credentials."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
import json
import sys
from urllib.parse import urlencode
import xml.etree.ElementTree as ET
from work_api import Api, ROOT

sys.stdout.reconfigure(encoding='utf-8')
api = Api()
observed = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
endpoints = [
    ('经营工作台', '/work/dashboard'),
    ('客户', '/crm/customer/page'), ('线索', '/crm/clue/page'), ('联系人', '/crm/contact/page'),
    ('商机', '/crm/business/page'), ('合同', '/crm/contract/page'),
    ('回款', '/crm/receivable/page'), ('回款计划', '/crm/receivable-plan/page'),
    ('业绩目标', '/crm/performance-config/page'),
    ('ERP产品', '/erp/product/page'), ('供应商', '/erp/supplier/page'),
    ('销售订单', '/erp/sale-order/page'), ('采购订单', '/erp/purchase-order/page'),
    ('采购入库', '/erp/purchase-in/page'), ('采购退货', '/erp/purchase-return/page'),
    ('销售出库', '/erp/sale-out/page'), ('销售退货', '/erp/sale-return/page'),
    ('其它入库', '/erp/stock-in/page'), ('库存', '/erp/stock/page'),
    ('库存明细', '/erp/stock-record/page'), ('其它出库', '/erp/stock-out/page'),
    ('调拨', '/erp/stock-move/page'), ('盘点', '/erp/stock-check/page'),
    ('付款单', '/erp/finance-payment/page'), ('收款单', '/erp/finance-receipt/page'),
    ('销售统计', '/erp/sale-statistics/summary'), ('采购统计', '/erp/purchase-statistics/summary'),
    ('流程模型', '/bpm/model/list'), ('流程表单', '/bpm/form/simple-list'),
    ('审批待办', '/bpm/task/todo-page'), ('已办任务', '/bpm/task/done-page'),
    ('通知公告', '/system/notice/page'), ('站内信模板', '/system/notify-template/page'),
    ('站内信记录', '/system/notify-message/page'), ('角色', '/system/role/page'),
    ('租户套餐', '/system/tenant-package/page'), ('租户', '/system/tenant/page'),
    ('部门', '/system/dept/simple-list'), ('岗位', '/system/post/simple-list'),
    ('操作日志', '/system/operate-log/page'), ('登录日志', '/system/login-log/page'),
    ('配置管理', '/infra/config/page'), ('定时任务', '/infra/job/page'),
    ('文件列表', '/infra/file/page'), ('代码生成', '/infra/codegen/table/page'),
    ('接口访问日志', '/infra/api-access-log/page'), ('错误日志', '/infra/api-error-log/page'),
    ('Redis监控', '/infra/redis/get-monitor-info'),
    ('AI专家', '/ai1/agent/simple-list?status=0'), ('知识库', '/ai1/knowledge/page'),
    ('技能', '/ai1/skill/page'), ('长期记忆', '/ai1/memory/page'),
    ('外部工具配置', '/work/integrations'), ('研发任务', '/work/harness/tasks'),
    ('研发执行服务', '/work/harness/status'), ('设备概览', '/work/native-iot/overview'),
    ('联动规则', '/iot/scene-rule/page'), ('告警配置', '/iot/alert-config/page'),
    ('告警记录', '/iot/alert-record/page'), ('数据流转', '/iot/data-rule/page'),
    ('OTA固件', '/iot/ota/firmware/page'), ('视频事件', '/work/video/demo_gate/events'),
]


def summarize(name, data):
    if isinstance(data, list):
        result = {'count': len(data)}
    elif isinstance(data, dict) and isinstance(data.get('list'), list):
        result = {'count': data.get('total', len(data['list']))}
    elif isinstance(data, dict):
        result = {'fields': list(data.keys())}
    else:
        result = {'available': data is not None}
    if name == '经营工作台':
        result = {k: data.get(k) for k in ['customers', 'opportunities', 'orders', 'orderAmount', 'approvedAmount', 'scope']}
    if name == 'AI专家':
        result['names'] = [d.get('name') for d in data]
    if name == '流程模型':
        result['models'] = [{k: d.get(k) for k in ['id', 'key', 'name', 'type', 'formId']} | {'deployed': bool(d.get('processDefinition'))} for d in data]
    if name == '外部工具配置':
        result['integrations'] = [{k: d.get(k) for k in ['code', 'name', 'configured', 'enabled', 'requiresKey']} for d in data]
    if name == '研发任务':
        result['tasks'] = [{k: d.get(k) for k in ['id', 'title', 'status', 'scenarioId']} for d in data[:5]]
    if name == '研发执行服务':
        result = {k: data.get(k) for k in ['ready', 'engine', 'version', 'active', 'message']}
    if name == '设备概览':
        result = {'devices': len(data.get('devices', [])), 'products': len(data.get('products', [])),
                  'devicesWithProperties': sum(bool(d.get('properties')) for d in data.get('devices', [])),
                  'deviceIds': [d['id'] for d in data.get('devices', [])[:3]]}
    if name in ['采购统计', '销售统计']:
        result = data
    return result


def probe(pair):
    name, path = pair
    if path.endswith(('/page', '-page')):
        path += '?pageNo=1&pageSize=5'
    try:
        response = api(path, raw=True, timeout=25)
        result = {'name': name, 'path': path, 'ok': response.get('code') == 0, 'code': response.get('code')}
        if result['ok']:
            result['summary'] = summarize(name, response.get('data'))
        else:
            result['message'] = str(response.get('msg', ''))[:200]
    except Exception as error:
        result = {'name': name, 'path': path, 'ok': False, 'message': type(error).__name__ + ': ' + str(error)[:160]}
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


with ThreadPoolExecutor(max_workers=4) as workers:
    results = list(workers.map(probe, endpoints))

funnel_query = urlencode({'deptId': 100, 'interval': 2, 'times[0]': '2026-01-01 00:00:00', 'times[1]': '2026-12-31 23:59:59'})
results.append(probe(('销售漏斗全年', '/crm/statistics-funnel/get-funnel-summary?' + funnel_query)))
results.append(probe(('知识检索', '/ai1/knowledge/search?' + urlencode({'id': 1, 'query': '报销时限与附件'}))))

ns = {'m': 'http://maven.apache.org/POM/4.0.0'}
pom = ET.parse(ROOT / 'app/yudao/yudao-server/pom.xml')
active = [e.text for e in pom.findall('./m:dependencies/m:dependency/m:artifactId', ns) if e.text.startswith('yudao-module-')]
menu_data = api('/system/menu/list')
menus = [{k: row.get(k) for k in ['id', 'parentId', 'name', 'path', 'component', 'visible', 'status', 'type']} for row in menu_data if row['type'] != 3]
by_id = {row['id']: row for row in menus}


def route(row):
    path = row['path'] or ''
    if path.startswith('/'):
        return path
    parent = by_id.get(row['parentId'])
    return (route(parent).rstrip('/') if parent else '') + '/' + path


for row in menus:
    row['route'] = route(row)
output = {'checkedAt': observed, 'method': 'GET API probes and source/module/menu inventory; no business writes, no provider secrets saved',
          'activeModules': active, 'checks': results, 'menus': menus}
target = ROOT / '.runtime/demo-readiness-audit.json'
target.write_text(json.dumps(output, ensure_ascii=False, indent=2), 'utf8')
print('Recorded', len(results), 'probes;', sum(r['ok'] for r in results), 'available; evidence:', target)
