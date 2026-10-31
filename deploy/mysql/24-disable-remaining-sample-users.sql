-- Remaining account IDs found in the pinned public seed; project-created accounts are untouched.
UPDATE system_users SET status=1 WHERE tenant_id=1 AND id IN (139,141,142,143,144,240);
