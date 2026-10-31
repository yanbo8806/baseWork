"""Author additive Work tables from the pinned public Java contracts, never vendor SQL."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'app/yudao'

def snake(value):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', value).lower()

def generate():
    out = ['-- Independently authored from the MIT Java entity contracts at the pinned upstream commit.',
           '-- No vendor SQL, commercial attachments or external seed dumps are used.',
           'SET NAMES utf8mb4;\n']
    tables = []
    for module in ['yudao-module-ai1-springai', 'yudao-module-iot/yudao-module-iot-biz']:
        for path in sorted((SOURCE / module / 'src/main/java').rglob('*DO.java')):
            source = path.read_text('utf8')
            table = re.search(r'@TableName\((?:value\s*=\s*)?"(\w+)"', source)
            if not table:
                continue
            table = table[1]
            body = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
            # Nested trigger/action DTOs are JSON values, not columns of the enclosing table.
            body = re.split(r'\b(?:public|private|protected)\s+static\s+class\s+', body)[0]
            fields = re.findall(r'((?:\s*@[^\n]+\n)*)\s*private\s+([\w.<>?, ]+)\s+(\w+)\s*;', body)
            columns, names = [], []
            for ann, typ, name in fields:
                if re.search(r'exist\s*=\s*false', ann):
                    continue
                override = re.search(r'@TableField\((?:value\s*=\s*)?"(\w+)"', ann)
                column = override[1] if override else snake(name)
                typ = typ.strip()
                if name == 'id': sqltype = 'BIGINT NOT NULL AUTO_INCREMENT'
                elif typ == 'String':
                    sqltype = 'VARCHAR(255) NULL' if name in {'name', 'model', 'title', 'deviceName', 'productKey', 'deviceKey', 'deviceSecret', 'identifier', 'version', 'type', 'transport', 'role', 'serialNumber'} else 'LONGTEXT NULL'
                elif typ in {'Long','long'}: sqltype = 'BIGINT NULL'
                elif typ in {'Integer','int'}: sqltype = 'INT NULL'
                elif typ in {'Boolean','boolean'}: sqltype = "BIT(1) NOT NULL DEFAULT b'0'"
                elif typ in {'Double','double','Float','float','BigDecimal'}: sqltype = 'DECIMAL(24,6) NULL'
                elif typ in {'LocalDateTime','LocalDate','Date'}: sqltype = 'DATETIME(3) NULL'
                elif '<' in typ or 'TypeHandler' in ann: sqltype = 'LONGTEXT NULL'
                else: raise ValueError(f'Unknown field {table}.{name}: {typ}')
                names.append(column)
                columns.append(f'  `{column}` {sqltype}')
            if 'id' not in names:
                raise ValueError(f'No ID: {table}')
            columns += ["  `creator` VARCHAR(64) NOT NULL DEFAULT ''", '  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP',
                        "  `updater` VARCHAR(64) NOT NULL DEFAULT ''", '  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
                        "  `deleted` BIT(1) NOT NULL DEFAULT b'0'", '  `tenant_id` BIGINT NOT NULL DEFAULT 0', '  PRIMARY KEY (`id`)',
                        '  KEY `idx_tenant_created` (`tenant_id`,`deleted`,`create_time`)']
            for name in names:
                if name.endswith('_id') and name != 'id':
                    columns.append(f'  KEY `idx_{name}` (`tenant_id`,`{name}`,`deleted`)')
            out += [f'-- Entity: {path.relative_to(SOURCE).as_posix()}',
                    f'CREATE TABLE IF NOT EXISTS `{table}` (\n' + ',\n'.join(columns) + '\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n']
            tables.append(table)
    (ROOT / 'deploy/mysql/40-native-ai1-iot-schema.sql').write_text('\n'.join(out), 'utf8', newline='\n')
    print(f'Generated {len(tables)} native tables: ' + ', '.join(tables))

if __name__ == '__main__': generate()
