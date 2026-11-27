SET NAMES utf8mb4;
-- Use the native MIT GoView editor. Jimu add-on designers remain optional integrations.
UPDATE system_menu SET name='可视化报表与大屏' WHERE id=341;
UPDATE system_menu SET visible=0 WHERE id IN (208,919);
