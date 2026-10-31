"""Produce deterministic, fictional demonstration records authored for Work工作台."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
statements = ["-- Work工作台：自主编写的虚构演示数据；不含厂商 SQL 附件或真实客户数据。", "SET NAMES utf8mb4;", "START TRANSACTION;"]


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def insert(table, **row):
    row.update(tenant_id=1, creator="1", updater="1")
    statements.append(f"INSERT INTO `{table}` (" + ",".join(f"`{k}`" for k in row) + ") VALUES (" +
                      ",".join(literal(v) for v in row.values()) + ") ON DUPLICATE KEY UPDATE id=id;")


insert("crm_business_status_type", id=10001, name="企业通信业务", dept_ids="")
for i, (name, percent) in enumerate([("需求确认", 20), ("方案沟通", 40), ("商务报价", 65), ("合同洽谈", 85)]):
    insert("crm_business_status", id=10001+i, type_id=10001, name=name, percent=percent, sort=i+1)
insert("crm_customer_pool_config", id=10001, enabled=0, contact_expire_days=30, deal_expire_days=90, notify_enabled=0, notify_days=7)
insert("crm_contract_config", id=10001, notify_enabled=0, notify_days=30)
insert("crm_product_category", id=10001, name="企业通信套餐", parent_id=0)
insert("erp_product_category", id=10001, name="企业通信套餐", code="TELECOM", parent_id=0, sort=1, status=0)
insert("erp_product_unit", id=10001, name="套", status=0)
insert("erp_warehouse", id=10001, name="演示服务交付中心", address="虚构演示区域", sort=1, status=0, default_status=1)
insert("erp_account", id=10001, name="演示结算账户", no="DEMO-ACCOUNT-001", status=0, sort=1, default_status=1, remark="虚构账户，不具备支付能力")

products = [("企业千兆专线", 36000), ("园区物联网连接套餐", 12000), ("云办公协同服务", 18000),
            ("视频会议云服务", 9000), ("企业安全组网", 48000), ("5G 智慧园区专网", 96000)]
for i, (name, price) in enumerate(products):
    pid = 10001+i
    insert("crm_product", id=pid, name=name, no=f"WORK-P{i+1:03}", unit=1, price=price,
           status=1, category_id=10001, description="虚构演示套餐，不代表实际资费", owner_user_id=1)
    insert("erp_product", id=pid, name=name, bar_code=f"WORK-P{i+1:03}", category_id=10001,
           unit_id=10001, status=0, standard="年度服务", sale_price=price, purchase_price=price*0.6,
           min_price=price*0.8, remark="虚构演示产品")
    insert("work_product_link", id=pid, crm_product_id=pid, erp_product_id=pid)
    insert("crm_permission", id=11001+i, biz_type=6, biz_id=pid, user_id=1, level=1)

customers = [("晨星科技（演示）",110101,"华北"), ("青禾制造（演示）",310101,"华东"),
             ("远川物流（演示）",440106,"华南"), ("云岚文旅（演示）",510104,"西南"),
             ("知行教育（演示）",420106,"华中"), ("启明园区（演示）",320102,"华东")]
for i, (name, area, region) in enumerate(customers):
    cid=10001+i
    insert("crm_customer", id=cid, name=name, owner_user_id=1, area_id=area, industry_id=(i%6)+1,
           level=(i%3)+1, source=1, remark=f"虚构演示客户；区域：{region}", email=f"demo{i+1}@example.invalid",
           detail_address=f"{region}虚构演示园区", follow_up_status=1)
    insert("erp_customer", id=cid, name=name, contact=f"演示联系人{i+1}", status=0, sort=i+1,
           email=f"demo{i+1}@example.invalid", remark=f"虚构演示客户；区域：{region}")
    insert("work_customer_link", id=cid, crm_customer_id=cid, erp_customer_id=cid)
    insert("crm_contact", id=cid, name=f"演示联系人{i+1}", customer_id=cid, owner_user_id=1,
           email=f"contact{i+1}@example.invalid", post="业务负责人", master=1, sex=0, parent_id=0)
    insert("crm_permission", id=12001+i, biz_type=2, biz_id=cid, user_id=1, level=1)
    insert("crm_permission", id=13001+i, biz_type=3, biz_id=cid, user_id=1, level=1)
    pid=10001+i
    price=products[i][1]
    insert("crm_business", id=cid, name=f"{name} - {products[i][0]}", customer_id=cid, owner_user_id=1,
           status_type_id=10001, status_id=10001+i%4, end_status=None, discount_percent=0,
           total_product_price=price, total_price=price, follow_up_status=1, remark="虚构演示商机")
    insert("crm_business_product", id=cid, business_id=cid, product_id=pid,
           product_price=price, business_price=price, count=1, total_price=price)
    insert("crm_permission", id=14001+i, biz_type=4, biz_id=cid, user_id=1, level=1)
    insert("crm_follow_up_record", id=cid, biz_type=2, biz_id=cid, type=1,
           content="已完成需求沟通，客户关注服务覆盖与交付周期。此记录为虚构演示。", business_ids=str(cid),
           contact_ids=str(cid), pic_urls="", file_urls="")

for i in range(8):
    pid=10001+i%6
    price=products[i%6][1]
    insert("erp_sale_order", id=10001+i, no=f"WORK-DEMO-{i+1:04}", customer_id=10001+i%6, account_id=10001,
           sale_user_id=1, total_count=1, total_price=price, total_product_price=price, total_tax_price=0,
           discount_percent=0, discount_price=0, deposit_price=0, out_count=0, return_count=0,
           status=20 if i<5 else 10, remark="虚构演示订单")
    insert("erp_sale_order_items", id=10001+i, order_id=10001+i, product_id=pid, product_unit_id=10001,
           product_price=price, count=1, total_price=price, tax_percent=0, tax_price=0)

# Dates are relative only at first seed, so demos remain useful without rewriting future real records.
statements += [
    "UPDATE crm_customer SET owner_time=NOW(), contact_last_time=DATE_SUB(NOW(),INTERVAL 1 DAY), contact_next_time=DATE_ADD(NOW(),INTERVAL 2 DAY) WHERE id BETWEEN 10001 AND 10006 AND owner_time IS NULL;",
    "UPDATE crm_business SET deal_time=DATE_ADD(NOW(),INTERVAL 15 DAY), contact_next_time=DATE_ADD(NOW(),INTERVAL 2 DAY) WHERE id BETWEEN 10001 AND 10006 AND deal_time IS NULL;",
    "UPDATE crm_follow_up_record SET next_time=DATE_ADD(NOW(),INTERVAL 2 DAY) WHERE id BETWEEN 10001 AND 10006 AND next_time IS NULL;",
    "UPDATE erp_sale_order SET order_time=DATE_SUB(NOW(),INTERVAL MOD(id,20) DAY) WHERE id BETWEEN 10001 AND 10008 AND order_time IS NULL;",
    "COMMIT;",
]
output=ROOT/"deploy/mysql/20-demo-data.sql"
output.write_text("\n".join(statements)+"\n", encoding="utf-8")
print(f"Wrote {output.relative_to(ROOT)}")
