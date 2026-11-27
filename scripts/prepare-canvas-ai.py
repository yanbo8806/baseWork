"""New native AI authoring and controlled employee distribution using current business roles."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/test-portal-custom-ai.py').read_text('utf8').replace('portal-accounts','canvas-accounts').replace("name='个人创建与发布演示'", "name='人才发展资料整理助手'").replace("'个人创建的 AI 助手（演示）'", "'人才发展资料整理助手'").replace('portal-custom-native','canvas-custom-native').replace('请简短回答用户问题。','请用中文简短整理用户提供的培训需求，列出资料和待确认事项。不编造事实，不替代人工审批。')
exec(compile(s,str(ROOT/'scripts/test-portal-custom-ai.py'),'exec'))
