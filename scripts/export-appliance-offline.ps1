param([Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference='Stop'
$workspaceRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $workspaceRoot
$exportPath=[IO.Path]::GetFullPath($Destination)
if(Test-Path -LiteralPath $exportPath){throw 'Choose a new output directory; existing files will not be replaced.'}
New-Item -ItemType Directory -Path $exportPath | Out-Null
$images=@('work-appliance-superset:6.1.0','dbeaver/cloudbeaver@sha256:ca5b72170e4247aaa60984d59efe4e979cb29c7ebfd351694fd56aaa1ad03d60','mysql:8.0@sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b')
& docker save -o (Join-Path $exportPath 'appliance-images.tar') @images
if($LASTEXITCODE -ne 0){throw 'Container image export failed'}
Copy-Item -LiteralPath 'extensions/appliance-ui/dist' -Destination (Join-Path $exportPath 'builder') -Recurse
Copy-Item -LiteralPath 'extensions/appliance-resources' -Destination (Join-Path $exportPath 'resources') -Recurse
Copy-Item -LiteralPath 'deploy/appliance' -Destination (Join-Path $exportPath 'configuration') -Recurse
Copy-Item -LiteralPath 'extensions/appliance-ui/licenses.json' -Destination (Join-Path $exportPath 'builder-licenses.json')
@'
This is the appliance ADD-ON offline bundle, not a complete Work/MaxKB installation.
Includes built builder, fonts, container images and configuration sources; no customer credentials or business data.
Import images with docker load -i appliance-images.tar; install into a prepared Work deployment with source scripts and its own credentials.
The platform images, model weights, existing knowledge/OCR resources and backup recovery material must be supplied separately.
'@ | Set-Content -LiteralPath (Join-Path $exportPath 'README.txt') -Encoding utf8
Write-Output "Offline add-on bundle exported: $exportPath"
