import EditorWorker from 'monaco-editor/esm/vs/editor/editor.worker?worker'
import JsonWorker from 'monaco-editor/esm/vs/language/json/json.worker?worker'
window.MonacoEnvironment = { getWorker: (_module, label) => label === 'json' ? new JsonWorker() : new EditorWorker() }
