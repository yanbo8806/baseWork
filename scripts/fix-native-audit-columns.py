"""Write a new migration for nullable audit identities used by native background workers."""
import re
from work_api import ROOT
tables=re.findall(r'CREATE TABLE IF NOT EXISTS `(\w+)`',(ROOT/'deploy/mysql/40-native-ai1-iot-schema.sql').read_text('utf8'))
statements=['-- Native asynchronous workers have no HTTP login; explicit NULL audit identities are valid.']
statements += [f"ALTER TABLE `{table}` MODIFY `creator` VARCHAR(64) NULL DEFAULT '', MODIFY `updater` VARCHAR(64) NULL DEFAULT '';" for table in tables]
(ROOT/'deploy/mysql/46-native-audit-identities.sql').write_text('\n'.join(statements)+'\n','utf8',newline='\n')
