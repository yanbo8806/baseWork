-- Personal conversations belong to the user entry, not the administrator session catalogue.
UPDATE system_menu SET parent_id=930030 WHERE permission='ai1:session:my' AND id=930233;
