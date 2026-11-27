param([string]$Proxy = '')
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
$taskLock = Get-Content -LiteralPath 'upstream-lock.json' -Raw | ConvertFrom-Json
$taskPublicSources = $null
if (Test-Path -LiteralPath 'public-source-lock.json') {
    $taskPublicSources = Get-Content -LiteralPath 'public-source-lock.json' -Raw | ConvertFrom-Json
    if ($taskPublicSources.format -ne 1 -or $taskPublicSources.kind -ne 'complete-worktree-patches') {
        throw 'Unsupported public source snapshot format.'
    }
}
$taskGitOptions = @()
if ($Proxy) { $taskGitOptions = @('-c', "http.proxy=$Proxy") }
foreach ($taskRepository in @($taskLock.backend, $taskLock.frontend, $taskLock.mobile, $taskLock.goview, $taskLock.mall)) {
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
    if ($taskPublicSources) {
        $taskSnapshot = @($taskPublicSources.repositories.PSObject.Properties.Value | Where-Object { $_.path -eq $taskRepository.path })
        if ($taskSnapshot.Count -ne 1 -or $taskSnapshot[0].commit -ne $taskRepository.commit) {
            throw "Public source snapshot does not match upstream: $($taskRepository.path)"
        }
        $taskPatch = Join-Path $taskRoot $taskSnapshot[0].patch
        if ((Get-FileHash -LiteralPath $taskPatch -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskSnapshot[0].sha256) {
            throw "Public source patch checksum mismatch: $taskPatch"
        }
    }
    & git -C $taskCheckout apply --check $taskPatch
    if ($LASTEXITCODE -ne 0) { throw "Patch validation failed: $taskPatch" }
    & git -C $taskCheckout apply $taskPatch
    if ($LASTEXITCODE -ne 0) { throw "Patch application failed: $taskPatch" }
}
if (-not (Test-Path -LiteralPath 'app/xiaomi-ocr')) {
    & git @taskGitOptions clone --depth 1 https://github.com/xiaomi-research/Xiaomi-OCR-0.git app/xiaomi-ocr
    if ($LASTEXITCODE -ne 0) { throw 'Xiaomi OCR clone failed.' }
    & git -C app/xiaomi-ocr @taskGitOptions fetch --depth 1 origin b1a9bb4c07060c453785e9151715ccda6b96f0b1
    if ($LASTEXITCODE -ne 0) { throw 'Cannot retrieve pinned Xiaomi OCR source.' }
    & git -C app/xiaomi-ocr checkout --detach b1a9bb4c07060c453785e9151715ccda6b96f0b1
    if ($LASTEXITCODE -ne 0) { throw 'Cannot select pinned Xiaomi OCR source.' }
}
if (-not $taskPublicSources) {
& (Join-Path $PSScriptRoot 'apply-screen-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-deployment-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-safety-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-government-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-pipe-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-maxkb-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-lowcode-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-appliance-sources.ps1')
}
Write-Output 'Source is ready. For first OCR installation run scripts/setup-ocr.ps1, then scripts/start.ps1 -Build.'
