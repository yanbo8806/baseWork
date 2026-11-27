$ErrorActionPreference = 'Stop'
$editionRoot = Split-Path $PSScriptRoot -Parent
foreach ($editionTarget in @(
    @{ Root='app/yudao-ui-admin-vue3'; Patch='patches/deployment-frontend.patch'; Marker='src/views/Login/components/LoginForm.vue' },
    @{ Root='app/yudao'; Patch='patches/deployment-backend.patch'; Marker='yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkDeployment.java' }
)) {
    $editionCheckout=Join-Path $editionRoot $editionTarget.Root
    $editionPatch=Join-Path $editionRoot $editionTarget.Patch
    if (-not (Test-Path -LiteralPath $editionPatch)) { throw "Missing deployment source patch: $editionPatch" }
    $editionApplied=$false
    try { & git -C $editionCheckout apply --reverse --check $editionPatch 2>$null; $editionApplied=$LASTEXITCODE -eq 0 } catch { $editionApplied=$false }
    if ($editionApplied) { Write-Output "Deployment edition sources already present: $($editionTarget.Root)"; continue }
    $editionGovernmentPatch=Join-Path $editionRoot $(if ($editionTarget.Root -like '*vue3') { 'patches/government-screen-frontend.patch' } else { 'patches/government-screen-backend.patch' })
    if (Test-Path -LiteralPath $editionGovernmentPatch) {
        $editionHasGovernment=$false
        try { & git -C $editionCheckout apply --reverse --check $editionGovernmentPatch 2>$null; $editionHasGovernment=$LASTEXITCODE -eq 0 } catch {}
        if ($editionHasGovernment) { Write-Output "Deployment sources include verified later government layer: $($editionTarget.Root)"; continue }
    }
    $editionSafetyPatch=Join-Path $editionRoot $(if ($editionTarget.Root -like '*vue3') { 'patches/safety-screen-frontend.patch' } else { 'patches/safety-screen-backend.patch' })
    if (Test-Path -LiteralPath $editionSafetyPatch) {
        $editionHasSafety=$false
        try { & git -C $editionCheckout apply --reverse --check $editionSafetyPatch 2>$null; $editionHasSafety=$LASTEXITCODE -eq 0 } catch {}
        if ($editionHasSafety) { Write-Output "Deployment sources include verified later safety-product layer: $($editionTarget.Root)"; continue }
    }
    $editionMarker=Join-Path $editionCheckout $editionTarget.Marker
    if ((Test-Path -LiteralPath $editionMarker) -and ((Get-Content -LiteralPath $editionMarker -Raw) -match 'tenantSession.standalone|class WorkDeployment')) {
        throw "Deployment source has local changes or a partial update. Preserve edits and refresh the task patch before distributing: $editionCheckout"
    }
    & git -C $editionCheckout apply --check $editionPatch
    if ($LASTEXITCODE -ne 0) { throw 'Deployment patch conflicts; no files changed.' }
    & git -C $editionCheckout apply $editionPatch
    if ($LASTEXITCODE -ne 0) { throw 'Deployment patch application failed.' }
}
