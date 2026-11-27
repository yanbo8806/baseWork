"""Add module tables from public entity contracts; never replace existing schema/data."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'app/yudao'
MODULES = ['oa', 'pms', 'report', 'hrm', 'fms', 'wms', 'mes', 'pay', 'member', 'mp', 'im', 'ai', 'mall']


def snake(value):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', value).lower()


def fields(path):
    original = path.read_text('utf8')
    match = re.search(r'@TableName\((?:value\s*=\s*)?"(\w+)"', original)
    if not match:
        return None
    body = re.sub(r'/\*.*?\*/|//[^\n]*', '', original, flags=re.S)
    # Fields of JSON nested classes are not columns.
    body = re.split(r'\b(?:public|private|protected)\s+static\s+class\s+', body)[0]
    result = []
    for annotations, kind, name in re.findall(r'((?:\s*@[^\n]+\n)*)\s*private\s+([\w.<>?,\[\] ]+)\s+(\w+)\s*(?:=[^;]*)?;', body):
        if re.search(r'exist\s*=\s*false', annotations) or name == 'serialVersionUID' or 'static' in kind:
            continue
        override = re.search(r'@TableField\((?:value\s*=\s*)?"(\w+)"', annotations)
        column = override[1] if override else snake(name)
        kind = kind.strip()
        if name == 'id':
            sqltype = 'BIGINT NOT NULL AUTO_INCREMENT'
        elif kind == 'String':
            sqltype = 'VARCHAR(255) NULL' if name in {'name', 'title', 'code', 'no', 'number', 'type', 'status', 'model', 'platform', 'version', 'username', 'nickname', 'mobile', 'email', 'serialNumber', 'barCode'} or name.endswith(('Code', 'Name', 'No')) else 'LONGTEXT NULL'
        elif kind in {'Long', 'long'}:
            sqltype = 'BIGINT NULL'
        elif kind in {'Integer', 'int'}:
            sqltype = 'INT NULL'
        elif kind in {'Boolean', 'boolean'}:
            sqltype = "BIT(1) NOT NULL DEFAULT b'0'"
        elif kind in {'Double', 'double', 'Float', 'float', 'BigDecimal'}:
            sqltype = 'DECIMAL(24,6) NULL'
        elif kind in {'LocalDateTime', 'Date'}:
            sqltype = 'DATETIME(3) NULL'
        elif kind == 'LocalDate':
            sqltype = 'DATE NULL'
        elif kind == 'LocalTime':
            sqltype = 'TIME NULL'
        elif '<' in kind or 'TypeHandler' in annotations:
            sqltype = 'LONGTEXT NULL'
        else:
            raise ValueError(f'Unmapped field {match[1]}.{name}: {kind}')
        result.append((column, sqltype))
    if not any(name == 'id' for name, _ in result):
        raise ValueError(f'No primary key: {path}')
    return match[1], result


def generate():
    out = ['-- Independently authored from pinned public MIT entity contracts.',
           '-- Additive module enablement; existing records and tables are preserved.', 'SET NAMES utf8mb4;\n']
    manifest = []
    for module in MODULES:
        for path in sorted((SOURCE / ('yudao-module-' + module)).rglob('*DO.java')):
            parsed = fields(path)
            if not parsed:
                continue
            table, columns = parsed
            names = {name for name, _ in columns}
            inherited = [('creator', "VARCHAR(64) NULL DEFAULT ''"), ('create_time', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP'),
                         ('updater', "VARCHAR(64) NULL DEFAULT ''"), ('update_time', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'),
                         ('deleted', "BIT(1) NOT NULL DEFAULT b'0'"), ('tenant_id', 'BIGINT NOT NULL DEFAULT 0')]
            columns += [item for item in inherited if item[0] not in names]
            lines = [f'  {chr(96)}{name}{chr(96)} {sqltype}' for name, sqltype in columns]
            lines += ['  PRIMARY KEY (id)', '  KEY idx_tenant_created (tenant_id,deleted,create_time)']
            for name in sorted(names):
                if name.endswith('_id') and name not in {'id', 'tenant_id'}:
                    typ = dict(columns)[name]
                    if 'TEXT' not in typ:
                        lines.append(f'  KEY idx_{name} (tenant_id,{chr(96)}{name}{chr(96)},deleted)')
            out += [f'-- Source: {path.relative_to(SOURCE).as_posix()}',
                    f'CREATE TABLE IF NOT EXISTS {chr(96)}{table}{chr(96)} (\n' + ',\n'.join(lines) + '\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n']
            manifest.append({'module': module, 'table': table, 'columns': [n for n, _ in columns]})
    target = ROOT / 'deploy/mysql/57-expanded-modules-schema.sql'
    target.write_text('\n'.join(out), 'utf8', newline='\n')
    (ROOT / '.runtime/expanded-schema-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), 'utf8')
    print('Generated', len(manifest), 'additive table definitions')


if __name__ == '__main__':
    generate()
