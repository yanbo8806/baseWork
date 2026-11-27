"""Probe enabled native module reads; never fill empty data with fabricated API results."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf-8')
api = Api()
paths = [
    '/oa/meeting-room/page', '/oa/announcement/published-page', '/oa/task/published-page', '/oa/vehicle/page',
    '/pms/pm/project/page', '/pms/pm/project-template/page',
    '/hrm/employee/page', '/hrm/recruit/post/page',
    '/fms/config/account-set/list', '/fms/config/currency/list?accountSetId=1',
    '/wms/warehouse/page', '/wms/item/page', '/wms/receipt-order/page', '/wms/home-statistics/inventory-summary',
    '/mes/md/item/page', '/mes/pro/work-order/page', '/mes/dv/machinery/page',
    '/product/spu/page', '/product/category/list', '/product/brand/page', '/trade/order/page',
    '/member/user/page', '/member/config/get', '/pay/app/page', '/pay/order/page', '/mp/account/page',
    '/im/manager/group/page', '/im/manager/message/private/page', '/im/manager/channel/page',
    '/ai/workflow/page', '/ai/image/my-page', '/ai/model/simple-list?type=1', '/ai/api-key/page',
    '/report/go-view/project/my-page', '/work/modules/current', '/work/modules/catalog'
]
def probe(path):
    url = path + ('?pageNo=1&pageSize=5' if path.endswith(('/page','-page')) else '')
    try:
        result = api(url, raw=True, timeout=30)
        data = result.get('data')
        out = {'path': path, 'ok': result.get('code') == 0, 'code': result.get('code')}
        if not out['ok']: out['message'] = str(result.get('msg'))[:220]
        elif isinstance(data,dict): out['count'] = data.get('total')
        elif isinstance(data,list): out['count'] = len(data)
    except Exception as error: out={'path':path,'ok':False,'error':str(error)[:200]}
    print(json.dumps(out,ensure_ascii=False),flush=True)
    return out
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(probe,paths))
(ROOT/'.runtime/expanded-api-audit.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
print('Read probes:',len(results),'passed:',sum(x['ok'] for x in results))
