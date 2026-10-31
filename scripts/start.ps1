param([switch]$Build)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskJar = Join-Path $taskRoot 'app/yudao/yudao-server/target/yudao-server.jar'
$taskIndex = Join-Path $taskRoot 'app/yudao-ui-admin-vue3/dist/index.html'
if ($Build -or -not (Test-Path -LiteralPath $taskJar) -or -not (Test-Path -LiteralPath $taskIndex)) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}
& (Join-Path $PSScriptRoot 'init.ps1')
$taskPidFile = Join-Path $taskRoot '.runtime/api.pid'
if (Test-Path -LiteralPath $taskPidFile) {
    $taskApiPid = [int](Get-Content -LiteralPath $taskPidFile)
    $taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $taskApiPid"
    if ($taskProcess -and $taskProcess.CommandLine -like "*$taskRoot*work-api.jar*") { Stop-Process -Id $taskApiPid }
}
& docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml up -d --build --wait --wait-timeout 240
if ($LASTEXITCODE -ne 0) { throw 'Startup failed. Run docker compose logs to inspect the service.' }
& python scripts/setup-demo-accounts.py
if ($LASTEXITCODE -ne 0) { throw 'Account initialization failed.' }
Write-Output 'Work is ready: http://localhost:8080 . Credentials: .runtime/demo-accounts.json'
