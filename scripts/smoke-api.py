"""Exercise real authentication, CRM writes, order conversion, dashboard, and tenant denial."""
from pathlib import Path
import json
import urllib.request
import urllib.error
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://localhost:8080/admin-api"
session = json.loads((ROOT / ".runtime/work-session.json").read_text("utf-8-sig"))
HEADERS = {"Content-Type": "application/json", "tenant-id": "1", "Authorization": "Bearer " + session["accessToken"]}
results = []


def api(path, data=None, method=None, headers=None, success=True):
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(BASE+path, data=body, headers=headers or HEADERS, method=method)
    try:
        response = urllib.request.urlopen(request, timeout=45)
    except urllib.error.HTTPError as e:
        response = e
    result = json.load(response)
    if success and result.get("code") != 0:
        raise AssertionError(f"{path}: {result.get('code')} {result.get('msg')}")
    return result.get("data") if success else result


def check(name, condition=True):
    if not condition:
        raise AssertionError(name)
    results.append({"check": name, "result": "passed"})
    print("PASS", name, flush=True)


check("database health", api("/work/health") == "UP")
before = api("/work/dashboard")
for path in ["/crm/customer/page?pageNo=1&pageSize=10&sceneType=1", "/crm/contact/page?pageNo=1&pageSize=10&sceneType=1",
             "/crm/business/page?pageNo=1&pageSize=10&sceneType=1", "/crm/product/page?pageNo=1&pageSize=10",
             "/erp/sale-order/page?pageNo=1&pageSize=10", "/erp/product/page?pageNo=1&pageSize=10",
             "/bpm/category/page?pageNo=1&pageSize=10", "/bpm/model/list"]:
    api(path)
    check("native list " + path.split("?")[0])

stamp = time.strftime("%H%M%S")
customer_id = api("/crm/customer/create", {"name":f"联调企业-{stamp}（演示）", "ownerUserId":1, "level":1,
                  "source":1, "industryId":1, "email":"smoke@example.invalid", "remark":"自动验收虚构客户"})
check("create customer persisted", api(f"/crm/customer/get?id={customer_id}")["name"].startswith("联调企业"))
business_id = api("/crm/business/create", {"name":f"联调专线商机-{stamp}", "customerId":customer_id, "ownerUserId":1,
                  "statusTypeId":10001, "discountPercent":0, "products":[{"productId":10001, "productPrice":36000,
                  "businessPrice":36000, "count":1}]})
check("create opportunity persisted", api(f"/crm/business/get?id={business_id}")["totalPrice"] == 36000)
api("/crm/business/update-status", {"id":business_id, "statusId":10002}, method="PUT")
check("advance opportunity stage", api(f"/crm/business/get?id={business_id}")["statusId"] == 10002)
followup = api("/crm/follow-up-record/create", {"bizType":2, "bizId":customer_id, "type":1,
               "content":"联调验收：确认通信需求，准备方案演示。", "nextTime":"2026-11-03 09:00:00",
               "businessIds":[business_id], "contactIds":[], "picUrls":[], "fileUrls":[]})
check("follow-up persisted", isinstance(followup, int))
with ThreadPoolExecutor(max_workers=2) as pool:
    ids = list(pool.map(lambda _: api(f"/work/sales/convert/{business_id}", {}, method="POST"), [1,2]))
check("concurrent conversion creates one order", ids[0] == ids[1])
order_id = ids[0]
order = api(f"/erp/sale-order/get?id={order_id}")
check("converted order matches business products and price", order["totalPrice"] == 36000 and len(order["items"]) == 1)
api(f"/erp/sale-order/update-status?id={order_id}&status=20", method="PUT")
check("approve order persisted", api(f"/erp/sale-order/get?id={order_id}")["status"] == 20)
after = api("/work/dashboard")
check("dashboard reflects database writes", after["customers"] == before["customers"]+1 and after["orders"] == before["orders"]+1
      and after["approvedAmount"] == before["approvedAmount"]+36000)
bad = api(f"/crm/customer/get?id={customer_id}", headers={**HEADERS, "tenant-id":"121"}, success=False)
check("cross-tenant token access denied", bad["code"] != 0)
bad = api("/work/dashboard", headers={"tenant-id":"1"}, success=False)
check("anonymous business access denied", bad["code"] != 0)
bad = api("/work/dashboard", headers={"tenant-id":"1", "Authorization":"Bearer test1"}, success=False)
check("development mock token denied", bad["code"] != 0)
brand = api("/work/brand/public")
presets = api("/work/brand/presets")
check("brand presets available", len(presets) >= 2)
bad = api("/work/brand", {**brand,"primaryColor":"red"}, method="PUT", success=False)
check("invalid brand rejected", bad["code"] == 400)
bad = api("/work/brand", brand, method="PUT", headers={"tenant-id":"1", "Content-Type":"application/json"}, success=False)
check("anonymous branding write denied", bad["code"] != 0)
(ROOT/".runtime/api-smoke.json").write_text(json.dumps({"results":results,"customerId":customer_id,
    "businessId":business_id,"orderId":order_id,"dashboard":after},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Completed {len(results)} API checks", flush=True)
