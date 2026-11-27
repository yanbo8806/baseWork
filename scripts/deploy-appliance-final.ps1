$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $repo
$compose=@('compose','--env-file','deploy/.env','-f','deploy/compose.yaml','-f','deploy/compose.full.yaml','-f','deploy/compose.ai.yaml','-f','deploy/compose.h5.yaml','-f','deploy/compose.native.yaml','-f','deploy/compose.video.yaml','-f','deploy/compose.ocr.yaml','-f','deploy/compose.work-appliance.yaml')
& docker @compose up -d --no-deps --build api
if($LASTEXITCODE -ne 0){throw 'Backend deployment failed'}
Write-Output 'Backend starting; health and browser validation must complete before delivery.'
