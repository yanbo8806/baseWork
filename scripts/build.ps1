param([switch]$SkipBackend,[switch]$SkipFrontend,[switch]$SkipH5)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
New-Item -ItemType Directory -Path (Join-Path $taskRoot '.runtime/logs') -Force | Out-Null
if (-not $SkipBackend) {
    Push-Location (Join-Path $taskRoot 'app/yudao')
    try {
        $env:MAVEN_OPTS='-Xmx4g -Dfile.encoding=UTF-8'
        & mvn -B -ntp '-DskipTests' package -pl yudao-server,yudao-module-iot/yudao-module-iot-gateway -am *> (Join-Path $taskRoot '.runtime/logs/backend-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Backend build failed: .runtime/logs/backend-build.log' }
    } finally { Pop-Location }
}
if (-not $SkipFrontend) {
    Push-Location (Join-Path $taskRoot 'extensions/park')
    try {
        & pnpm install --frozen-lockfile *> (Join-Path $taskRoot '.runtime/logs/park-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'Park dependency installation failed.' }
        & pnpm build *> (Join-Path $taskRoot '.runtime/logs/park-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Park scene build failed.' }
    } finally { Pop-Location }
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
if (-not $SkipH5) {
    Push-Location (Join-Path $taskRoot 'app/yudao-ui-admin-uniapp')
    try {
        & pnpm install --frozen-lockfile --ignore-scripts *> (Join-Path $taskRoot '.runtime/logs/h5-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'H5 install failed.' }
        & node scripts/build-work.mjs *> (Join-Path $taskRoot '.runtime/logs/h5-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'H5 build failed: .runtime/logs/h5-build.log' }
        & pnpm exec vue-tsc --noEmit -p tsconfig.work.json *> (Join-Path $taskRoot '.runtime/logs/h5-types.log')
        if ($LASTEXITCODE -ne 0) { throw 'H5 type check failed.' }
    } finally { Pop-Location }
}
Write-Output 'Build complete.'
