$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
foreach($pair in @(@('.runtime/appliance/web-final-dist','app/yudao-ui-admin-vue3/dist'),@('.runtime/appliance/builder-final-dist','extensions/appliance-ui/dist'))){
 $src=Join-Path $repo $pair[0];$dest=Join-Path $repo $pair[1]
 if(-not(Test-Path -LiteralPath (Join-Path $src 'index.html'))){throw "Missing compiled index: $src"}
 foreach($item in Get-ChildItem -LiteralPath $src){if($item.Name -ne 'index.html'){Copy-Item -LiteralPath $item.FullName -Destination $dest -Recurse -Force}}
 Copy-Item -LiteralPath (Join-Path $src 'index.html') -Destination (Join-Path $dest 'index.html') -Force
}
& docker exec work-workbench-web-1 nginx -s reload
if($LASTEXITCODE -ne 0){throw 'Gateway reload failed'}
Write-Output 'Published compiled frontend assets and reloaded gateway.'
