$ErrorActionPreference='Stop'
$workspaceRoot=Split-Path $PSScriptRoot -Parent
foreach($item in @(@{Root='app/yudao';Patch='patches/appliance-backend.patch'},@{Root='app/yudao-ui-admin-vue3';Patch='patches/appliance-frontend.patch'})) {
    $checkout=Join-Path $workspaceRoot $item.Root
    $patch=Join-Path $workspaceRoot $item.Patch
    if(-not(Test-Path -LiteralPath $patch)){continue}
    $applied=$false
    try{& git -C $checkout apply --reverse --check $patch 2>$null;$applied=$LASTEXITCODE -eq 0}catch{}
    if($applied){continue}
    & git -C $checkout apply --check $patch
    if($LASTEXITCODE -ne 0){throw 'Appliance source conflicts with local edits; files preserved.'}
    & git -C $checkout apply $patch
    if($LASTEXITCODE -ne 0){throw 'Appliance source installation failed.'}
}
