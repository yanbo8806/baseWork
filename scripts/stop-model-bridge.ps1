$ErrorActionPreference = "Stop"
$taskRoot = Split-Path $PSScriptRoot -Parent
$taskBridge = Join-Path $PSScriptRoot "model-loopback-bridge.cjs"
Get-CimInstance Win32_Process -Filter "Name = 'node.exe'" | Where-Object { $_.CommandLine -like "*$taskBridge*" } | ForEach-Object { Stop-Process -Id $_.ProcessId }
