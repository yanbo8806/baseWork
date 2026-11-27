$ErrorActionPreference = "Stop"
$taskRoot = Split-Path $PSScriptRoot -Parent
$taskSettings = @{}
foreach ($taskLine in Get-Content -LiteralPath (Join-Path $taskRoot "deploy/.env")) {
    if ($taskLine -match "^(WORK_AI_BASE_URL|WORK_AI_IPV6_UPSTREAM_PORT)=(.*)$") { $taskSettings[$Matches[1]] = $Matches[2].Trim().Trim([char]34).Trim([char]39) }
}
if (-not $taskSettings["WORK_AI_IPV6_UPSTREAM_PORT"]) { return }
$taskUri = [Uri]$taskSettings["WORK_AI_BASE_URL"]
if ($taskUri.Host -ne 'host.docker.internal') { return }
$taskTargetPort = [int]$taskSettings["WORK_AI_IPV6_UPSTREAM_PORT"]
if ($taskUri.Host -ne "host.docker.internal" -or $taskUri.Scheme -ne "http" -or $taskUri.Port -lt 1024 -or $taskTargetPort -lt 1024 -or $taskTargetPort -gt 65535 -or $taskTargetPort -eq $taskUri.Port) { throw "Invalid project model loopback bridge configuration." }
$taskBridge = Join-Path $PSScriptRoot "model-loopback-bridge.cjs"
$taskOwner = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $taskUri.Port -State Listen -ErrorAction SilentlyContinue
if ($taskOwner) {
    $taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($taskOwner.OwningProcess)"
    if ($taskProcess.CommandLine -notlike "*$taskBridge* $($taskUri.Port) $taskTargetPort*") { throw "The model bridge port is owned by another process." }
    Write-Output "Project model loopback bridge is already running."
    return
}
$taskNode = (Get-Command node).Source
New-Item -ItemType Directory -Path (Join-Path $taskRoot ".runtime/logs") -Force | Out-Null
$taskQuotedBridge = [char]34 + $taskBridge + [char]34
$taskStarted = Start-Process -FilePath $taskNode -ArgumentList @($taskQuotedBridge, $taskUri.Port, $taskTargetPort) -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $taskRoot ".runtime/logs/model-loopback-bridge.log") -RedirectStandardError (Join-Path $taskRoot ".runtime/logs/model-loopback-bridge-error.log")
for ($taskAttempt=0; $taskAttempt -lt 20; $taskAttempt++) {
    if (Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $taskUri.Port -State Listen -ErrorAction SilentlyContinue) { Write-Output "Project model loopback bridge is ready."; return }
    if ($taskStarted.HasExited) { throw "Model loopback bridge exited; see its local error log." }
    Start-Sleep -Milliseconds 250
}
throw "Model loopback bridge did not become ready."
