$ErrorActionPreference='Stop'
$pipeRoot=Split-Path $PSScriptRoot -Parent
foreach ($pipeItem in @(@{Root='app/yudao';Patch='patches/pipe-erp-backend.patch'},@{Root='app/yudao-ui-admin-vue3';Patch='patches/pipe-erp-frontend.patch'})) {
    $pipeCheckout=Join-Path $pipeRoot $pipeItem.Root
    $pipePatch=Join-Path $pipeRoot $pipeItem.Patch
    if (-not (Test-Path -LiteralPath $pipePatch)) { throw "Missing pipe source patch" }
    $pipeApplied=$false
    try { & git -C $pipeCheckout apply --reverse --check $pipePatch 2>$null; $pipeApplied=$LASTEXITCODE -eq 0 } catch {}
    if ($pipeApplied) { Write-Output "Pipe ERP already installed: $($pipeItem.Root)"; continue }
    & git -C $pipeCheckout apply --check $pipePatch
    if ($LASTEXITCODE -ne 0) { throw 'Pipe source conflicts with local edits; all files preserved.' }
    & git -C $pipeCheckout apply $pipePatch
    if ($LASTEXITCODE -ne 0) { throw 'Pipe source installation failed.' }
}
