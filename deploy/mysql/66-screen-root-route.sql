SET NAMES utf8mb4;
-- Top-level Vue Router paths must be absolute; preserve later administrator customization.
UPDATE system_menu SET path='/screen' WHERE id=971000 AND parent_id=0 AND path='screen';
