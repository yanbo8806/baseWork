$ErrorActionPreference='Stop'
$formRoot=Split-Path $PSScriptRoot -Parent
foreach ($formItem in @(@{Root='app/yudao';Patch='patches/lowcode-backend.patch'},@{Root='app/yudao-ui-admin-vue3';Patch='patches/lowcode-frontend.patch'})) {
    $formCheckout=Join-Path $formRoot $formItem.Root
    $formPatch=Join-Path $formRoot $formItem.Patch
    $formApplied=$false
    try { & git -C $formCheckout apply --reverse --check $formPatch 2>$null; $formApplied=$LASTEXITCODE -eq 0 } catch {}
    if($formApplied){Write-Output "Low-code sources already installed: $($formItem.Root)";continue}
    & git -C $formCheckout apply --check $formPatch
    if($LASTEXITCODE -ne 0){throw 'Low-code source conflicts with local edits; files preserved.'}
    & git -C $formCheckout apply $formPatch
    if($LASTEXITCODE -ne 0){throw 'Low-code source application failed.'}
}
