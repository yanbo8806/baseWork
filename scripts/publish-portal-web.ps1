$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
$src=Join-Path $repo '.runtime/appliance/web-portal-dist'
$dest=Join-Path $repo 'app/yudao-ui-admin-vue3/dist'
if(-not(Test-Path -LiteralPath (Join-Path $src 'index.html'))){throw 'Compiled portal index missing'}
foreach($item in Get-ChildItem -LiteralPath $src){if($item.Name -ne 'index.html'){Copy-Item -LiteralPath $item.FullName -Destination $dest -Recurse -Force}}
Copy-Item -LiteralPath (Join-Path $src 'index.html') -Destination (Join-Path $dest 'index.html') -Force
& docker exec work-workbench-web-1 nginx -s reload
if($LASTEXITCODE -ne 0){throw 'Gateway reload failed'}
Write-Output 'Employee application center frontend published'
