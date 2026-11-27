"""Trusted callback; credentials never enter graph variables or node details."""
import json
import os
import urllib.request
from django.core.cache import cache
from application.flow.i_step_node import NodeResult
from application.flow.step_node.tool_node.impl.base_tool_node import BaseToolNodeNode

class WorkConnectorNode(BaseToolNodeNode):
    def execute(self, input_field_list, code, **kwargs):
        connector = self.node_params.get('work_connector')
        if not connector:
            return super().execute(input_field_list, code, **kwargs)
        if connector not in ('sales', 'customer', 'workspace'):
            raise ValueError('未知 Work 连接器')
        chat_id = str(self.workflow_manage.get_body().get('chat_id', ''))
        context = cache.get('work:execution:' + chat_id)
        if not context or context.get('connector') != connector:
            raise ValueError('此业务节点需要从 Work 平台的 AI 应用中心运行，以取得当前用户授权。')
        endpoint = os.environ.get('WORK_CALLBACK_URL', '')
        if not endpoint:
            raise ValueError('未配置 Work 业务服务')
        request = urllib.request.Request(endpoint, data=b'{}', headers={
            'X-Work-Run-Ticket': context['ticket'],
            'Content-Type': 'application/json', 'tenant-id': str(context['tenant']),
        })
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
        if payload.get('code') != 0:
            raise ValueError('业务权限已变化或业务服务暂不可用')
        self.context['params'] = {'connector': connector, 'source': 'Work 当前用户已授权业务'}
        return NodeResult({'result': json.dumps(payload['data'], ensure_ascii=False)}, {})

