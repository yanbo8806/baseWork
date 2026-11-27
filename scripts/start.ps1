param([switch]$Build)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskJar = Join-Path $taskRoot 'app/yudao/yudao-server/target/yudao-server.jar'
$taskIndex = Join-Path $taskRoot 'app/yudao-ui-admin-vue3/dist/index.html'
$taskH5Index = Join-Path $taskRoot 'app/yudao-ui-admin-uniapp/dist/work-h5/index.html'
$taskParkIndex = Join-Path $taskRoot 'extensions/park/dist/index.html'
$taskGoViewIndex = Join-Path $taskRoot 'app/yudao-ui-go-view/dist/index.html'
$taskMallIndex = Join-Path $taskRoot 'app/yudao-mall-uniapp/dist/work-h5/index.html'
$taskTourismIndex = Join-Path $taskRoot 'extensions/tourism-dashboard/dist/index.html'
$taskTourismNeedsBuild = (Test-Path -LiteralPath (Join-Path $taskRoot 'extensions/tourism-dashboard/package.json')) -and -not (Test-Path -LiteralPath $taskTourismIndex)
if ($Build -or -not (Test-Path -LiteralPath $taskJar) -or -not (Test-Path -LiteralPath $taskIndex) -or -not (Test-Path -LiteralPath $taskH5Index) -or -not (Test-Path -LiteralPath $taskParkIndex) -or -not (Test-Path -LiteralPath $taskGoViewIndex) -or -not (Test-Path -LiteralPath $taskMallIndex) -or $taskTourismNeedsBuild) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}
& (Join-Path $PSScriptRoot 'ensure-docker.ps1')
& (Join-Path $PSScriptRoot 'init.ps1')
& (Join-Path $PSScriptRoot 'start-model-bridge.ps1')
& python scripts/prepare-mcp-runtime.py
if ($LASTEXITCODE -ne 0) { throw 'MCP runtime configuration failed.' }
& python scripts/prepare-harness-runtime.py
if ($LASTEXITCODE -ne 0) { throw 'Harness runtime configuration failed.' }
& python scripts/prepare-ocr-runtime.py
if ($LASTEXITCODE -ne 0) { throw 'OCR runtime configuration failed.' }
if (-not (Test-Path -LiteralPath '.runtime/ocr/models/manifests/registry.ollama.ai/longwayxu/xiaomi-ocr-0/bf16')) {
    & (Join-Path $PSScriptRoot 'setup-ocr.ps1')
    if ($LASTEXITCODE -ne 0) { throw 'First OCR setup failed.' }
}
& (Join-Path $PSScriptRoot 'prepare-harness-deps.ps1')
$taskChatUrl = 'http://model:8080/v1'
foreach ($taskLine in Get-Content -LiteralPath 'deploy/.env') {
    if ($taskLine -match '^WORK_AI_BASE_URL=(.+)$') { $taskChatUrl = $Matches[1].Trim().Trim('"').Trim("'") }
}
if ($env:WORK_AI_BASE_URL) { $taskChatUrl = $env:WORK_AI_BASE_URL }
$taskLocalFallback = (Test-Path -LiteralPath '.runtime/local-demo-fallback.json')
$taskChatUri = [Uri]$taskChatUrl
$taskUseLocalChat = $taskChatUri.Host -eq 'model' -or ($taskChatUri.Host -in @('localhost','127.0.0.1','host.docker.internal') -and $taskChatUri.Port -eq 11434)
if ($taskUseLocalChat -or $taskLocalFallback) {
    & python scripts/download-demo-model.py
    if ($LASTEXITCODE -ne 0) { throw 'AI model download failed: use MODEL_FETCH_PROXY or provide the verified GGUF in .runtime/models.' }
} else { Write-Output 'Using the configured external chat service; local Qwen startup is not required.' }
& python scripts/download-native-models.py
if ($LASTEXITCODE -ne 0) { throw 'Embedding model initialization failed.' }
& python scripts/prepare-video.py
if ($LASTEXITCODE -ne 0) { throw 'Licensed video preparation failed.' }
$taskCompose = @('compose','--env-file','deploy/.env','-f','deploy/compose.yaml','-f','deploy/compose.full.yaml','-f','deploy/compose.ai.yaml','-f','deploy/compose.h5.yaml','-f','deploy/compose.native.yaml','-f','deploy/compose.video.yaml','-f','deploy/compose.ocr.yaml')
if(Test-Path -LiteralPath '.runtime/appliance/appliance.env'){
    & python scripts/prepare-appliance.py
    if($LASTEXITCODE -ne 0){throw 'Appliance configuration failed'}
    & docker compose --env-file .runtime/appliance/appliance.env -f deploy/compose.appliance.yaml up -d
    if($LASTEXITCODE -ne 0){throw 'Appliance startup failed'}
    $taskCompose += @('-f','deploy/compose.work-appliance.yaml')
}
$taskNativeServices = @('iotdb','milvus','embedding','video','ocr-inference')
if ($taskUseLocalChat -or $taskLocalFallback) { $taskNativeServices += 'model' }
& docker @taskCompose up -d --wait --wait-timeout 300 @taskNativeServices
if ($LASTEXITCODE -ne 0) { throw 'Native dependency startup failed.' }
& docker @taskCompose exec -T iotdb /iotdb/sbin/start-cli.sh -sql_dialect table -e 'CREATE DATABASE IF NOT EXISTS work_iot'
if ($LASTEXITCODE -ne 0) { throw 'IoTDB initialization failed.' }
$taskPidFile = Join-Path $taskRoot '.runtime/api.pid'
if (Test-Path -LiteralPath $taskPidFile) {
    $taskApiPid = [int](Get-Content -LiteralPath $taskPidFile)
    $taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $taskApiPid"
    if ($taskProcess -and $taskProcess.CommandLine -like "*$taskRoot*work-api.jar*") { Stop-Process -Id $taskApiPid }
}
& docker @taskCompose up -d --build --wait --wait-timeout 420 api gateway web h5 harness-runner ocr-worker
if ($LASTEXITCODE -ne 0) { throw 'Startup failed. Run docker compose logs to inspect the service.' }
& docker @taskCompose exec -T web nginx -s reload
& docker @taskCompose exec -T h5 nginx -s reload
& python scripts/setup-demo-accounts.py
if ($LASTEXITCODE -ne 0) { throw 'Account initialization failed.' }
& python scripts/seed-mobile-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Mobile demo initialization failed.' }
& python scripts/seed-native-ai.py
if ($LASTEXITCODE -ne 0) { throw 'Native AI demo initialization failed.' }
& python scripts/seed-mcp-assistants.py
if ($LASTEXITCODE -ne 0) { throw 'MCP assistants initialization failed.' }
& python scripts/seed-ocr-expert.py
if ($LASTEXITCODE -ne 0) { throw 'OCR expert initialization failed.' }
& python scripts/seed-harness-expert.py
if ($LASTEXITCODE -ne 0) { throw 'Harness expert initialization failed.' }
& python scripts/seed-native-iot.py
if ($LASTEXITCODE -ne 0) { throw 'Native IoT demo initialization failed.' }
& docker @taskCompose up -d --build --wait --wait-timeout 180 simulator
if ($LASTEXITCODE -ne 0) { throw 'Virtual device startup failed.' }
& python scripts/seed-native-maintenance.py
if ($LASTEXITCODE -ne 0) { throw 'Native OTA initialization failed.' }
& python scripts/seed-native-business.py
if ($LASTEXITCODE -ne 0) { throw 'Native business demonstration initialization failed.' }
& python scripts/extend-demo-permissions.py
if ($LASTEXITCODE -ne 0) { throw 'Native demo permissions initialization failed.' }
& python scripts/seed-tenant-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Tenant demonstration initialization failed.' }
& python scripts/seed-module-tenants.py
if ($LASTEXITCODE -ne 0) { throw 'Module tenant initialization failed.' }
& python scripts/seed-expanded-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Expanded module demonstration initialization failed.' }
& python scripts/seed-report-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Report demonstration initialization failed.' }
& python scripts/seed-commerce-report-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Mall and report demonstration initialization failed.' }
& python scripts/seed-workflow-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Workflow demonstration initialization failed.' }
Write-Output 'Work is ready: http://localhost:8080 . Credentials: .runtime/demo-accounts.json'
Write-Output 'Independent mobile H5: http://localhost:8081 . AI, IoT and CRM share the same login.'
Write-Output 'Consumer mall: http://localhost:8080/mall/?tenantId=164 . Member credentials: .runtime/mall-demo.json'
Write-Output 'Tourism dashboard: http://localhost:8080/t/1/report/examples'
