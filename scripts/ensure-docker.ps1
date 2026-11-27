$ErrorActionPreference = "Stop"
function Test-TaskDocker {
    try {
        & docker info --format '{{.ServerVersion}}' 2>$null | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}
if (Test-TaskDocker) { return }
$taskDesktop = Join-Path $env:ProgramFiles "Docker/Docker/Docker Desktop.exe"
if (-not (Test-Path -LiteralPath $taskDesktop)) { throw "Docker Desktop is not installed." }
if (-not (Get-Process -Name "Docker Desktop" -ErrorAction SilentlyContinue)) { Start-Process -FilePath $taskDesktop -WindowStyle Hidden }
Write-Output "Waiting for Docker Desktop to start; existing containers and data are retained."
$taskDeadline = (Get-Date).AddMinutes(3)
do {
    Start-Sleep -Seconds 3
    if (Test-TaskDocker) { return }
} while ((Get-Date) -lt $taskDeadline)
throw "Docker Desktop did not start within three minutes. Open it and retry."
