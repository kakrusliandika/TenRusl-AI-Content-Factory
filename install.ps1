$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 scripts/manage.py install @args
} else {
    & python scripts/manage.py install @args
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
