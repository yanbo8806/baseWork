$ErrorActionPreference='Stop'
$safetyRoot=Split-Path $PSScriptRoot -Parent
foreach ($safetyItem in @(@{Root='app/yudao-ui-admin-vue3';Patch='patches/safety-screen-frontend.patch'},@{Root='app/yudao';Patch='patches/safety-screen-backend.patch'})) {
    $safetyCheckout=Join-Path $safetyRoot $safetyItem.Root
    $safetyPatch=Join-Path $safetyRoot $safetyItem.Patch
    if (-not (Test-Path -LiteralPath $safetyPatch)) { throw "Missing safety product patch: $safetyPatch" }
    $safetyApplied=$false
    try { & git -C $safetyCheckout apply --reverse --check $safetyPatch 2>$null; $safetyApplied=$LASTEXITCODE -eq 0 } catch {}
    if ($safetyApplied) { Write-Output "Safety screen products already installed: $($safetyItem.Root)"; continue }
    $safetyGovernmentPatch=Join-Path $safetyRoot $(if ($safetyItem.Root -like '*vue3') { 'patches/government-screen-frontend.patch' } else { 'patches/government-screen-backend.patch' })
    if (Test-Path -LiteralPath $safetyGovernmentPatch) {
        $safetyHasGovernment=$false
        try { & git -C $safetyCheckout apply --reverse --check $safetyGovernmentPatch 2>$null; $safetyHasGovernment=$LASTEXITCODE -eq 0 } catch {}
        if ($safetyHasGovernment) { Write-Output "Safety sources include verified government layer: $($safetyItem.Root)"; continue }
    }
    & git -C $safetyCheckout apply --check $safetyPatch
    if ($LASTEXITCODE -ne 0) { throw 'Safety screen changes conflict with local edits; no files reset.' }
    & git -C $safetyCheckout apply $safetyPatch
    if ($LASTEXITCODE -ne 0) { throw 'Safety screen patch failed.' }
}
