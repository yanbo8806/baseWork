"""Curated enterprise-shared knowledge retrieval through the native vector store."""
import hashlib,json,os
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from work_bridge.views import authorized,manifest

def shared():
    state=manifest()
    return list(dict.fromkeys([state.get('knowledgeId'),*state.get('sharedKnowledgeIds',[])]))

@csrf_exempt
def knowledge(request,action):
    if request.method!='POST' or not authorized(request):return JsonResponse({'error':'unauthorized'},status=401)
    try:
        if len(request.body)>16000:raise ValueError()
        data=json.loads(request.body)
        if int(data['tenant'])!=int(os.environ.get('WORK_TENANT_ID','1')):return JsonResponse({'error':'tenant mismatch'},status=403)
        from knowledge.models import Knowledge,Document,SearchMode
        known=Knowledge.objects.filter(id__in=[v for v in shared() if v],workspace_id='default')
        if action=='list':return JsonResponse({'items':[{'id':str(k.id),'name':k.name,'description':k.desc,'scope':'企业共享知识库'} for k in known]})
        ids=data.get('knowledgeIds',[]);question=data.get('question','')
        if not isinstance(ids,list) or not 1<=len(ids)<=6 or not isinstance(question,str) or not 1<=len(question)<=3000:raise ValueError()
        if not set(ids)<=set(str(k.id) for k in known):return JsonResponse({'error':'knowledge not shared'},status=403)
        from common.config.embedding_config import VectorStore
        from models_provider.tools import get_model_instance_by_model_workspace_id
        from application.flow.step_node.search_knowledge_node.impl.base_search_knowledge_node import BaseSearchKnowledgeNode
        vector=VectorStore.get_embedding_vector();paragraphs=[]
        for k in known:
            if str(k.id) not in ids:continue
            model=get_model_instance_by_model_workspace_id(k.embedding_model_id,'default')
            exclude=[str(d.id) for d in Document.objects.filter(knowledge_id=k.id,is_active=False)]
            hits=vector.query(question,model.embed_query(question),[str(k.id)],None,exclude,[],True,4,0.1,SearchMode('embedding')) or []
            for p in BaseSearchKnowledgeNode.list_paragraph(hits,vector):
                p=BaseSearchKnowledgeNode.reset_paragraph(p,hits)
                paragraphs.append({key:p.get(key) for key in ['id','title','content','knowledge_id','knowledge_name','document_id','document_name','similarity','update_time']})
        paragraphs.sort(key=lambda p:p.get('similarity',0),reverse=True)
        for p in paragraphs:p['sha256']=hashlib.sha256(p['content'].encode()).hexdigest()
        return JsonResponse({'items':paragraphs[:12],'engine':'MaxKB 原生向量检索'},json_dumps_params={'ensure_ascii':False})
    except Exception:
        import logging
        logging.getLogger('maxkb').exception('Work knowledge retrieval failed')
        return JsonResponse({'error':'知识检索未完成，请检查向量模型和索引'},status=502)

urlpatterns=[path('work-api/knowledge/<str:action>',knowledge)]
