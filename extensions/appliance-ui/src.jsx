import './workers.js'
import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom'
import { Editor } from 'amis-editor'
import { render as renderAmis } from 'amis'
import axios from 'axios'
import '@fortawesome/fontawesome-free/css/all.min.css'
import 'amis/lib/themes/cxd.css'
import 'amis/lib/helper.css'
import 'amis/sdk/iconfont.css'
import 'amis-editor-core/lib/style.css'
import './style.css'

const base = '/admin-api/work/workspace'
const parameters = new URLSearchParams(location.search)
const id = parameters.get('app') || ''
const pageKey = parameters.get('page') || ''
let auth = null
const request = async (path, data, method = 'GET') => {
  if (!auth) throw Error('请从 Work 开发与数据中心进入')
  const result = await axios({ url: path, method, ...(method.toUpperCase() === 'GET' ? {params:data} : {data}), headers: { Authorization: 'Bearer ' + auth.token, 'tenant-id': auth.tenant }, timeout: 30000 })
  if (result.data.code !== 0) throw Error(result.data.msg || '请求失败')
  return result.data.data
}
const allowedPlugins = new Set(["AlertPlugin", "ButtonPlugin", "ContainerPlugin", "CRUDPlugin", "DialogPlugin", "DividerPlugin", "EachPlugin", "GridPlugin", "HBoxPlugin", "MappingPlugin", "OperationPlugin", "PagePlugin", "PaginationPlugin", "PanelPlugin", "ProgressPlugin", "ServicePlugin", "StatusPlugin", "TablePlugin", "TabsPlugin", "TplPlugin", "FieldSetControlPlugin", "FormPlugin", "GroupControlPlugin", "DateControlPlugin", "DateTimeControlPlugin", "NumberControlPlugin", "TextControlPlugin", "SelectControlPlugin", "StaticControlPlugin", "SwitchControlPlugin", "TextareaControlPlugin", "FlexPluginBase"])
const env = {
  fetcher: async ({ url, method = 'get', data }) => {
    const parsed = new URL(url, location.origin)
    if (parsed.origin !== location.origin || !parsed.pathname.startsWith(base + '/apps/' + id + '/') || !/^\/admin-api\/work\/workspace\/apps\/[a-f0-9-]+\/(?:records(?:\/[a-f0-9-]+)?|entities\/[a-z][a-z0-9_]*\/(?:rows(?:\/[a-f0-9-]+)?|options))$/.test(parsed.pathname)) throw Error('页面只能访问当前业务应用的数据接口')
    const result = await request(url, data, method)
    return { status: 200, data: { status: 0, msg: '', data: result } }
  },
  isCancel: axios.isCancel,
  jumpTo: () => { throw Error('请通过平台导航打开其他页面') },
  updateLocation: () => {},
  notify: (type, msg) => window.dispatchEvent(new CustomEvent('work-notice', { detail: String(msg) })),
  copy: text => { const area = document.createElement('textarea'); area.value = text; document.body.append(area); area.select(); document.execCommand('copy'); area.remove() }
}
function App() {
  const [app, setApp] = useState(null), [schema, setSchema] = useState(null), [mode, setMode] = useState(parameters.get('mode') || 'edit'), [error, setError] = useState(''), [notice, setNotice] = useState(''), [busy, setBusy] = useState(false)
  useEffect(() => {
    const message = async event => {
      if (event.origin !== location.origin || event.source !== parent || event.data?.type !== 'work-workspace-session' || event.data.app !== id) return
      auth = { token: event.data.token, tenant: event.data.tenant }
      try { if(pageKey){const value=await request(base+'/apps/'+id+'/model');const page=await request(base+'/apps/'+id+'/pages/'+pageKey+'?preview='+(parameters.get('mode')!=='run'));setApp(value);setSchema(page.schema);return} const value = await request(base + '/apps/' + id); setApp(value); if (parameters.get('mode') === 'run') { const runtime = await request(base + '/apps/' + id + '/runtime'); setSchema(runtime.schema) } else setSchema(value.schema) } catch (e) { setError(e.message) }
    }
    const notification = event => setNotice(event.detail)
    addEventListener('message', message); addEventListener('work-notice', notification)
    parent.postMessage({ type: 'work-workspace-ready', app: id }, location.origin)
    return () => { removeEventListener('message', message); removeEventListener('work-notice', notification); auth = null }
  }, [])
  const save = async publish => { setBusy(true); setError(''); try { if(pageKey){const value=await request(base+'/apps/'+id+'/pages/'+pageKey,{revision:app.revision,schema},'PUT');setApp(value);if(publish){const published=await request(base+'/apps/'+id+'/model/publish',{revision:value.revision},'POST');setApp(published);setNotice('已发布 v'+published.publishedVersion)}else setNotice('页面草稿已保存');parent.postMessage({type:'work-workspace-saved'},location.origin);return} const value = await request(base + '/apps/' + id, { revision: app.revision, schema }, 'PUT'); setApp(value); if (publish) { const published = await request(base + '/apps/' + id + '/publish', { revision: value.revision }, 'POST'); setApp(published); setNotice('已发布 v' + published.published_version) } else setNotice('草稿已保存'); parent.postMessage({ type: 'work-workspace-saved' }, location.origin) } catch (e) { setError(e.message) } finally { setBusy(false) } }
  return <main><header><div><small>Work · 应用搭建</small><h1>{app?.name || '正在连接工作空间'}</h1></div><nav>{parameters.get('mode') !== 'run' && <><button onClick={() => setMode(mode === 'edit' ? 'preview' : 'edit')}>{mode === 'edit' ? '预览应用' : '返回设计'}</button><button disabled={busy || !app} onClick={() => save(false)}>保存草稿</button><button className="primary" disabled={busy || !app} onClick={() => save(true)}>保存并发布</button></>}</nav></header>{error && <div role="alert" className="error">{error}</div>}{notice && <div className="notice">{notice}</div>}{schema && (mode === 'edit' ? <div className="editor"><Editor locale="zh-CN" value={schema} onChange={setSchema} preview={false} isMobile={false} isSubEditor={false} showCustomRenderersPanel={false} disablePluginList={pluginId => !allowedPlugins.has(pluginId)} onFormulaEditorOpen={async () => false} amisEnv={env} /></div> : <div className="runtime">{renderAmis(schema, {}, env)}</div>)}</main>
}
ReactDOM.render(<App />, document.getElementById('root'))
