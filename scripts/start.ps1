param([switch]$Build)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskJar = Join-Path $taskRoot 'app/yudao/yudao-server/target/yudao-server.jar'
$taskIndex = Join-Path $taskRoot 'app/yudao-ui-admin-vue3/dist/index.html'
$taskH5Index = Join-Path $taskRoot 'app/yudao-ui-admin-uniapp/dist/work-h5/index.html'
if ($Build -or -not (Test-Path -LiteralPath $taskJar) -or -not (Test-Path -LiteralPath $taskIndex) -or -not (Test-Path -LiteralPath $taskH5Index)) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}
& (Join-Path $PSScriptRoot 'init.ps1')
& python scripts/download-demo-model.py
if ($LASTEXITCODE -ne 0) { throw 'AI model download failed: use MODEL_FETCH_PROXY or provide the verified GGUF in .runtime/models.' }
$taskPidFile = Join-Path $taskRoot '.runtime/api.pid'
if (Test-Path -LiteralPath $taskPidFile) {
    $taskApiPid = [int](Get-Content -LiteralPath $taskPidFile)
    $taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $taskApiPid"
    if ($taskProcess -and $taskProcess.CommandLine -like "*$taskRoot*work-api.jar*") { Stop-Process -Id $taskApiPid }
}
& docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml -f deploy/compose.ai.yaml -f deploy/compose.h5.yaml up -d --build --wait --wait-timeout 420
if ($LASTEXITCODE -ne 0) { throw 'Startup failed. Run docker compose logs to inspect the service.' }
& python scripts/setup-demo-accounts.py
if ($LASTEXITCODE -ne 0) { throw 'Account initialization failed.' }
& python scripts/seed-mobile-demo.py
if ($LASTEXITCODE -ne 0) { throw 'Mobile demo initialization failed.' }
Write-Output 'Work is ready: http://localhost:8080 . Credentials: .runtime/demo-accounts.json'
Write-Output 'Independent mobile H5: http://localhost:8081 . AI, IoT and CRM share the same login.'
