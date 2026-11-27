param([switch]$SkipBackend,[switch]$SkipFrontend,[switch]$SkipH5,[switch]$SkipMall)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
if (-not (Test-Path -LiteralPath (Join-Path $taskRoot 'public-source-lock.json'))) {
& (Join-Path $PSScriptRoot 'apply-screen-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-deployment-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-safety-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-government-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-pipe-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-maxkb-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-lowcode-sources.ps1')
& (Join-Path $PSScriptRoot 'apply-appliance-sources.ps1')
}
New-Item -ItemType Directory -Path (Join-Path $taskRoot '.runtime/logs') -Force | Out-Null
& python (Join-Path $PSScriptRoot 'sync-module-catalog.py')
if ($LASTEXITCODE -ne 0) { throw 'Module catalog sync failed.' }
if (-not $SkipBackend) {
    Push-Location (Join-Path $taskRoot 'app/yudao')
    try {
        $env:MAVEN_OPTS='-Xmx4g -Dfile.encoding=UTF-8'
        & mvn -B -ntp '-DskipTests' package -pl yudao-server,yudao-module-iot/yudao-module-iot-gateway -am *> (Join-Path $taskRoot '.runtime/logs/backend-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Backend build failed: .runtime/logs/backend-build.log' }
    } finally { Pop-Location }
}
if (-not $SkipFrontend) {
    & (Join-Path $PSScriptRoot 'build-appliance.ps1')
    & python (Join-Path $PSScriptRoot 'build-report-templates.py')
    if ($LASTEXITCODE -ne 0) { throw 'Report template build failed.' }
    if (Test-Path -LiteralPath (Join-Path $taskRoot 'extensions/tourism-dashboard/package.json')) {
    Push-Location (Join-Path $taskRoot 'extensions/tourism-dashboard')
    try {
        & npm ci --ignore-scripts --no-audit --no-fund *> (Join-Path $taskRoot '.runtime/logs/tourism-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'Tourism dashboard dependencies failed.' }
        & npm run build *> (Join-Path $taskRoot '.runtime/logs/tourism-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Tourism dashboard build failed.' }
    } finally { Pop-Location }
    } else {
        Write-Output 'Optional local tourism dashboard omitted; see third-party/README.md.'
    }
    Push-Location (Join-Path $taskRoot 'app/yudao-ui-go-view')
    try {
        & pnpm install --frozen-lockfile --ignore-scripts *> (Join-Path $taskRoot '.runtime/logs/goview-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'GoView dependencies failed.' }
        & node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --config vite.work.config.ts --mode work *> (Join-Path $taskRoot '.runtime/logs/goview-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'GoView build failed.' }
    } finally { Pop-Location }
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
if (-not $SkipMall) {
    & python (Join-Path $PSScriptRoot 'build-mall-assets.py')
    if ($LASTEXITCODE -ne 0) { throw 'Mall asset build failed.' }
    Push-Location (Join-Path $taskRoot 'app/yudao-mall-uniapp')
    try {
        & pnpm install --frozen-lockfile --ignore-scripts *> (Join-Path $taskRoot '.runtime/logs/mall-install.log')
        if ($LASTEXITCODE -ne 0) { throw 'Mall dependency installation failed.' }
        & node scripts/build-work.mjs *> (Join-Path $taskRoot '.runtime/logs/mall-build.log')
        if ($LASTEXITCODE -ne 0) { throw 'Mall H5 build failed.' }
        & pnpm test:work *> (Join-Path $taskRoot '.runtime/logs/mall-tests.log')
        if ($LASTEXITCODE -ne 0) { throw 'Mall unit tests failed.' }
    } finally { Pop-Location }
}
Write-Output 'Build complete.'
