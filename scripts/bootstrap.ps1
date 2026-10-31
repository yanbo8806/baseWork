param([string]$Proxy = '')
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskLock = Get-Content -LiteralPath 'upstream-lock.json' -Raw | ConvertFrom-Json
$taskGitOptions = @()
if ($Proxy) { $taskGitOptions = @('-c', "http.proxy=$Proxy") }
foreach ($taskRepository in @($taskLock.backend, $taskLock.frontend, $taskLock.mobile)) {
    $taskCheckout = Join-Path $taskRoot $taskRepository.path
    if (Test-Path -LiteralPath $taskCheckout) {
        Write-Output "Existing checkout retained: $($taskRepository.path)"
        continue
    }
    & git @taskGitOptions clone --depth 1 --single-branch --branch $taskRepository.branch $taskRepository.url $taskCheckout
    if ($LASTEXITCODE -ne 0) { throw "Clone failed: $($taskRepository.url)" }
    & git -C $taskCheckout @taskGitOptions fetch --depth 1 origin $taskRepository.commit
    if ($LASTEXITCODE -ne 0) { throw 'Cannot retrieve the pinned upstream commit.' }
    & git -C $taskCheckout checkout --detach $taskRepository.commit
    if ($LASTEXITCODE -ne 0) { throw 'Cannot checkout the pinned upstream commit.' }
    $taskPatch = Join-Path $taskRoot $taskRepository.patch
    & git -C $taskCheckout apply --check $taskPatch
    if ($LASTEXITCODE -ne 0) { throw "Patch validation failed: $taskPatch" }
    & git -C $taskCheckout apply $taskPatch
    if ($LASTEXITCODE -ne 0) { throw "Patch application failed: $taskPatch" }
}
Write-Output 'Source is ready. Run scripts/start.ps1 -Build.'
