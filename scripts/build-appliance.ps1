$ErrorActionPreference='Stop'
$workspaceRoot=Split-Path $PSScriptRoot -Parent
Push-Location (Join-Path $workspaceRoot 'extensions/appliance-ui')
try{
    & npm ci --legacy-peer-deps --ignore-scripts --no-audit --no-fund
    if($LASTEXITCODE -ne 0){throw 'AMIS dependencies failed'}
    & npm run build
    if($LASTEXITCODE -ne 0){throw 'AMIS build failed'}
}finally{Pop-Location}
Write-Output 'Appliance builder compiled. Java and platform frontend use scripts/build.ps1.'
