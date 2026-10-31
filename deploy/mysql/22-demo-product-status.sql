-- CRM uses 1=enabled, ERP uses 0=enabled, per their independently defined enums.
UPDATE crm_product SET status=1 WHERE id BETWEEN 10001 AND 10006 AND description='虚构演示套餐，不代表实际资费' AND tenant_id=1;
