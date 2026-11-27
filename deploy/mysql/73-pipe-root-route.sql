SET NAMES utf8mb4;
-- Root routes must be absolute in the current Vue Router version.
UPDATE system_menu SET path='/pipe' WHERE id=972000 AND parent_id=0 AND path='pipe';
