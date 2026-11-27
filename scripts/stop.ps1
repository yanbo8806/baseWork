$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
& docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml -f deploy/compose.ai.yaml -f deploy/compose.h5.yaml -f deploy/compose.native.yaml -f deploy/compose.video.yaml -f deploy/compose.ocr.yaml stop
if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
& (Join-Path $PSScriptRoot 'stop-model-bridge.ps1')
if(Test-Path -LiteralPath '.runtime/appliance/appliance.env'){
    & docker compose --env-file .runtime/appliance/appliance.env -f deploy/compose.appliance.yaml stop
    if($LASTEXITCODE -ne 0){throw 'Appliance stop failed'}
}
Write-Output 'Stopped. Database and brand data are retained.'
