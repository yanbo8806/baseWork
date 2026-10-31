"""Generate our MySQL DDL from the pinned, MIT-licensed Java entity contract.

No paid SQL attachment, external database dump, or vendor seed data is used.
The committed SQL is reviewed and versioned independently of upstream upgrades.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app/yudao"
OUTPUT = ROOT / "deploy/mysql/10-business-schema.sql"


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def sql_type(java_type: str, field: str, annotations: str) -> str:
    if field == "id":
        return "BIGINT NOT NULL AUTO_INCREMENT"
    if java_type == "String":
        if field in {"remark", "description", "content", "contactLastContent", "conf", "formConf",
                     "simpleModel", "expression", "value", "endRemark"}:
            return "LONGTEXT NULL"
        if field.lower().endswith(("url", "path")):
            return "VARCHAR(1024) NULL"
        return "VARCHAR(255) NULL"
    if java_type in {"Long", "long"}:
        return "BIGINT NULL"
    if java_type in {"Integer", "int"}:
        if field == "endStatus":
            return "INT NULL"
        default = 0
        return f"INT NOT NULL DEFAULT {default}"
    if java_type in {"Boolean", "boolean"}:
        return "BIT(1) NOT NULL DEFAULT b'0'"
    if java_type == "BigDecimal":
        return "DECIMAL(24,6) NOT NULL DEFAULT 0"
    if java_type in {"LocalDateTime", "LocalDate", "Date"}:
        return "DATETIME NULL"
    if java_type.startswith(("List<", "Set<", "Map<")) or "JacksonTypeHandler" in annotations:
        return "LONGTEXT NULL"
    raise ValueError(f"Unmapped type: {java_type} {field}")


def generate() -> None:
    statements = [
        "-- Work工作台：自主编写的业务表结构。仅依据公开 MIT 源码的实体和查询契约。",
        "-- Sources: ruoyi-vue-pro master-jdk17 da0d2a6ca2b83f7b60fe1943845fa5ea266cddd3",
        "-- CREATE IF NOT EXISTS is deliberately non-destructive. Schema upgrades use new migrations.",
        "SET NAMES utf8mb4;\n",
    ]
    count = 0
    for module in ("crm", "erp", "bpm"):
        for path in sorted((SOURCE / f"yudao-module-{module}/src/main/java").rglob("*DO.java")):
            source = path.read_text(encoding="utf-8")
            match = re.search(r'@TableName\((?:value\s*=\s*)?"([\w_]+)"', source)
            if not match:
                continue
            table = match[1]
            # Remove comments before reading fields, retaining mapping annotations.
            source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
            fields = re.findall(r"((?:\s*@[^\n]+\n)*)\s*private\s+([\w.<>?, ]+)\s+(\w+)\s*;", source)
            columns, names = [], []
            for annotation, java_type, name in fields:
                if re.search(r"exist\s*=\s*false", annotation):
                    continue
                column = snake(name)
                override = re.search(r'@TableField\((?:value\s*=\s*)?"([\w_]+)"', annotation)
                if override:
                    column = override[1]
                columns.append(f"  `{column}` {sql_type(java_type.strip(), name, annotation)}")
                names.append(column)
            if "id" not in names:
                raise ValueError(f"Missing ID: {path}")
            columns += [
                "  `creator` VARCHAR(64) NOT NULL DEFAULT ''",
                "  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP",
                "  `updater` VARCHAR(64) NOT NULL DEFAULT ''",
                "  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP",
                "  `deleted` BIT(1) NOT NULL DEFAULT b'0'",
                "  `tenant_id` BIGINT NOT NULL DEFAULT 0",
                "  PRIMARY KEY (`id`)",
                "  KEY `idx_tenant_created` (`tenant_id`, `deleted`, `create_time`)",
            ]
            for name in names:
                if name.endswith("_id") and name != "id":
                    columns.append(f"  KEY `idx_{name}` (`tenant_id`, `{name}`, `deleted`)")
            statements += [f"-- Entity: {path.relative_to(SOURCE).as_posix()}",
                           f"CREATE TABLE IF NOT EXISTS `{table}` (\n" + ",\n".join(columns) +
                           f"\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Work {module}';\n"]
            count += 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(statements), encoding="utf-8")
    print(f"Wrote {count} independent table definitions to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    generate()
