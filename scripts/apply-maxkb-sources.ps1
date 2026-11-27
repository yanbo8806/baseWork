$ErrorActionPreference='Stop'
$maxkbRoot=Split-Path $PSScriptRoot -Parent
foreach ($maxkbItem in @(@{Root='app/yudao';Patch='patches/maxkb-backend.patch'},@{Root='app/yudao-ui-admin-vue3';Patch='patches/maxkb-frontend.patch'})) {
    $maxkbCheckout=Join-Path $maxkbRoot $maxkbItem.Root
    $maxkbPatch=Join-Path $maxkbRoot $maxkbItem.Patch
    $maxkbApplied=$false
    try { & git -C $maxkbCheckout apply --reverse --check $maxkbPatch 2>$null; $maxkbApplied=$LASTEXITCODE -eq 0 } catch {}
    if($maxkbApplied){Write-Output "AI Studio sources already installed: $($maxkbItem.Root)";continue}
    & git -C $maxkbCheckout apply --check $maxkbPatch
    if($LASTEXITCODE -ne 0){throw 'AI Studio source conflicts with local edits; files preserved.'}
    & git -C $maxkbCheckout apply $maxkbPatch
    if($LASTEXITCODE -ne 0){throw 'AI Studio source application failed.'}
}
