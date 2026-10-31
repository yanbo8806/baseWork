$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
& docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml -f deploy/compose.ai.yaml -f deploy/compose.h5.yaml -f deploy/compose.native.yaml -f deploy/compose.video.yaml stop
if ($LASTEXITCODE -ne 0) { throw 'Stop failed.' }
Write-Output 'Stopped. Database and brand data are retained.'
