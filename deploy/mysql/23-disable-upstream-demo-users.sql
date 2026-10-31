-- Applied once before project accounts are created. Keep the records for reference.
UPDATE system_users SET status=1 WHERE tenant_id=1 AND id IN (100,103,104,107,108,109,110,111,112,113,114,115,116,117,118,119,120);
