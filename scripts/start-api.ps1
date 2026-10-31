param([switch]$Foreground)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskEnvFile = Join-Path $taskRoot 'deploy/.env'
if (-not (Test-Path -LiteralPath $taskEnvFile)) { throw 'Run scripts/init.ps1 first to create deploy/.env.' }
foreach ($taskLine in Get-Content -LiteralPath $taskEnvFile) {
  if ($taskLine -match '^([A-Z][A-Z0-9_]*)=(.*)$') { [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2], 'Process') }
}
$taskJar = Join-Path $taskRoot 'app/yudao/yudao-server/target/yudao-server.jar'
if (-not (Test-Path -LiteralPath $taskJar)) { throw 'Build the backend first: scripts/build.ps1.' }
$taskRunJar = Join-Path $taskRoot '.runtime/work-api.jar'
Copy-Item -LiteralPath $taskJar -Destination $taskRunJar -Force
$taskLogDir = Join-Path $taskRoot '.runtime/logs'
New-Item -ItemType Directory -Path $taskLogDir -Force | Out-Null
$taskArgs = @('-Xms512m', '-Xmx2048m', '-Dfile.encoding=UTF-8', '-jar', $taskRunJar, '--spring.profiles.active=local,work', '--spring.config.additional-location=file:./deploy/')
if ($Foreground) { & java @taskArgs; exit $LASTEXITCODE }
$taskJava = (Get-Command java).Source
$taskProcess = Start-Process -FilePath $taskJava -ArgumentList $taskArgs -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $taskLogDir 'api-stdout.log') -RedirectStandardError (Join-Path $taskLogDir 'api-stderr.log')
$taskProcess.Id | Set-Content -LiteralPath (Join-Path $taskRoot '.runtime/api.pid')
Write-Output "API process started (PID $($taskProcess.Id)). Log: .runtime/logs/api-stdout.log"
