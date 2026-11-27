$ErrorActionPreference='Stop'
$applianceRoot=Split-Path $PSScriptRoot -Parent
Push-Location (Join-Path $applianceRoot 'app/yudao-ui-admin-vue3')
try {
 & node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --mode work --outDir (Join-Path $applianceRoot '.runtime/appliance/web-business-work-dist')
 if ($LASTEXITCODE -ne 0) { throw 'Work frontend build failed' }
} finally { Pop-Location }
