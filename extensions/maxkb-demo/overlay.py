"""Repeatable overlay; does not change commercial feature or licensing checks."""
from pathlib import Path
import shutil

root = Path('/opt/maxkb-app')
urls = root / 'apps/maxkb/urls/web.py'
source = urls.read_text()
marker = '\n# Work demo integration endpoints.\n'
if marker not in source:
    urls.write_text(source + marker + 'from work_bridge.views import urlpatterns as work_urls\nurlpatterns = work_urls + urlpatterns\n')
nodes = root / 'apps/application/flow/step_node/__init__.py'
source = nodes.read_text()
if 'WorkConnectorNode' not in source:
    nodes.write_text(source + '\nfrom work_bridge.node import WorkConnectorNode\nnode_map["tool-node"] = {w: WorkConnectorNode for w in WorkConnectorNode.support}\n')
chat = root / 'apps/application/flow/step_node/ai_chat_step_node/impl/base_chat_node.py'
source = chat.read_text()
if 'load_instruction_skills' not in source:
    anchor='        skill_tool_ids = [i for i in (skill_tool_ids or []) if i in authorized_set]'
    addition='''
        from work_bridge.text_skills import load_instruction_skills
        loaded_skills, skill_tool_ids = load_instruction_skills(skill_tool_ids, workspace_id)
        if loaded_skills:
            system += "\\n\\n已加载的作业规范（直接遵循，无需调用文件工具）：\\n" + "\\n\\n".join(s["content"] for s in loaded_skills)
            self.context["system"] = system
'''
    if anchor not in source:raise RuntimeError('Upstream skill authorization hook changed')
    chat.write_text(source.replace(anchor,anchor+addition,1))
settings = root / 'apps/maxkb/settings/base/web.py'
source = settings.read_text()
if 'WorkSsoMiddleware' not in source:
    settings.write_text(source.replace('MIDDLEWARE = [','MIDDLEWARE = [\n    "work_bridge.sso.WorkSsoMiddleware",',1))
# Independently implemented workspace role for platform-managed identities; no global ADMIN role.
auth = root / 'apps/common/auth/handle/impl/user_token.py'
source = auth.read_text()
if 'managed_auth' not in source:
    source = source.replace('def get_auth(user):','def get_auth(user):\n    if user.source == "WORK_SSO":\n        from work_bridge.sso import managed_auth\n        return managed_auth(user)',1)
    auth.write_text(source)
users = root / 'apps/users/serializers/user.py'
source = users.read_text()
if 'managed_user' not in source:
    for signature in ('def is_workspace_manage(user_id: str, workspace_id: str):','def is_workspace_manage_permission_read(user_id: str, workspace_id: str, permission_id):'):
        source = source.replace(signature,signature+'\n    from work_bridge.sso import managed_user\n    if managed_user(workspace_id, user_id):\n        return True',1)
    users.write_text(source)
for folder in [root / 'ui/dist/admin', root / 'ui/dist/chat', root / 'apps/static/admin', root / 'apps/static/chat']:
    if not folder.is_dir():
        continue
    shutil.copytree('/opt/work-demo/assets', folder / 'work-demo', dirs_exist_ok=True)
    index = folder / 'index.html'
    if index.is_file() and 'work-brand.js' not in index.read_text():
        prefix = '/chat' if folder.name == 'chat' else '/admin'
        index.write_text(index.read_text().replace('</head>', f'<script defer src="{prefix}/work-demo/work-brand.js"></script></head>'))
    if index.is_file() and 'work-sso/bootstrap.js' not in index.read_text():
        index.write_text(index.read_text().replace('<head>','<head><script src="/work-sso/bootstrap.js"></script>',1))

