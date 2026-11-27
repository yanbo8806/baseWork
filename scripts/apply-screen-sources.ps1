$ErrorActionPreference = 'Stop'
$screenSourceRoot = Split-Path $PSScriptRoot -Parent
$screenSourceTargets = @(
    @{ Root = 'app/yudao-ui-admin-vue3'; Patch = 'patches/telecom-screen-frontend.patch' },
    @{ Root = 'app/yudao'; Patch = 'patches/telecom-screen-backend.patch' }
)
foreach ($screenSourceTarget in $screenSourceTargets) {
    $screenCheckout = Join-Path $screenSourceRoot $screenSourceTarget.Root
    $screenPatch = Join-Path $screenSourceRoot $screenSourceTarget.Patch
    if (-not (Test-Path -LiteralPath $screenPatch)) { throw "Missing independent-screen source patch: $screenPatch" }
    if (-not (Test-Path -LiteralPath $screenCheckout)) { throw "Missing source checkout: $screenCheckout; run bootstrap first." }
    $screenAlreadyApplied = $false
    try {
        & git -C $screenCheckout apply --reverse --check $screenPatch 2>$null
        $screenAlreadyApplied = $LASTEXITCODE -eq 0
    } catch { $screenAlreadyApplied = $false }
    if ($screenAlreadyApplied) { Write-Output "Independent-screen sources already present: $($screenSourceTarget.Root)"; continue }
    # Preserve edits made after installation instead of reapplying an older patch.
    $screenSourcePresent = if ($screenSourceTarget.Root -like '*vue3') {
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'src/views/report/telecom/index.vue')) -and
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'src/views/screen/instances/index.vue')) -and
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'src/api/work/screens.ts')) -and
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'src/components/ScreenChrome/ScreenChrome.vue')) -and
        ((Get-Content -LiteralPath (Join-Path $screenCheckout 'src/router/modules/remaining.ts') -Raw) -match 'WorkTelecomScreen')
    } else {
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenInstanceController.java')) -and
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenInstanceService.java')) -and
        (Test-Path -LiteralPath (Join-Path $screenCheckout 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenAccess.java'))
    }
    if ($screenSourcePresent) {
        Write-Output "Independent-screen installation has local edits; preserved. Refresh its delivery patch before distributing: $($screenSourceTarget.Root)"
        continue
    }
    & git -C $screenCheckout apply --check $screenPatch
    if ($LASTEXITCODE -ne 0) { throw 'Independent-screen source patch conflicts with local edits; no files were reset.' }
    & git -C $screenCheckout apply $screenPatch
    if ($LASTEXITCODE -ne 0) { throw 'Independent-screen source patch failed.' }
    Write-Output "Applied independent-screen sources: $($screenSourceTarget.Root)"
}
