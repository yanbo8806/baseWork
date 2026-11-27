param([switch]$Build,[switch]$SeedDemo)
$ErrorActionPreference='Stop'
$workspaceRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $workspaceRoot
& python scripts/migrate-appliance-applications.py
if($LASTEXITCODE -ne 0){throw 'Workspace application migration failed'}
& python scripts/prepare-appliance.py
if($LASTEXITCODE -ne 0){throw 'Appliance preparation failed'}
& python scripts/configure-appliance-exports.py
if($LASTEXITCODE -ne 0){throw 'Business analysis export setup failed'}
$applianceCompose=@('compose','--env-file','.runtime/appliance/appliance.env','-f','deploy/compose.appliance.yaml')
if($Build){& docker @applianceCompose build; if($LASTEXITCODE -ne 0){throw 'Appliance build failed'}}
& docker @applianceCompose up -d --wait --wait-timeout 300
if($LASTEXITCODE -ne 0){throw 'Appliance services failed to start'}
$workspaceCompose=@('compose','--env-file','deploy/.env','-f','deploy/compose.yaml','-f','deploy/compose.full.yaml','-f','deploy/compose.ai.yaml','-f','deploy/compose.h5.yaml','-f','deploy/compose.native.yaml','-f','deploy/compose.video.yaml','-f','deploy/compose.ocr.yaml','-f','deploy/compose.work-appliance.yaml')
& docker @workspaceCompose up -d --no-build --wait --wait-timeout 300 api web
if($LASTEXITCODE -ne 0){throw 'Work integration failed to start'}
& docker @workspaceCompose exec -T web nginx -s reload
if($SeedDemo){
    & python scripts/seed-appliance-demo.py
    if($LASTEXITCODE -ne 0){throw 'Workspace demo failed'}
    & docker cp deploy/appliance/seed_bi.py work-appliance-superset-1:/tmp/seed_bi.py
    & docker exec work-appliance-superset-1 /app/.venv/bin/python /tmp/seed_bi.py
    if($LASTEXITCODE -ne 0){throw 'BI demonstration failed'}
}
Write-Output 'Work workspace ready: http://localhost:8080/t/1/workspace/home'
