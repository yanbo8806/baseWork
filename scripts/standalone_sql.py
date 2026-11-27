"""Conservative SQL packaging: keep schema/reference data, never demo accounts or secrets."""
import hashlib
import re

REFERENCE_TABLES = {'system_menu', 'system_dict_type', 'system_dict_data'}

def statements(source):
    """Split MySQL statements respecting quoted strings, identifiers and comments."""
    result, buffer = [], []
    quote = None
    index = 0
    while index < len(source):
        char = source[index]
        if quote:
            buffer.append(char)
            if char == chr(92) and quote != chr(96) and index + 1 < len(source):
                index += 1; buffer.append(source[index])
            elif char == quote:
                if index + 1 < len(source) and source[index + 1] == quote:
                    index += 1; buffer.append(source[index])
                else: quote = None
        elif char in ["'", '"', chr(96)]:
            quote = char; buffer.append(char)
        elif (source.startswith('--', index) and (index + 2 == len(source) or source[index + 2].isspace())) or char == '#':
            end = source.find('\n', index)
            index = len(source) if end == -1 else end
            buffer.append('\n'); continue
        elif source.startswith('/*', index):
            end = source.find('*/', index + 2)
            if end == -1: raise ValueError('Unclosed SQL comment')
            if source.startswith('/*!', index):
                hidden = source[index + 3:end].lstrip('0123456789 ').strip()
                if hidden and not hidden.upper().startswith('SET '): raise ValueError('Executable SQL comment needs explicit review')
            index = end + 2; buffer.append(' '); continue
        elif char == ';':
            value = ''.join(buffer).strip()
            if value: result.append(value)
            buffer = []
        else: buffer.append(char)
        index += 1
    if quote: raise ValueError('Unclosed SQL literal')
    value = ''.join(buffer).strip()
    if value: result.append(value)
    return result

def target(statement):
    tick = chr(96)
    found = re.match(r'(?:INSERT\s+(?:IGNORE\s+)?INTO|UPDATE|DELETE\s+FROM)\s+' + tick + r'?(\w+)' + tick + '?', statement, re.I)
    return found.group(1) if found else None

def clean_base(source):
    selected = []
    for statement in statements(source):
        if re.match(r'^CREATE\s+TABLE\s', statement, re.I): selected.append(statement)
        elif re.match(r'^INSERT\s+INTO\s', statement, re.I) and target(statement) in REFERENCE_TABLES: selected.append(statement)
        elif not re.match(r'^(?:SET|BEGIN|COMMIT|DROP\s+TABLE|INSERT\s+INTO)\b', statement, re.I):
            raise ValueError('Unsupported upstream bootstrap statement: ' + statement[:60])
    if not selected: raise ValueError('No base schema found')
    return 'SET NAMES utf8mb4;\n' + ';\n'.join(selected) + ';\n'

def migration(source, policy):
    if policy == 'common': return source.replace('\r\n', '\n')
    if policy == 'demo': return '-- Demonstration-only migration intentionally omitted from customer installations.\n'
    if policy != 'schema-and-navigation': raise ValueError('Migration policy needs explicit review')
    selected = []
    for statement in statements(source):
        if re.match(r'^(?:CREATE\s+TABLE|ALTER\s+TABLE|CREATE\s+(?:UNIQUE\s+)?INDEX|SET\s+NAMES)\b', statement, re.I) or target(statement) == 'system_menu':
            selected.append(statement)
        elif target(statement) is None: raise ValueError('Unsupported mixed migration statement: ' + statement[:60])
    return ';\n'.join(selected) + ';\n'

def digest(data):
    return hashlib.sha256(data.encode('utf8') if isinstance(data, str) else data).hexdigest()
