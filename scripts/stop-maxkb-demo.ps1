$ErrorActionPreference='Stop'
$maxkbRoot=Split-Path $PSScriptRoot -Parent
Push-Location $maxkbRoot
try { & docker compose -p work-maxkb-demo -f deploy/compose.maxkb.yaml stop } finally {Pop-Location}
