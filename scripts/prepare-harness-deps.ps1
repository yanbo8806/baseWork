param()
$ErrorActionPreference='Stop'
$taskRoot=Split-Path $PSScriptRoot -Parent
$taskRunner=Join-Path $taskRoot 'extensions/harness-runner'
$taskTar=Join-Path $taskRunner 'node_modules.tgz'
if(Test-Path -LiteralPath $taskTar){Write-Output 'Harness dependencies already prepared.';return}
$taskMount=$taskRunner+':/app'
& docker run --rm -v $taskMount -w /app -e HTTP_PROXY=http://host.docker.internal:61500 -e HTTPS_PROXY=http://host.docker.internal:61500 node:24-bullseye@sha256:25f3016fcdae6b5d65bd9bcb4064b7e4198ec8d49493fa40d73f9b463d04fb15 sh -c 'npm ci --ignore-scripts --registry=https://registry.npmjs.org --no-audit --no-fund && tar -czf /app/node_modules.tgz -C /app node_modules'
if($LASTEXITCODE -ne 0){throw 'Harness dependency preparation failed.'}
Write-Output 'Harness dependencies prepared from pinned package-lock.json.'
