"""Load a tiny authored instruction-only skill without the full shell/planning agent.

Called AFTER native resource authorization. Scripts, multiple files, parameters and
ordinary skills continue through the original executor.
"""
import io,os,zipfile
from tools.models import Tool
from knowledge.models import File

def load_instruction_skills(ids,workspace):
    if os.environ.get('WORK_TEXT_SKILL_MODE','1')!='1':return [],ids
    instructions=[];remaining=[]
    for identifier in ids:
        tool=Tool.objects.filter(id=identifier,workspace_id=workspace,tool_type='SKILL',is_active=True,label='WORK_DEMO_TEXT_SKILL').first()
        if not tool or tool.init_field_list or tool.init_params:
            remaining.append(identifier);continue
        file=File.objects.filter(id=tool.code,source_id=str(tool.id),meta__skill_file=True).first()
        if not file:
            remaining.append(identifier);continue
        try:
            payload=file.get_bytes()
            if len(payload)>32768:raise ValueError()
            with zipfile.ZipFile(io.BytesIO(payload)) as z:
                members=[m for m in z.infolist() if not m.is_dir()]
                if len(members)!=1 or not members[0].filename.endswith('/SKILL.md') or '..' in members[0].filename or members[0].filename.startswith('/') or members[0].file_size>16384:raise ValueError()
                content=z.read(members[0]).decode('utf-8')
            if not content.startswith('---'):raise ValueError()
            instructions.append({'id':str(tool.id),'name':tool.name,'content':content})
        except (ValueError,UnicodeError,zipfile.BadZipFile):remaining.append(identifier)
    return instructions,remaining
