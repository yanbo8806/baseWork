-- Keep the entry label consistent with the business page; preserve customer-renamed menus.
UPDATE system_menu SET name='资料与工具'
WHERE id=972020 AND component='pipe/advanced/index' AND name='应用拓展中心';
