param([switch]$Build)
$ErrorActionPreference='Stop'
$maxkbRoot=Split-Path $PSScriptRoot -Parent
Push-Location $maxkbRoot
try {
    & python scripts/prepare-maxkb-demo.py
    if($LASTEXITCODE -ne 0){throw 'MaxKB configuration failed'}
    $maxkbArgs=@('compose','-p','work-maxkb-demo','--env-file','deploy/.env','-f','deploy/compose.maxkb.yaml','up','-d','--wait','--wait-timeout','240')
    if($Build){$maxkbArgs+='--build'}
    & docker @maxkbArgs
    if($LASTEXITCODE -ne 0){throw 'MaxKB services failed; data preserved.'}
    & python scripts/seed-maxkb-demo.py
    if($LASTEXITCODE -ne 0){throw 'MaxKB template initialization failed.'}
    & python scripts/seed-maxkb-gallery.py
    if($LASTEXITCODE -ne 0){throw 'MaxKB gallery initialization failed.'}
    & python scripts/configure-maxkb-platform.py
    if($LASTEXITCODE -ne 0){throw 'Start the updated Work platform before binding the integrated edition.'}
    & python scripts/seed-maxkb-expert.py
    if($LASTEXITCODE -ne 0){throw 'AI1 expert setup failed.'}
    Write-Output 'Standalone: http://localhost:8188/work-demo/'
    Write-Output 'Integrated: http://localhost:8080/t/1/ai-studio/apps'
    Write-Output 'Private admin credentials: .runtime/maxkb/standalone-private.json and integrated-private.json'
} finally {Pop-Location}
