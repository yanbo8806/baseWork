param([switch]$SkipBackend,[switch]$SkipFrontend)
$ErrorActionPreference='Stop'
$pipeBuildRoot=Split-Path $PSScriptRoot -Parent
$pipeLock=Get-Content -LiteralPath (Join-Path $pipeBuildRoot 'upstream-lock.json') -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path (Join-Path $pipeBuildRoot '.runtime/logs') | Out-Null
foreach ($pipeName in @('backend','frontend')) {
    $pipeRepo=$pipeLock.$pipeName
    $pipeCheckout=Join-Path $pipeBuildRoot $pipeRepo.path
    if (-not (Test-Path -LiteralPath $pipeCheckout)) {
        & git clone --no-checkout $pipeRepo.url $pipeCheckout
        if ($LASTEXITCODE -ne 0) { throw 'Pinned source clone failed.' }
        & git -C $pipeCheckout checkout --detach $pipeRepo.commit
        if ($LASTEXITCODE -ne 0) { throw 'Pinned revision unavailable; checkout preserved.' }
        $pipeLayers=@($pipeRepo.patch)+@('telecom-screen-','deployment-','safety-screen-','government-screen-','pipe-erp-' | ForEach-Object { 'patches/'+$_+$pipeName+'.patch' })
        foreach ($pipeLayer in $pipeLayers) {
            & git -C $pipeCheckout apply --check (Join-Path $pipeBuildRoot $pipeLayer)
            if ($LASTEXITCODE -ne 0) { throw "Layer conflict: $pipeLayer. Existing files preserved." }
            & git -C $pipeCheckout apply (Join-Path $pipeBuildRoot $pipeLayer)
            if ($LASTEXITCODE -ne 0) { throw "Cannot apply $pipeLayer" }
        }
    } else { Write-Output "Using existing source without resetting files: $pipeCheckout" }
}
& python (Join-Path $pipeBuildRoot 'sync-module-catalog.py')
if ($LASTEXITCODE -ne 0) { throw 'Module catalog sync failed.' }
if (-not $SkipBackend) {
    Push-Location (Join-Path $pipeBuildRoot 'app/yudao')
    try {
        $env:MAVEN_OPTS='-Xmx4g -Dfile.encoding=UTF-8'
        & mvn -B -ntp '-Dtest=PipeRulesTest,PipeIsolationTest,PipeAdvancedRulesTest,PipeExportTest' '-Dsurefire.failIfNoSpecifiedTests=false' -pl yudao-server -am package
        if ($LASTEXITCODE -ne 0) { throw 'Backend build/tests failed.' }
    } finally { Pop-Location }
}
if (-not $SkipFrontend) {
    Push-Location (Join-Path $pipeBuildRoot 'app/yudao-ui-admin-vue3')
    try {
        & pnpm install --frozen-lockfile
        if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency install failed.' }
        & pnpm ts:check
        if ($LASTEXITCODE -ne 0) { throw 'Frontend type check failed.' }
        & node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --mode work
        if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    } finally { Pop-Location }
}
Write-Output 'Pipe ERP core build complete. Package with scripts/package-release.py --core-only.'
