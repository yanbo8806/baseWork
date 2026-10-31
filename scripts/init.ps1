$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $taskRoot
New-Item -ItemType Directory -Path (Join-Path $taskRoot '.runtime/logs') -Force | Out-Null
if (-not (Test-Path -LiteralPath 'deploy/.env')) {
    $taskEnv = Get-Content -LiteralPath 'deploy/.env.example' -Raw
    $taskEnv = $taskEnv.Replace('replace-with-a-random-root-password',[guid]::NewGuid().ToString('N')).Replace('replace-with-a-random-database-password',[guid]::NewGuid().ToString('N')).Replace('replace-with-a-random-redis-password',[guid]::NewGuid().ToString('N'))
    [IO.File]::WriteAllText((Join-Path $taskRoot 'deploy/.env'),$taskEnv,[Text.UTF8Encoding]::new($false))
}
if (-not (Test-Path -LiteralPath 'branding/current.json')) {
    Copy-Item -LiteralPath 'branding/presets/work.json' -Destination 'branding/current.json'
}
& docker compose --env-file deploy/.env -f deploy/compose.yaml up -d --wait --wait-timeout 180 mysql redis
if ($LASTEXITCODE -ne 0) { throw 'Database startup failed. Check Docker Desktop and .runtime/logs.' }
& python scripts/migrate.py
if ($LASTEXITCODE -ne 0) { throw 'Database migration failed.' }
Write-Output 'Work environment initialized. Existing data is retained.'
