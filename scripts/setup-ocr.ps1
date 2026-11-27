param([switch]$SkipModelDownload,[string]$Proxy='')
$ErrorActionPreference='Stop'
$taskRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
& python scripts/prepare-ocr-runtime.py
if ($LASTEXITCODE -ne 0) { throw 'OCR runtime preparation failed.' }
if (-not (Test-Path -LiteralPath 'app/xiaomi-ocr/skills/xiaomi-ocr/mcp_ocr_server.py')) {
    & git clone --depth 1 https://github.com/xiaomi-research/Xiaomi-OCR-0.git app/xiaomi-ocr
    if ($LASTEXITCODE -ne 0) { throw 'Xiaomi OCR source download failed.' }
    & git -C app/xiaomi-ocr fetch --depth 1 origin b1a9bb4c07060c453785e9151715ccda6b96f0b1
    if ($LASTEXITCODE -ne 0) { throw 'Pinned Xiaomi OCR source is unavailable.' }
    & git -C app/xiaomi-ocr checkout --detach b1a9bb4c07060c453785e9151715ccda6b96f0b1
    if ($LASTEXITCODE -ne 0) { throw 'Could not select the pinned OCR source.' }
}
if ($Proxy) { $env:MODEL_FETCH_PROXY=$Proxy }
if (-not $SkipModelDownload) {
    & python scripts/download-ocr-model.py
    if ($LASTEXITCODE -ne 0) { throw 'Xiaomi OCR model download or hash validation failed.' }
    & python scripts/download-ocr-layout.py
    if ($LASTEXITCODE -ne 0) { throw 'PP-DocLayoutV3 download failed.' }
}
& docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml -f deploy/compose.ocr.yaml up -d --no-deps --build ocr-inference ocr-worker
if ($LASTEXITCODE -ne 0) { throw 'OCR services could not start.' }
Write-Output 'OCR services installed. Start the full workbench to use /t/1/ai1/ocr. First image inference is the readiness check.'
