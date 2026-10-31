param([switch]$SkipBackend,[switch]$SkipFrontend)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
New-Item -ItemType Directory -Path (Join-Path $taskRoot '.runtime/logs') -Force | Out-Null
if (-not $SkipBackend) {
    Push-Location (Join-Path $taskRoot 'app/yudao')
    try {
        $env:MAVEN_OPTS='-Xmx4g -Dfile.encoding=UTF-8'
        & mvn -B -ntp '-DskipTests' package -pl yudao-server -am *> (Join-Path $taskRoot '.runtime/logs/backend-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Backend build failed: .runtime/logs/backend-build.log' }
    } finally { Pop-Location }
}
if (-not $SkipFrontend) {
    Push-Location (Join-Path $taskRoot 'app/yudao-ui-admin-vue3')
    try {
        & pnpm install --frozen-lockfile *> (Join-Path $taskRoot '.runtime/logs/frontend-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'Frontend install failed: .runtime/logs/frontend-install.log' }
        & node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --mode work *> (Join-Path $taskRoot '.runtime/logs/frontend-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed: .runtime/logs/frontend-build.log' }
        & pnpm ts:check *> (Join-Path $taskRoot '.runtime/logs/frontend-types.log')
        if ($LASTEXITCODE -ne 0) { throw 'Frontend type check failed: .runtime/logs/frontend-types.log' }
    } finally { Pop-Location }
}
Write-Output 'Build complete.'
