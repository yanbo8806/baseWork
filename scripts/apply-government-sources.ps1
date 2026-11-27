$ErrorActionPreference='Stop'
$governmentRoot=Split-Path $PSScriptRoot -Parent
foreach ($governmentItem in @(@{Root='app/yudao-ui-admin-vue3';Patch='patches/government-screen-frontend.patch'},@{Root='app/yudao';Patch='patches/government-screen-backend.patch'})) {
    $governmentCheckout=Join-Path $governmentRoot $governmentItem.Root
    $governmentPatch=Join-Path $governmentRoot $governmentItem.Patch
    if (-not (Test-Path -LiteralPath $governmentPatch)) { throw "Missing government patch: $governmentPatch" }
    $governmentApplied=$false
    try { & git -C $governmentCheckout apply --reverse --check $governmentPatch 2>$null; $governmentApplied=$LASTEXITCODE -eq 0 } catch {}
    if ($governmentApplied) { Write-Output "Government product already installed: $($governmentItem.Root)"; continue }
    & git -C $governmentCheckout apply --check $governmentPatch
    if ($LASTEXITCODE -ne 0) { throw 'Government changes conflict with local edits; no files reset.' }
    & git -C $governmentCheckout apply $governmentPatch
    if ($LASTEXITCODE -ne 0) { throw 'Government source patch failed.' }
}
