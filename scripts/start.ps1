param([switch]$Build)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskJar = Join-Path $taskRoot 'app/yudao/yudao-server/target/yudao-server.jar'
$taskIndex = Join-Path $taskRoot 'app/yudao-ui-admin-vue3/dist/index.html'
$taskH5Index = Join-Path $taskRoot 'app/yudao-ui-admin-uniapp/dist/work-h5/index.html'
$taskParkIndex = Join-Path $taskRoot 'extensions/park/dist/index.html'
if ($Build -or -not (Test-Path -LiteralPath $taskJar) -or -not (Test-Path -LiteralPath $taskIndex) -or -not (Test-Path -LiteralPath $taskH5Index) -or -not (Test-Path -LiteralPath $taskParkIndex)) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}
& (Join-Path $PSScriptRoot 'init.ps1')
& python scripts/download-demo-model.py
if ($LASTEXITCODE -ne 0) { throw 'AI model download failed: use MODEL_FETCH_PROXY or provide the verified GGUF in .runtime/models.' }
& python scripts/download-native-models.py
if ($LASTEXITCODE -ne 0) { throw 'Embedding model initialization failed.' }
& python scripts/prepare-video.py
if ($LASTEXITCODE -ne 0) { throw 'Licensed video preparation failed.' }
$taskCompose = @('compose','--env-file','deploy/.env','-f','deploy/compose.yaml','-f','deploy/compose.full.yaml','-f','deploy/compose.ai.yaml','-f','deploy/compose.h5.yaml','-f','deploy/compose.native.yaml','-f','deploy/compose.video.yaml')
& docker @taskCompose up -d --wait --wait-timeout 300 iotdb milvus embedding model video
if ($LASTEXITCODE -ne 0) { throw 'Native dependency startup failed.' }
& docker @taskCompose exec -T iotdb /iotdb/sbin/start-cli.sh -sql_dialect table -e 'CREATE DATABASE IF NOT EXISTS work_iot'
if ($LASTEXITCODE -ne 0) { throw 'IoTDB initialization failed.' }
$taskPidFile = Join-Path $taskRoot '.runtime/api.pid'
if (Test-Path -LiteralPath $taskPidFile) {
    $taskApiPid = [int](Get-Content -LiteralPath $taskPidFile)
    $taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $taskApiPid"
    if ($taskProcess -and $taskProcess.CommandLine -like "*$taskRoot*work-api.jar*") { Stop-Process -Id $taskApiPid }
}
& docker @taskCompose up -d --build --wait --wait-timeout 420 api gateway web h5
if ($LASTEXITCODE -ne 0) { throw 'Startup failed. Run docker compose logs to inspect the service.' }
& docker @taskCompose exec -T web nginx -s reload
& docker @taskCompose exec -T h5 nginx -s reload
& python scripts/setup-demo-accounts.py
if ($LASTEXITCODE -ne 0) { throw 'Account initialization failed.' }
& python scripts/seed-mobile-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Mobile demo initialization failed.' }
& python scripts/seed-native-ai.py
if ($LASTEXITCODE -ne 0) { throw 'Native AI demo initialization failed.' }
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
Write-Output 'Work is ready: http://localhost:8080 . Credentials: .runtime/demo-accounts.json'
Write-Output 'Independent mobile H5: http://localhost:8081 . AI, IoT and CRM share the same login.'
